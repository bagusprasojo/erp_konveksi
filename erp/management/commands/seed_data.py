from __future__ import annotations

from datetime import date
from decimal import Decimal

from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand

from erp.models import (
    CompanySetting,
    FabricBundle,
    FabricItem,
    FabricReceipt,
    FabricSeries,
    Material,
    Product,
    ProductSeries,
    BundleProduct,
    BundleComponent,
    Subcontractor,
    Supplier,
    Warehouse,
    WarehouseType,
)
from erp.services import create_ledger_entry, process_material_movement
from erp.models import MaterialMovement, MaterialMovementType


class Command(BaseCommand):
    help = "Seed data awal untuk ERP Konveksi"

    def handle(self, *args, **options):
        roles = [
            "Admin",
            "Admin Gudang",
            "Tukang Potong",
            "Bagian Toko",
            "Keuangan",
            "Owner",
        ]
        for role in roles:
            Group.objects.get_or_create(name=role)

        users = {
            "admin": "Admin",
            "gudang": "Admin Gudang",
            "cutting": "Tukang Potong",
            "toko": "Bagian Toko",
            "finance": "Keuangan",
            "owner": "Owner",
        }
        for username, role in users.items():
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password("password123")
                user.is_staff = True
                user.save()
            group = Group.objects.get(name=role)
            user.groups.add(group)

        CompanySetting.objects.get_or_create()

        gudang_kain, _ = Warehouse.objects.get_or_create(
            name="Gudang Kain", defaults={"type": WarehouseType.RAW}
        )
        gudang_wip, _ = Warehouse.objects.get_or_create(
            name="Gudang WIP", defaults={"type": WarehouseType.WIP}
        )
        gudang_fg, _ = Warehouse.objects.get_or_create(
            name="Gudang FG", defaults={"type": WarehouseType.FG}
        )
        in_transit, _ = Warehouse.objects.get_or_create(
            name="IN_TRANSIT", defaults={"type": WarehouseType.SYSTEM}
        )

        sub_wip, _ = Warehouse.objects.get_or_create(
            name="Subkon A", defaults={"type": WarehouseType.WIP}
        )
        Subcontractor.objects.get_or_create(name="Subkon A", defaults={"warehouse": sub_wip})

        supplier, _ = Supplier.objects.get_or_create(name="PT Kain Nusantara")
        series, _ = FabricSeries.objects.get_or_create(
            code="SER-001",
            defaults={"motif": "Polos", "supplier": supplier},
        )

        receipt, _ = FabricReceipt.objects.get_or_create(
            series=series,
            receipt_date=date(2026, 2, 7),
            defaults={
                "supplier": supplier,
                "price_per_meter": Decimal("25000"),
                "warehouse": gudang_kain,
            },
        )
        bundle, _ = FabricBundle.objects.get_or_create(receipt=receipt, code="BUNDLE-001")
        fabric, created = FabricItem.objects.get_or_create(
            bundle=bundle,
            color="Biru",
            defaults={
                "length_initial_m": Decimal("100"),
                "length_remaining_m": Decimal("100"),
                "warehouse": gudang_kain,
                "purchase_price_per_meter": Decimal("25000"),
            },
        )
        if created:
            create_ledger_entry(
                warehouse=gudang_kain,
                item_type="FABRIC",
                item_id=fabric.id,
                qty_in=Decimal("100"),
                ref_type="SEED",
                ref_id=fabric.id,
            )

        prod_series, _ = ProductSeries.objects.get_or_create(
            code="SER-P-001",
            defaults={"name": "Kaos Polos", "size": "M", "motif": "Polos"},
        )
        Product.objects.get_or_create(
            code="PRD-001",
            defaults={
                "name": "Kaos Polos",
                "series": prod_series,
                "color": "Merah",
                "selling_price": Decimal("75000"),
            },
        )
        bundle_product, _ = BundleProduct.objects.get_or_create(
            code="BND-001",
            defaults={"name": "Seri Kaos Polos M", "series": prod_series, "selling_price": Decimal("375000")},
        )
        manuf_product = Product.objects.filter(code="PRD-001").first()
        if manuf_product:
            BundleComponent.objects.get_or_create(
                bundle_product=bundle_product, product=manuf_product, defaults={"qty": 5}
            )
        material, _ = Material.objects.get_or_create(name="Benang", defaults={"unit": "roll", "price": Decimal("15000")})

        movement = MaterialMovement.objects.create(
            material=material,
            warehouse=gudang_kain,
            movement_type=MaterialMovementType.IN,
            qty=Decimal("20"),
            unit_cost=Decimal("15000"),
            note="Seed material",
        )
        process_material_movement(movement)

        self.stdout.write(self.style.SUCCESS("Seed data selesai. Password default: password123"))
