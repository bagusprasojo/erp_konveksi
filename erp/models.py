from __future__ import annotations

import uuid
from datetime import date

from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(default=timezone.now, editable=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class InventoryMethod(models.TextChoices):
    FIFO = "FIFO", "FIFO"
    AVERAGE = "AVERAGE", "Average"


class CompanySetting(models.Model):
    inventory_method = models.CharField(
        max_length=10, choices=InventoryMethod.choices, default=InventoryMethod.FIFO
    )

    def __str__(self) -> str:
        return f"Metode Persediaan: {self.inventory_method}"


class Supplier(TimeStampedModel):
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=50, blank=True)
    address = models.TextField(blank=True)

    def __str__(self) -> str:
        return self.name


class WarehouseType(models.TextChoices):
    RAW = "RAW", "Raw"
    WIP = "WIP", "WIP"
    FG = "FG", "FG"
    SYSTEM = "SYSTEM", "SYSTEM"


class Warehouse(TimeStampedModel):
    name = models.CharField(max_length=100, unique=True)
    type = models.CharField(max_length=10, choices=WarehouseType.choices)

    def __str__(self) -> str:
        return f"{self.name} ({self.type})"


class FabricSeries(TimeStampedModel):
    code = models.CharField(max_length=50, unique=True)
    motif = models.CharField(max_length=120, blank=True)
    supplier = models.ForeignKey(
        Supplier, on_delete=models.SET_NULL, null=True, blank=True
    )
    notes = models.TextField(blank=True)

    def __str__(self) -> str:
        return self.code


class FabricSeriesColor(TimeStampedModel):
    series = models.ForeignKey(FabricSeries, on_delete=models.CASCADE, related_name="colors")
    name = models.CharField(max_length=60)

    class Meta:
        unique_together = ("series", "name")

    def __str__(self) -> str:
        return f"{self.series.code} - {self.name}"


class FabricReceipt(TimeStampedModel):
    series = models.ForeignKey(FabricSeries, on_delete=models.PROTECT)
    supplier = models.ForeignKey(
        Supplier, on_delete=models.SET_NULL, null=True, blank=True
    )
    receipt_date = models.DateField(default=date.today)
    price_per_meter = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    warehouse = models.ForeignKey(
        Warehouse, on_delete=models.PROTECT, null=True, blank=True
    )
    notes = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"Receipt {self.series.code} - {self.receipt_date}"


class FabricBundle(TimeStampedModel):
    receipt = models.ForeignKey(FabricReceipt, on_delete=models.PROTECT)
    code = models.CharField(max_length=50)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ("receipt", "code")

    def __str__(self) -> str:
        return f"{self.receipt.series.code} / {self.code}"


class FabricStatus(models.TextChoices):
    UTUH = "UTUH", "UTUH"
    PARSIAL = "PARSIAL", "PARSIAL"
    HABIS = "HABIS", "HABIS"
    TERJUAL = "TERJUAL", "TERJUAL"


class FabricItem(TimeStampedModel):
    bundle = models.ForeignKey(
        FabricBundle, on_delete=models.PROTECT, null=True, blank=True, related_name="items"
    )
    color = models.CharField(max_length=60, blank=True)
    length_initial_m = models.DecimalField(max_digits=12, decimal_places=2)
    length_remaining_m = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(
        max_length=10, choices=FabricStatus.choices, default=FabricStatus.UTUH
    )
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT)
    purchase_price_per_meter = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notes = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"{self.series_code} - {self.color} ({self.length_remaining_m} m)"

    @property
    def series(self) -> FabricSeries | None:
        if self.bundle and self.bundle.receipt:
            return self.bundle.receipt.series
        return None

    @property
    def series_code(self) -> str:
        return self.series.code if self.series else "-"

    @property
    def bundle_code(self) -> str:
        return self.bundle.code if self.bundle else "-"


class ProductSeries(TimeStampedModel):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=120)
    size = models.CharField(max_length=30, blank=True)
    motif = models.CharField(max_length=120, blank=True)
    notes = models.TextField(blank=True)

    def __str__(self) -> str:
        parts = [self.code, self.name]
        if self.size:
            parts.append(self.size)
        if self.motif:
            parts.append(self.motif)
        return " - ".join([parts[0], " ".join(parts[1:])]).strip()


class Product(TimeStampedModel):
    series = models.ForeignKey(
        ProductSeries, on_delete=models.PROTECT, null=True, blank=True
    )
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=120)
    color = models.CharField(max_length=50, blank=True)
    selling_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self) -> str:
        if self.series and self.color:
            return f"{self.code} - {self.series.code} {self.name} ({self.color})"
        if self.series:
            return f"{self.code} - {self.series.code} {self.name}"
        return f"{self.code} - {self.name}"


class Material(TimeStampedModel):
    name = models.CharField(max_length=120)
    unit = models.CharField(max_length=30)
    price = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self) -> str:
        return self.name


class Subcontractor(TimeStampedModel):
    name = models.CharField(max_length=120, unique=True)
    warehouse = models.OneToOneField(Warehouse, on_delete=models.PROTECT)

    def __str__(self) -> str:
        return self.name


class CuttingBatch(TimeStampedModel):
    cut_date = models.DateField(default=date.today)
    result_qty = models.PositiveIntegerField()
    cutting_cost_per_pcs = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    wip_warehouse = models.ForeignKey(
        Warehouse, on_delete=models.PROTECT, related_name="cutting_batches"
    )
    notes = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"Cutting {self.product.code} ({self.cut_date})"

    @property
    def fabric_count(self) -> int:
        return self.fabrics.count()

    @property
    def total_used_length(self):
        return (
            self.fabrics.aggregate(total=models.Sum("used_length_m")).get("total")
            or 0
        )


class CuttingBatchFabric(TimeStampedModel):
    batch = models.ForeignKey(CuttingBatch, on_delete=models.CASCADE, related_name="fabrics")
    fabric_item = models.ForeignKey(FabricItem, on_delete=models.PROTECT)
    used_length_m = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        unique_together = ("batch", "fabric_item")

    def __str__(self) -> str:
        return f"{self.batch_id} - {self.fabric_item_id}"


class CuttingUnitStatus(models.TextChoices):
    READY = "READY", "READY"
    IN_TRANSIT = "IN_TRANSIT", "IN_TRANSIT"
    AT_SUBCON = "AT_SUBCON", "AT_SUBCON"
    FINISHED = "FINISHED", "FINISHED"
    DEFECT = "DEFECT", "DEFECT"


class CuttingUnit(TimeStampedModel):
    batch = models.ForeignKey(CuttingBatch, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    cost_initial = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    qty = models.PositiveIntegerField(default=1)
    qty_remaining = models.PositiveIntegerField(default=1)
    qty_defect = models.PositiveIntegerField(default=0)
    status = models.CharField(
        max_length=12, choices=CuttingUnitStatus.choices, default=CuttingUnitStatus.READY
    )
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT)

    def __str__(self) -> str:
        return f"CU-{self.id}"


class FinishedGoodStatus(models.TextChoices):
    READY = "READY", "READY"
    SOLD = "SOLD", "SOLD"
    CONSUMED = "CONSUMED", "CONSUMED"


class FinishedGood(TimeStampedModel):
    cutting_unit = models.ForeignKey(
        CuttingUnit, on_delete=models.PROTECT, null=True, blank=True
    )
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    total_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    qty = models.PositiveIntegerField(default=1)
    qty_remaining = models.PositiveIntegerField(default=1)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT)
    status = models.CharField(
        max_length=10, choices=FinishedGoodStatus.choices, default=FinishedGoodStatus.READY
    )

    def __str__(self) -> str:
        return f"FG-{self.id}"


class BundleProduct(TimeStampedModel):
    series = models.ForeignKey(
        ProductSeries, on_delete=models.PROTECT, null=True, blank=True
    )
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=120)
    selling_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notes = models.TextField(blank=True)

    def __str__(self) -> str:
        if self.series:
            return f"{self.code} - {self.series.code} {self.name}"
        return f"{self.code} - {self.name}"

    @property
    def bundle_size(self) -> int:
        return sum(self.components.values_list("qty", flat=True))


class BundleComponent(TimeStampedModel):
    bundle_product = models.ForeignKey(
        BundleProduct, on_delete=models.CASCADE, related_name="components"
    )
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    qty = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ("bundle_product", "product")

    def __str__(self) -> str:
        return f"{self.bundle_product.code} - {self.product.code} ({self.qty})"


class BundleStock(TimeStampedModel):
    bundle_product = models.ForeignKey(BundleProduct, on_delete=models.PROTECT)
    total_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    qty = models.PositiveIntegerField(default=1)
    qty_remaining = models.PositiveIntegerField(default=1)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT)
    status = models.CharField(
        max_length=10, choices=FinishedGoodStatus.choices, default=FinishedGoodStatus.READY
    )

    def __str__(self) -> str:
        return f"BUNDLE-{self.id}"


class BundlingTransaction(TimeStampedModel):
    bundle_product = models.ForeignKey(BundleProduct, on_delete=models.PROTECT)
    bundle_qty = models.PositiveIntegerField(default=1)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT)
    transaction_date = models.DateField(default=date.today)
    note = models.TextField(blank=True)
    bundle_stock = models.ForeignKey(
        BundleStock, on_delete=models.PROTECT, null=True, blank=True
    )

    def __str__(self) -> str:
        return f"Bundling {self.bundle_product.code} {self.bundle_qty}"


class UnbundlingTransaction(TimeStampedModel):
    bundle_stock = models.ForeignKey(BundleStock, on_delete=models.PROTECT)
    qty = models.PositiveIntegerField(default=1)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT)
    transaction_date = models.DateField(default=date.today)
    note = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"Unbundling {self.bundle_stock_id} {self.qty}"


class FinishedGoodReceipt(TimeStampedModel):
    subcontractor = models.ForeignKey(
        Subcontractor, on_delete=models.PROTECT, null=True, blank=True
    )
    fg_warehouse = models.ForeignKey(
        Warehouse, on_delete=models.PROTECT, related_name="fg_receipts"
    )
    received_date = models.DateField(default=date.today)
    sewing_cost_per_pcs = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    note = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"FG Receipt {self.received_date}"


class FinishedGoodReceiptItem(TimeStampedModel):
    receipt = models.ForeignKey(FinishedGoodReceipt, on_delete=models.CASCADE)
    cutting_unit = models.ForeignKey(CuttingUnit, on_delete=models.PROTECT)
    finished_good = models.ForeignKey(
        FinishedGood, on_delete=models.PROTECT, null=True, blank=True
    )
    qty_good = models.PositiveIntegerField(default=0)
    qty_defect = models.PositiveIntegerField(default=0)

    def __str__(self) -> str:
        return f"FG Receipt Item {self.receipt_id}"


class LedgerItemType(models.TextChoices):
    FABRIC = "FABRIC", "FABRIC"
    CUTTING = "CUTTING", "CUTTING"
    FG = "FG", "FG"
    BUNDLE = "BUNDLE", "BUNDLE"
    MATERIAL = "MATERIAL", "MATERIAL"


class WarehouseStockLedger(TimeStampedModel):
    datetime = models.DateTimeField(default=timezone.now)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT)
    item_type = models.CharField(max_length=10, choices=LedgerItemType.choices)
    item_id = models.UUIDField()
    qty_in = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    qty_out = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    ref_type = models.CharField(max_length=60, blank=True)
    ref_id = models.UUIDField(null=True, blank=True)

    def __str__(self) -> str:
        return f"{self.item_type} {self.item_id}"


class TransferStatus(models.TextChoices):
    DRAFT = "DRAFT", "DRAFT"
    SENT = "SENT", "SENT"
    RECEIVED = "RECEIVED", "RECEIVED"


class WarehouseTransfer(TimeStampedModel):
    from_warehouse = models.ForeignKey(
        Warehouse, on_delete=models.PROTECT, related_name="transfer_out"
    )
    to_warehouse = models.ForeignKey(
        Warehouse, on_delete=models.PROTECT, related_name="transfer_in"
    )
    status = models.CharField(
        max_length=10, choices=TransferStatus.choices, default=TransferStatus.DRAFT
    )
    sent_at = models.DateTimeField(null=True, blank=True)
    received_at = models.DateTimeField(null=True, blank=True)
    note = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"Transfer {self.from_warehouse} -> {self.to_warehouse}"


class WarehouseTransferItem(TimeStampedModel):
    transfer = models.ForeignKey(WarehouseTransfer, on_delete=models.CASCADE)
    item_type = models.CharField(max_length=10, choices=LedgerItemType.choices)
    item_id = models.UUIDField()
    qty = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self) -> str:
        return f"{self.item_type} {self.qty}"


class MaterialMovementType(models.TextChoices):
    IN = "IN", "IN"
    OUT = "OUT", "OUT"


class MaterialMovement(TimeStampedModel):
    material = models.ForeignKey(Material, on_delete=models.PROTECT)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT)
    movement_type = models.CharField(
        max_length=3, choices=MaterialMovementType.choices, default=MaterialMovementType.IN
    )
    qty = models.DecimalField(max_digits=12, decimal_places=2)
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    note = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"{self.material.name} {self.movement_type}"


class Sale(TimeStampedModel):
    sale_date = models.DateField(default=date.today)
    customer_name = models.CharField(max_length=120, blank=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    processed = models.BooleanField(default=False)
    processed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return f"Sale {self.sale_date}"


class SaleItemType(models.TextChoices):
    FABRIC = "FABRIC", "FABRIC"
    FG = "FG", "FG"
    BUNDLE = "BUNDLE", "BUNDLE"


class SaleItem(TimeStampedModel):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE)
    item_type = models.CharField(max_length=10, choices=SaleItemType.choices)
    item_id = models.UUIDField()
    qty = models.DecimalField(max_digits=12, decimal_places=2)
    price = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self) -> str:
        return f"{self.item_type} {self.qty}"


class ClosingPeriod(TimeStampedModel):
    year = models.PositiveIntegerField()
    month = models.PositiveIntegerField()
    inventory_method = models.CharField(max_length=10, choices=InventoryMethod.choices)
    total_material_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_units = models.PositiveIntegerField(default=0)
    note = models.TextField(blank=True)

    class Meta:
        unique_together = ("year", "month")

    def __str__(self) -> str:
        return f"Closing {self.month}/{self.year}"
