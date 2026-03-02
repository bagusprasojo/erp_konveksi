from __future__ import annotations

from calendar import monthrange
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

from django.db import transaction
from django.db.models import Avg, F, Sum
from django.utils import timezone

from .models import (
    ClosingPeriod,
    CompanySetting,
    CuttingBatch,
    CuttingBatchFabric,
    CuttingUnit,
    CuttingUnitStatus,
    FabricItem,
    FabricStatus,
    FinishedGood,
    FinishedGoodStatus,
    InventoryMethod,
    LedgerItemType,
    BundleStock,
    Material,
    MaterialMovement,
    MaterialMovementType,
    Sale,
    SaleItemType,
    Subcontractor,
    Warehouse,
    WarehouseStockLedger,
    WarehouseTransfer,
    WarehouseTransferItem,
    BundleProduct,
    BundleComponent,
    BundleStock,
    BundlingTransaction,
    UnbundlingTransaction,
)


def get_inventory_method() -> str:
    setting = CompanySetting.objects.first()
    if setting:
        return setting.inventory_method
    return InventoryMethod.FIFO


def get_system_warehouse() -> Warehouse | None:
    return Warehouse.objects.filter(type="SYSTEM").first()


def create_ledger_entry(
    *,
    warehouse: Warehouse,
    item_type: str,
    item_id,
    qty_in: Decimal = Decimal("0"),
    qty_out: Decimal = Decimal("0"),
    ref_type: str = "",
    ref_id=None,
    when: datetime | None = None,
) -> WarehouseStockLedger:
    return WarehouseStockLedger.objects.create(
        datetime=when or timezone.now(),
        warehouse=warehouse,
        item_type=item_type,
        item_id=item_id,
        qty_in=qty_in,
        qty_out=qty_out,
        ref_type=ref_type,
        ref_id=ref_id,
    )


def calculate_fabric_cost_per_meter(fabric_item: FabricItem) -> Decimal:
    method = get_inventory_method()
    if method == InventoryMethod.AVERAGE:
        series = fabric_item.series
        if not series:
            return fabric_item.purchase_price_per_meter or Decimal("0")
        series_items = (
            FabricItem.objects.filter(bundle__receipt__series=series)
            .exclude(length_initial_m=0)
            .values("purchase_price_per_meter", "length_initial_m")
        )
        if not series_items:
            return fabric_item.purchase_price_per_meter or Decimal("0")
        total_length = Decimal("0")
        total_cost = Decimal("0")
        for item in series_items:
            length = Decimal(item["length_initial_m"])
            price = Decimal(item["purchase_price_per_meter"])
            total_length += length
            total_cost += length * price
        if total_length == 0:
            return fabric_item.purchase_price_per_meter or Decimal("0")
        return total_cost / total_length
    return fabric_item.purchase_price_per_meter or Decimal("0")


def _update_fabric_status(fabric_item: FabricItem) -> None:
    if fabric_item.length_remaining_m <= 0:
        fabric_item.status = FabricStatus.HABIS
    elif fabric_item.length_remaining_m < fabric_item.length_initial_m:
        fabric_item.status = FabricStatus.PARSIAL
    else:
        fabric_item.status = FabricStatus.UTUH
    fabric_item.save(update_fields=["length_remaining_m", "status", "updated_at"])


@transaction.atomic
def process_cutting_batch(batch: CuttingBatch) -> list[CuttingUnit]:
    fabric_lines = list(
        CuttingBatchFabric.objects.select_related("fabric_item").filter(batch=batch)
    )
    if not fabric_lines:
        raise ValueError("Tambahkan item kain terlebih dahulu.")

    fabric_cost = Decimal("0")
    for line in fabric_lines:
        fabric_item = line.fabric_item
        if line.used_length_m > fabric_item.length_remaining_m:
            raise ValueError("Panjang kain tidak mencukupi untuk cutting.")
        fabric_cost_per_meter = calculate_fabric_cost_per_meter(fabric_item)
        fabric_cost += Decimal(line.used_length_m) * Decimal(fabric_cost_per_meter)
    total_cutting_cost = Decimal(batch.cutting_cost_per_pcs) * Decimal(batch.result_qty)
    if batch.result_qty <= 0:
        raise ValueError("Hasil potong harus lebih dari 0.")
    initial_cost_per_pcs = (fabric_cost + total_cutting_cost) / Decimal(batch.result_qty)

    for line in fabric_lines:
        fabric_item = line.fabric_item
        fabric_item.length_remaining_m = Decimal(fabric_item.length_remaining_m) - Decimal(
            line.used_length_m
        )
        _update_fabric_status(fabric_item)
        create_ledger_entry(
            warehouse=fabric_item.warehouse,
            item_type=LedgerItemType.FABRIC,
            item_id=fabric_item.id,
            qty_out=Decimal(line.used_length_m),
            ref_type="CUTTING",
            ref_id=batch.id,
        )

    unit = CuttingUnit.objects.create(
        batch=batch,
        product=batch.product,
        cost_initial=initial_cost_per_pcs,
        qty=batch.result_qty,
        qty_remaining=batch.result_qty,
        status=CuttingUnitStatus.READY,
        warehouse=batch.wip_warehouse,
    )
    create_ledger_entry(
        warehouse=batch.wip_warehouse,
        item_type=LedgerItemType.CUTTING,
        item_id=unit.id,
        qty_in=Decimal(batch.result_qty),
        ref_type="CUTTING",
        ref_id=batch.id,
    )
    return [unit]


def _get_item_model(item_type: str):
    if item_type == LedgerItemType.FABRIC:
        return FabricItem
    if item_type == LedgerItemType.CUTTING:
        return CuttingUnit
    if item_type == LedgerItemType.FG:
        return FinishedGood
    if item_type == LedgerItemType.BUNDLE:
        return BundleStock
    return None


@transaction.atomic
def process_transfer_send(transfer: WarehouseTransfer) -> None:
    if transfer.status != "DRAFT":
        return
    is_subcon_target = Subcontractor.objects.filter(warehouse=transfer.to_warehouse).exists()
    items = WarehouseTransferItem.objects.filter(transfer=transfer)
    for item in items:
        model = _get_item_model(item.item_type)
        if not model:
            continue
        obj = model.objects.get(id=item.item_id)
        obj.warehouse = transfer.to_warehouse
        if isinstance(obj, CuttingUnit):
            obj.status = CuttingUnitStatus.AT_SUBCON if is_subcon_target else CuttingUnitStatus.IN_TRANSIT
        obj.save(update_fields=["warehouse", "status", "updated_at"] if isinstance(obj, CuttingUnit) else ["warehouse", "updated_at"])
        create_ledger_entry(
            warehouse=transfer.from_warehouse,
            item_type=item.item_type,
            item_id=item.item_id,
            qty_out=Decimal(item.qty),
            ref_type="TRANSFER_SEND",
            ref_id=transfer.id,
        )
        create_ledger_entry(
            warehouse=transfer.to_warehouse,
            item_type=item.item_type,
            item_id=item.item_id,
            qty_in=Decimal(item.qty),
            ref_type="TRANSFER_SEND",
            ref_id=transfer.id,
        )
    transfer.status = "SENT"
    transfer.sent_at = timezone.now()
    transfer.save(update_fields=["status", "sent_at", "updated_at"])


@transaction.atomic
def process_transfer_receive(transfer: WarehouseTransfer) -> None:
    if transfer.status != "SENT":
        return
    items = WarehouseTransferItem.objects.filter(transfer=transfer)
    for item in items:
        model = _get_item_model(item.item_type)
        if not model:
            continue
        obj = model.objects.get(id=item.item_id)
        obj.warehouse = transfer.to_warehouse
        if isinstance(obj, CuttingUnit):
            obj.status = (
                CuttingUnitStatus.AT_SUBCON
                if transfer.to_warehouse.type == "WIP"
                else CuttingUnitStatus.READY
            )
        obj.save(update_fields=["warehouse", "status", "updated_at"] if isinstance(obj, CuttingUnit) else ["warehouse", "updated_at"])
    transfer.status = "RECEIVED"
    transfer.received_at = timezone.now()
    transfer.save(update_fields=["status", "received_at", "updated_at"])


@transaction.atomic
def process_bundling(transaction: BundlingTransaction) -> BundleStock:
    if transaction.bundle_qty <= 0:
        raise ValueError("Qty bundling harus lebih dari 0.")
    components = BundleComponent.objects.filter(
        bundle_product=transaction.bundle_product
    ).select_related("product")
    if not components:
        raise ValueError("Komposisi bundling belum diisi.")
    total_component_cost = Decimal("0")
    for comp in components:
        required_qty = int(comp.qty) * int(transaction.bundle_qty)
        remaining_needed = required_qty
        lots = (
            FinishedGood.objects.filter(
                product=comp.product,
                warehouse=transaction.warehouse,
                status=FinishedGoodStatus.READY,
                qty_remaining__gt=0,
            )
            .order_by("created_at")
            .select_for_update()
        )
        available = (
            lots.aggregate(total=Sum("qty_remaining")).get("total") or 0
        )
        if available < required_qty:
            raise ValueError(
                f"Stok FG {comp.product.code} tidak mencukupi. Butuh {required_qty}, tersedia {available}."
            )
        for lot in lots:
            if remaining_needed <= 0:
                break
            take_qty = min(int(lot.qty_remaining), remaining_needed)
            lot.qty_remaining = int(lot.qty_remaining) - take_qty
            if lot.qty_remaining <= 0:
                lot.qty_remaining = 0
                lot.status = FinishedGoodStatus.CONSUMED
            lot.save(update_fields=["qty_remaining", "status", "updated_at"])
            total_component_cost += Decimal(take_qty) * Decimal(lot.total_cost)
            remaining_needed -= take_qty
            create_ledger_entry(
                warehouse=transaction.warehouse,
                item_type=LedgerItemType.FG,
                item_id=lot.id,
                qty_out=Decimal(take_qty),
                ref_type="BUNDLING",
                ref_id=transaction.id,
            )
    per_bundle_cost = (
        total_component_cost / Decimal(transaction.bundle_qty)
        if transaction.bundle_qty
        else Decimal("0")
    )
    bundle_stock = BundleStock.objects.create(
        bundle_product=transaction.bundle_product,
        total_cost=per_bundle_cost,
        qty=transaction.bundle_qty,
        qty_remaining=transaction.bundle_qty,
        warehouse=transaction.warehouse,
        status=FinishedGoodStatus.READY,
    )
    transaction.bundle_stock = bundle_stock
    transaction.save(update_fields=["bundle_stock", "updated_at"])
    create_ledger_entry(
        warehouse=transaction.warehouse,
        item_type=LedgerItemType.BUNDLE,
        item_id=bundle_stock.id,
        qty_in=Decimal(transaction.bundle_qty),
        ref_type="BUNDLING",
        ref_id=transaction.id,
    )
    return bundle_stock


@transaction.atomic
def process_unbundling(transaction: UnbundlingTransaction) -> None:
    bundle_stock = (
        BundleStock.objects.select_for_update().get(id=transaction.bundle_stock_id)
    )
    if transaction.qty <= 0:
        raise ValueError("Qty unbundling harus lebih dari 0.")
    if bundle_stock.warehouse_id != transaction.warehouse_id:
        raise ValueError("Gudang transaksi tidak sesuai dengan stok bundling.")
    if transaction.qty > bundle_stock.qty_remaining:
        raise ValueError("Qty melebihi sisa bundling.")
    components = BundleComponent.objects.filter(
        bundle_product=bundle_stock.bundle_product
    ).select_related("product")
    if not components:
        raise ValueError("Komposisi bundling belum diisi.")
    bundle_size = sum(components.values_list("qty", flat=True)) or 0
    if bundle_size <= 0:
        raise ValueError("Komposisi bundling tidak valid.")
    per_unit_cost = Decimal(bundle_stock.total_cost) / Decimal(bundle_size)
    bundle_stock.qty_remaining = int(bundle_stock.qty_remaining) - int(transaction.qty)
    if bundle_stock.qty_remaining <= 0:
        bundle_stock.qty_remaining = 0
        bundle_stock.status = FinishedGoodStatus.CONSUMED
    bundle_stock.save(update_fields=["qty_remaining", "status", "updated_at"])
    create_ledger_entry(
        warehouse=transaction.warehouse,
        item_type=LedgerItemType.BUNDLE,
        item_id=bundle_stock.id,
        qty_out=Decimal(transaction.qty),
        ref_type="UNBUNDLING",
        ref_id=transaction.id,
    )
    for comp in components:
        qty_in = int(comp.qty) * int(transaction.qty)
        fg = FinishedGood.objects.create(
            cutting_unit=None,
            product=comp.product,
            total_cost=per_unit_cost,
            qty=qty_in,
            qty_remaining=qty_in,
            warehouse=transaction.warehouse,
            status=FinishedGoodStatus.READY,
        )
        create_ledger_entry(
            warehouse=transaction.warehouse,
            item_type=LedgerItemType.FG,
            item_id=fg.id,
            qty_in=Decimal(qty_in),
            ref_type="UNBUNDLING",
            ref_id=transaction.id,
        )


@transaction.atomic
def receive_finished_goods(
    *,
    cutting_unit: CuttingUnit,
    qty_good: int,
    qty_defect: int,
    sewing_cost_per_pcs: Decimal,
    fg_warehouse: Warehouse,
) -> FinishedGood | None:
    if cutting_unit.status == CuttingUnitStatus.FINISHED:
        return None
    if cutting_unit.qty_remaining <= 0:
        return None
    total = int(qty_good) + int(qty_defect)
    if total <= 0:
        raise ValueError("Qty tidak boleh 0.")
    if total > cutting_unit.qty_remaining:
        raise ValueError("Total qty melebihi sisa WIP.")

    fg = FinishedGood.objects.filter(cutting_unit=cutting_unit).first()
    if fg and fg.warehouse_id != fg_warehouse.id:
        raise ValueError("Gudang FG harus sama dengan gudang FG sebelumnya.")

    move_qty_good = Decimal(qty_good)
    move_qty_defect = Decimal(qty_defect)
    cutting_unit.qty_remaining = int(cutting_unit.qty_remaining) - total
    if qty_defect > 0:
        cutting_unit.qty_defect = int(cutting_unit.qty_defect) + int(qty_defect)
    if cutting_unit.qty_remaining <= 0:
        cutting_unit.qty_remaining = 0
        cutting_unit.status = CuttingUnitStatus.FINISHED
    cutting_unit.save(update_fields=["status", "qty_remaining", "qty_defect", "updated_at"])

    new_fg: FinishedGood | None = None
    if qty_good > 0:
        per_unit_cost = Decimal(cutting_unit.cost_initial) + Decimal(sewing_cost_per_pcs)
        if fg:
            new_total_qty = int(fg.qty) + int(qty_good)
            if new_total_qty > 0:
                fg.total_cost = (
                    (Decimal(fg.total_cost) * Decimal(fg.qty))
                    + (per_unit_cost * Decimal(qty_good))
                ) / Decimal(new_total_qty)
            fg.qty = new_total_qty
            fg.qty_remaining = int(fg.qty_remaining) + int(qty_good)
            fg.status = FinishedGoodStatus.READY if fg.qty_remaining > 0 else fg.status
            fg.save(update_fields=["total_cost", "qty", "qty_remaining", "status", "updated_at"])
            new_fg = fg
        else:
            new_fg = FinishedGood.objects.create(
                cutting_unit=cutting_unit,
                product=cutting_unit.product,
                total_cost=per_unit_cost,
                qty=qty_good,
                qty_remaining=qty_good,
                warehouse=fg_warehouse,
                status=FinishedGoodStatus.READY,
            )
        create_ledger_entry(
            warehouse=cutting_unit.warehouse,
            item_type=LedgerItemType.CUTTING,
            item_id=cutting_unit.id,
            qty_out=move_qty_good,
            ref_type="FINISHED",
            ref_id=new_fg.id,
        )
        create_ledger_entry(
            warehouse=fg_warehouse,
            item_type=LedgerItemType.FG,
            item_id=new_fg.id,
            qty_in=move_qty_good,
            ref_type="FINISHED",
            ref_id=new_fg.id,
        )
    if qty_defect > 0:
        create_ledger_entry(
            warehouse=cutting_unit.warehouse,
            item_type=LedgerItemType.CUTTING,
            item_id=cutting_unit.id,
            qty_out=move_qty_defect,
            ref_type="DEFECT",
            ref_id=cutting_unit.id,
        )
    return new_fg


@transaction.atomic
def process_material_movement(movement: MaterialMovement) -> None:
    qty_in = Decimal("0")
    qty_out = Decimal("0")
    if movement.movement_type == MaterialMovementType.IN:
        qty_in = Decimal(movement.qty)
    else:
        qty_out = Decimal(movement.qty)
    create_ledger_entry(
        warehouse=movement.warehouse,
        item_type=LedgerItemType.MATERIAL,
        item_id=movement.material.id,
        qty_in=qty_in,
        qty_out=qty_out,
        ref_type="MATERIAL",
        ref_id=movement.id,
    )


@transaction.atomic
def process_sale(sale: Sale) -> None:
    if sale.processed:
        return
    total = Decimal("0")
    for item in sale.saleitem_set.all():
        amount = Decimal(item.qty) * Decimal(item.price)
        total += amount
        if item.item_type == SaleItemType.FABRIC:
            fabric = FabricItem.objects.get(id=item.item_id)
            fabric.length_remaining_m = Decimal(fabric.length_remaining_m) - Decimal(item.qty)
            if fabric.length_remaining_m <= 0:
                fabric.status = FabricStatus.TERJUAL
            elif fabric.length_remaining_m < fabric.length_initial_m:
                fabric.status = FabricStatus.PARSIAL
            else:
                fabric.status = FabricStatus.UTUH
            fabric.save(update_fields=["length_remaining_m", "status", "updated_at"])
            create_ledger_entry(
                warehouse=fabric.warehouse,
                item_type=LedgerItemType.FABRIC,
                item_id=fabric.id,
                qty_out=Decimal(item.qty),
                ref_type="SALE",
                ref_id=sale.id,
            )
        elif item.item_type == SaleItemType.FG:
            fg = FinishedGood.objects.get(id=item.item_id)
            fg.qty_remaining = Decimal(fg.qty_remaining) - Decimal(item.qty)
            if fg.qty_remaining <= 0:
                fg.status = FinishedGoodStatus.SOLD
                fg.qty_remaining = 0
            fg.save(update_fields=["status", "qty_remaining", "updated_at"])
            create_ledger_entry(
                warehouse=fg.warehouse,
                item_type=LedgerItemType.FG,
                item_id=fg.id,
                qty_out=Decimal(item.qty),
                ref_type="SALE",
                ref_id=sale.id,
            )
        elif item.item_type == SaleItemType.BUNDLE:
            bundle = BundleStock.objects.get(id=item.item_id)
            bundle.qty_remaining = Decimal(bundle.qty_remaining) - Decimal(item.qty)
            if bundle.qty_remaining <= 0:
                bundle.status = FinishedGoodStatus.SOLD
                bundle.qty_remaining = 0
            bundle.save(update_fields=["status", "qty_remaining", "updated_at"])
            create_ledger_entry(
                warehouse=bundle.warehouse,
                item_type=LedgerItemType.BUNDLE,
                item_id=bundle.id,
                qty_out=Decimal(item.qty),
                ref_type="SALE",
                ref_id=sale.id,
            )
    sale.total_amount = total
    sale.processed = True
    sale.processed_at = timezone.now()
    sale.save(update_fields=["total_amount", "processed", "processed_at", "updated_at"])


@dataclass
class ClosingResult:
    period: ClosingPeriod
    allocated_cost_per_unit: Decimal


@transaction.atomic
def run_closing(year: int, month: int) -> ClosingResult:
    start_date = date(year, month, 1)
    end_date = date(year, month, monthrange(year, month)[1])
    inventory_method = get_inventory_method()

    opening_qty = (
        WarehouseStockLedger.objects.filter(
            item_type=LedgerItemType.MATERIAL, datetime__lt=start_date
        ).aggregate(total=Sum(F("qty_in") - F("qty_out")))
    )["total"] or Decimal("0")
    ending_qty = (
        WarehouseStockLedger.objects.filter(
            item_type=LedgerItemType.MATERIAL, datetime__lte=end_date
        ).aggregate(total=Sum(F("qty_in") - F("qty_out")))
    )["total"] or Decimal("0")
    purchased_qty = (
        WarehouseStockLedger.objects.filter(
            item_type=LedgerItemType.MATERIAL,
            datetime__date__gte=start_date,
            datetime__date__lte=end_date,
            qty_in__gt=0,
        ).aggregate(total=Sum("qty_in"))
    )["total"] or Decimal("0")

    avg_price = Material.objects.aggregate(avg=Avg("price"))["avg"] or Decimal("0")
    total_material_cost = (opening_qty + purchased_qty - ending_qty) * Decimal(avg_price)

    cutting_units = CuttingUnit.objects.filter(
        batch__cut_date__gte=start_date, batch__cut_date__lte=end_date
    )
    total_units = (
        cutting_units.aggregate(total=Sum("qty")).get("total") or 0
    )
    allocated_cost_per_unit = Decimal("0")
    if total_units > 0:
        allocated_cost_per_unit = Decimal(total_material_cost) / Decimal(total_units)
        for unit in cutting_units:
            unit.cost_initial = Decimal(unit.cost_initial) + allocated_cost_per_unit
            unit.save(update_fields=["cost_initial", "updated_at"])

    period, _ = ClosingPeriod.objects.update_or_create(
        year=year,
        month=month,
        defaults={
            "inventory_method": inventory_method,
            "total_material_cost": total_material_cost,
            "total_units": total_units,
        },
    )
    return ClosingResult(period=period, allocated_cost_per_unit=allocated_cost_per_unit)
