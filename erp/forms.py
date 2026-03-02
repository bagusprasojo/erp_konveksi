from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID

from django import forms

from .models import (
    ClosingPeriod,
    CuttingBatch,
    CuttingBatchFabric,
    FabricItem,
    FabricReceipt,
    FabricBundle,
    FabricSeriesColor,
    CuttingUnit,
    FinishedGood,
    BundleStock,
    FinishedGoodReceipt,
    Product,
    ProductSeries,
    LedgerItemType,
    MaterialMovement,
    Sale,
    SaleItemType,
    Subcontractor,
    Warehouse,
    WarehouseTransfer,
    BundleProduct,
    BundleComponent,
    BundlingTransaction,
    UnbundlingTransaction,
)


class DateInput(forms.DateInput):
    input_type = "date"
    format = "%Y-%m-%d"


class FabricItemForm(forms.ModelForm):
    class Meta:
        model = FabricItem
        fields = [
            "bundle",
            "color",
            "length_initial_m",
            "length_remaining_m",
            "status",
            "warehouse",
            "purchase_price_per_meter",
            "notes",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["length_remaining_m"].required = False
        self.fields["bundle"].required = True

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("length_remaining_m") is None:
            cleaned["length_remaining_m"] = cleaned.get("length_initial_m")
        return cleaned


class FabricReceiptForm(forms.ModelForm):
    class Meta:
        model = FabricReceipt
        fields = ["series", "supplier", "receipt_date", "price_per_meter", "warehouse", "notes"]
        widgets = {"receipt_date": DateInput()}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.widgets.TextInput):
                field.widget.attrs["class"] = "form-control"
            if isinstance(field.widget, forms.widgets.Select):
                field.widget.attrs["class"] = "form-select"
            if isinstance(field.widget, forms.widgets.NumberInput):
                field.widget.attrs["class"] = "form-control"
            if isinstance(field.widget, forms.widgets.Textarea):
                field.widget.attrs["class"] = "form-control"

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("warehouse") is None:
            raise forms.ValidationError("Gudang penerimaan wajib diisi.")
        return cleaned


class FabricBundleReceiveForm(forms.Form):
    def __init__(self, *args, **kwargs):
        colors = kwargs.pop("colors", None) or []
        super().__init__(*args, **kwargs)
        self.color_fields = []
        for idx, color in enumerate(colors, start=1):
            color_field = f"color_{idx}"
            length_field = f"length_{idx}"
            self.fields[color_field] = forms.CharField(max_length=60, initial=color)
            self.fields[length_field] = forms.DecimalField(max_digits=12, decimal_places=2)
            self.fields[color_field].widget.attrs["class"] = "form-control"
            self.fields[length_field].widget.attrs["class"] = "form-control"
            self.color_fields.append((color_field, length_field))


class FabricItemQtyForm(forms.Form):
    length_initial_m = forms.DecimalField(max_digits=12, decimal_places=2)

    def __init__(self, *args, **kwargs):
        self.item = kwargs.pop("item", None)
        super().__init__(*args, **kwargs)
        self.fields["length_initial_m"].widget.attrs["class"] = "form-control"

    def clean(self):
        cleaned = super().clean()
        if not self.item:
            raise forms.ValidationError("Item tidak ditemukan.")
        new_length = cleaned.get("length_initial_m")
        if new_length is None or new_length <= 0:
            raise forms.ValidationError("Panjang harus lebih dari 0.")
        used = self.item.length_initial_m - self.item.length_remaining_m
        if new_length < used:
            raise forms.ValidationError("Panjang baru tidak boleh lebih kecil dari pemakaian.")
        return cleaned


class FabricSeriesColorForm(forms.ModelForm):
    class Meta:
        model = FabricSeriesColor
        fields = ["name"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["name"].widget.attrs["class"] = "form-control"


def _build_product_name(series: ProductSeries, color: str) -> str:
    parts = [series.name]
    if series.size:
        parts.append(series.size)
    if color:
        parts.append(color)
    return " ".join(part.strip() for part in parts if part).strip()


def _generate_product_code(series: ProductSeries, exclude_id=None) -> str:
    prefix = f"{series.code}-"
    qs = Product.objects.filter(series=series, code__startswith=prefix)
    if exclude_id:
        qs = qs.exclude(id=exclude_id)
    max_counter = 0
    for code in qs.values_list("code", flat=True):
        suffix = code.replace(prefix, "", 1)
        if suffix.isdigit():
            max_counter = max(max_counter, int(suffix))
    counter = max_counter + 1
    return f"{prefix}{counter:02d}"


def _generate_bundle_code(series: ProductSeries, exclude_id=None) -> str:
    prefix = f"BND-{series.code}-"
    qs = BundleProduct.objects.filter(series=series, code__startswith=prefix)
    if exclude_id:
        qs = qs.exclude(id=exclude_id)
    max_counter = 0
    for code in qs.values_list("code", flat=True):
        suffix = code.replace(prefix, "", 1)
        if suffix.isdigit():
            max_counter = max(max_counter, int(suffix))
    counter = max_counter + 1
    return f"{prefix}{counter:02d}"


def _build_bundle_name(series: ProductSeries) -> str:
    parts = ["Bundling", series.name]
    if series.size:
        parts.append(series.size)
    if series.motif:
        parts.append(series.motif)
    return " ".join(part.strip() for part in parts if part).strip()


class ProductManufakturForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["series", "code", "color", "name", "selling_price"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["series"].required = True
        self.fields["series"].widget.attrs["class"] = "form-select"
        self.fields["code"].widget.attrs["class"] = "form-control"
        self.fields["code"].widget.attrs["readonly"] = True
        self.fields["code"].required = False
        self.fields["color"].widget.attrs["class"] = "form-control"
        self.fields["name"].widget.attrs["class"] = "form-control"
        self.fields["selling_price"].widget.attrs["class"] = "form-control"

    def clean(self):
        cleaned = super().clean()
        series = cleaned.get("series")
        color = (cleaned.get("color") or "").strip()
        name = (cleaned.get("name") or "").strip()
        if not series:
            raise forms.ValidationError("Seri produk wajib diisi.")
        if not self.instance.pk:
            cleaned["code"] = _generate_product_code(series, exclude_id=self.instance.pk)
            if not name:
                cleaned["name"] = _build_product_name(series, color)
        else:
            if not cleaned.get("code"):
                cleaned["code"] = self.instance.code
            if not name:
                cleaned["name"] = self.instance.name
        return cleaned


class CuttingBatchForm(forms.ModelForm):
    class Meta:
        model = CuttingBatch
        fields = [
            "cut_date",
            "result_qty",
            "cutting_cost_per_pcs",
            "product",
            "wip_warehouse",
            "notes",
        ]
        widgets = {"cut_date": DateInput()}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["wip_warehouse"].queryset = Warehouse.objects.filter(type="WIP")


class CuttingBatchFabricForm(forms.ModelForm):
    class Meta:
        model = CuttingBatchFabric
        fields = ["fabric_item", "used_length_m"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["fabric_item"].queryset = FabricItem.objects.filter(length_remaining_m__gt=0)
        self.fields["fabric_item"].widget.attrs["class"] = "form-select"
        self.fields["used_length_m"].widget.attrs["class"] = "form-control"


class WarehouseTransferForm(forms.ModelForm):
    class Meta:
        model = WarehouseTransfer
        fields = ["from_warehouse", "to_warehouse", "note"]


class TransferItemEntryForm(forms.Form):
    item_type = forms.ChoiceField(
        choices=[
            (LedgerItemType.FABRIC, "FABRIC"),
            (LedgerItemType.CUTTING, "CUTTING"),
            (LedgerItemType.FG, "FG"),
            (LedgerItemType.BUNDLE, "BUNDLE"),
        ]
    )
    item_id = forms.ChoiceField(choices=[])
    qty = forms.DecimalField(max_digits=12, decimal_places=2)

    def __init__(self, *args, **kwargs):
        allowed_ids = kwargs.pop("allowed_ids", None) or {}
        self.from_warehouse = kwargs.pop("from_warehouse", None)
        super().__init__(*args, **kwargs)
        allowed_types = [choice for choice in self.fields["item_type"].choices if choice[0] in allowed_ids]
        self.fields["item_type"].choices = allowed_types
        self.allowed_ids = {key: {row["id"] for row in rows} for key, rows in allowed_ids.items()}
        all_choices = []
        for key, rows in allowed_ids.items():
            for row in rows:
                all_choices.append((row["id"], row["label"]))
        self.fields["item_id"].choices = all_choices
        self.fields["item_id"].help_text = "Pilih item dari daftar sesuai tipe."

    def clean(self):
        cleaned = super().clean()
        item_type = cleaned.get("item_type")
        item_id = cleaned.get("item_id")
        qty = cleaned.get("qty")
        if item_type and item_id:
            allowed = self.allowed_ids.get(item_type, set())
            if item_id not in allowed:
                raise forms.ValidationError("Item tidak valid untuk tipe yang dipilih.")
            try:
                item_uuid = UUID(item_id)
            except ValueError as exc:
                raise forms.ValidationError("Format item tidak valid.") from exc
            if item_type == LedgerItemType.FABRIC:
                fabric = FabricItem.objects.filter(id=item_uuid).first()
                if not fabric:
                    raise forms.ValidationError("Kain tidak ditemukan.")
                if self.from_warehouse and fabric.warehouse_id != self.from_warehouse.id:
                    raise forms.ValidationError("Kain tidak berada di gudang asal.")
                if qty is None or qty <= 0:
                    raise forms.ValidationError("Qty harus lebih dari 0.")
                if qty != fabric.length_remaining_m:
                    raise forms.ValidationError("Untuk kain, qty harus sama dengan sisa panjang.")
            if item_type == LedgerItemType.CUTTING:
                cutting = CuttingUnit.objects.filter(id=item_uuid).first()
                if not cutting:
                    raise forms.ValidationError("Cutting unit tidak ditemukan.")
                if self.from_warehouse and cutting.warehouse_id != self.from_warehouse.id:
                    raise forms.ValidationError("Cutting unit tidak berada di gudang asal.")
                if qty is None or qty <= 0:
                    raise forms.ValidationError("Qty harus lebih dari 0.")
                if qty != Decimal(cutting.qty_remaining):
                    raise forms.ValidationError("Qty harus sama dengan sisa WIP.")
            if item_type == LedgerItemType.FG:
                fg = FinishedGood.objects.filter(id=item_uuid, status="READY").first()
                if not fg:
                    raise forms.ValidationError("Barang jadi tidak ditemukan atau belum siap.")
                if self.from_warehouse and fg.warehouse_id != self.from_warehouse.id:
                    raise forms.ValidationError("Barang jadi tidak berada di gudang asal.")
                if qty is None or qty <= 0:
                    raise forms.ValidationError("Qty harus lebih dari 0.")
                if qty != Decimal(fg.qty_remaining):
                    raise forms.ValidationError("Qty harus sama dengan sisa barang jadi.")
            if item_type == LedgerItemType.BUNDLE:
                bundle = BundleStock.objects.filter(id=item_uuid, status="READY").first()
                if not bundle:
                    raise forms.ValidationError("Bundling tidak ditemukan atau belum siap.")
                if self.from_warehouse and bundle.warehouse_id != self.from_warehouse.id:
                    raise forms.ValidationError("Bundling tidak berada di gudang asal.")
                if qty is None or qty <= 0:
                    raise forms.ValidationError("Qty harus lebih dari 0.")
                if qty != Decimal(bundle.qty_remaining):
                    raise forms.ValidationError("Qty harus sama dengan sisa bundling.")
        return cleaned


class MaterialMovementForm(forms.ModelForm):
    class Meta:
        model = MaterialMovement
        fields = ["material", "warehouse", "movement_type", "qty", "unit_cost", "note"]


class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ["sale_date", "customer_name", "notes"]
        widgets = {"sale_date": DateInput()}


class SaleItemEntryForm(forms.Form):
    item_type = forms.ChoiceField(choices=SaleItemType.choices)
    item_id = forms.ChoiceField(choices=[])
    qty = forms.DecimalField(max_digits=12, decimal_places=2)
    price = forms.DecimalField(max_digits=12, decimal_places=2)

    def __init__(self, *args, **kwargs):
        allowed_ids = kwargs.pop("allowed_ids", None) or {}
        super().__init__(*args, **kwargs)
        allowed_types = [choice for choice in SaleItemType.choices if choice[0] in allowed_ids]
        self.fields["item_type"].choices = allowed_types
        self.allowed_ids = {key: {row["id"] for row in rows} for key, rows in allowed_ids.items()}
        all_choices = []
        for key, rows in allowed_ids.items():
            for row in rows:
                all_choices.append((row["id"], row["label"]))
        self.fields["item_id"].choices = all_choices
        self.fields["item_id"].help_text = "Pilih item dari daftar sesuai tipe."

    def clean(self):
        cleaned = super().clean()
        item_type = cleaned.get("item_type")
        item_id = cleaned.get("item_id")
        qty = cleaned.get("qty")
        if item_type and item_id:
            allowed = self.allowed_ids.get(item_type, set())
            if item_id not in allowed:
                raise forms.ValidationError("Item tidak valid untuk tipe yang dipilih.")
            try:
                item_uuid = UUID(item_id)
            except ValueError as exc:
                raise forms.ValidationError("Format item tidak valid.") from exc
            if item_type == SaleItemType.FABRIC:
                fabric = FabricItem.objects.filter(id=item_uuid).first()
                if not fabric:
                    raise forms.ValidationError("Kain tidak ditemukan.")
                if qty is None or qty <= 0:
                    raise forms.ValidationError("Qty harus lebih dari 0.")
                if qty > fabric.length_remaining_m:
                    raise forms.ValidationError("Qty melebihi sisa kain.")
            if item_type == SaleItemType.FG:
                fg = FinishedGood.objects.filter(id=item_uuid, status="READY").first()
                if not fg:
                    raise forms.ValidationError("Barang jadi tidak ditemukan atau sudah terjual.")
                if qty is None or qty <= 0:
                    raise forms.ValidationError("Qty harus lebih dari 0.")
                if qty > Decimal(fg.qty_remaining):
                    raise forms.ValidationError("Qty melebihi sisa barang jadi.")
            if item_type == SaleItemType.BUNDLE:
                bundle = BundleStock.objects.filter(id=item_uuid, status="READY").first()
                if not bundle:
                    raise forms.ValidationError("Bundling tidak ditemukan atau sudah habis.")
                if qty is None or qty <= 0:
                    raise forms.ValidationError("Qty harus lebih dari 0.")
                if qty > Decimal(bundle.qty_remaining):
                    raise forms.ValidationError("Qty melebihi sisa bundling.")
        return cleaned


class ClosingPeriodForm(forms.ModelForm):
    class Meta:
        model = ClosingPeriod
        fields = ["year", "month", "note"]


class SubconDispatchMultiForm(forms.Form):
    cutting_unit_ids = forms.CharField(widget=forms.HiddenInput())
    qty_sends = forms.CharField(widget=forms.HiddenInput())
    subcontractor = forms.ModelChoiceField(queryset=Subcontractor.objects.none())
    from_warehouse = forms.ModelChoiceField(queryset=Warehouse.objects.none())
    note = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 2}))

    def __init__(self, *args, **kwargs):
        subcon_qs = kwargs.pop("subcon_qs", Subcontractor.objects.none())
        warehouse_qs = kwargs.pop("warehouse_qs", Warehouse.objects.none())
        super().__init__(*args, **kwargs)
        self.fields["subcontractor"].queryset = subcon_qs
        self.fields["subcontractor"].widget.attrs["class"] = "form-select"
        self.fields["from_warehouse"].queryset = warehouse_qs
        self.fields["from_warehouse"].widget.attrs["class"] = "form-select"
        self.fields["from_warehouse"].widget.attrs["x-model"] = "selectedWarehouseId"
        self.fields["note"].widget.attrs["class"] = "form-control"

    def clean(self):
        cleaned = super().clean()
        ids_raw = (cleaned.get("cutting_unit_ids") or "").strip()
        qty_raw = (cleaned.get("qty_sends") or "").strip()
        from_wh = cleaned.get("from_warehouse")
        if not from_wh:
            raise forms.ValidationError("Gudang asal wajib dipilih.")
        if not ids_raw or not qty_raw:
            raise forms.ValidationError("Tambahkan minimal satu item WIP.")
        ids = ids_raw.split(",")
        qtys = qty_raw.split(",")
        if len(ids) != len(qtys):
            raise forms.ValidationError("Data item tidak konsisten.")
        rows = []
        for unit_id, qty_str in zip(ids, qtys):
            unit_id = unit_id.strip()
            qty_str = qty_str.strip()
            if not unit_id:
                continue
            try:
                qty = int(qty_str)
            except ValueError as exc:
                raise forms.ValidationError("Qty harus angka.") from exc
            if qty <= 0:
                raise forms.ValidationError("Qty harus lebih dari 0.")
            rows.append((unit_id, qty))
        if not rows:
            raise forms.ValidationError("Tambahkan minimal satu item WIP.")
        cleaned["rows"] = rows
        return cleaned


class FinishedGoodReceiptForm(forms.ModelForm):
    class Meta:
        model = FinishedGoodReceipt
        fields = ["subcontractor", "received_date", "sewing_cost_per_pcs", "fg_warehouse", "note"]
        widgets = {"received_date": DateInput()}

    def __init__(self, *args, **kwargs):
        subcon_qs = kwargs.pop("subcon_qs", Subcontractor.objects.none())
        warehouse_qs = kwargs.pop("warehouse_qs", Warehouse.objects.none())
        super().__init__(*args, **kwargs)
        self.fields["subcontractor"].queryset = subcon_qs
        self.fields["subcontractor"].empty_label = "-- pilih subkon --"
        self.fields["subcontractor"].required = True
        self.fields["fg_warehouse"].queryset = warehouse_qs
        self.fields["subcontractor"].widget.attrs["class"] = "form-select"
        self.fields["subcontractor"].widget.attrs["x-model"] = "selectedSubconId"
        self.fields["received_date"].widget.attrs["class"] = "form-control"
        if self.fields["received_date"].initial is None:
            self.fields["received_date"].initial = date.today()
        self.fields["sewing_cost_per_pcs"].widget.attrs["class"] = "form-control"
        self.fields["fg_warehouse"].widget.attrs["class"] = "form-select"
        self.fields["note"].widget.attrs["class"] = "form-control"


class FinishedGoodReceiptDetailForm(forms.Form):
    cutting_unit_ids = forms.CharField(widget=forms.HiddenInput())
    qty_goods = forms.CharField(widget=forms.HiddenInput())
    qty_defects = forms.CharField(widget=forms.HiddenInput())

    def clean(self):
        cleaned = super().clean()
        ids_raw = (cleaned.get("cutting_unit_ids") or "").strip()
        goods_raw = (cleaned.get("qty_goods") or "").strip()
        defects_raw = (cleaned.get("qty_defects") or "").strip()
        if not ids_raw:
            raise forms.ValidationError("Tambahkan minimal satu cutting unit.")
        ids = ids_raw.split(",")
        goods = goods_raw.split(",")
        defects = defects_raw.split(",")
        if len(ids) != len(goods) or len(ids) != len(defects):
            raise forms.ValidationError("Data item tidak konsisten.")
        rows = []
        for unit_id, good_str, defect_str in zip(ids, goods, defects):
            unit_id = unit_id.strip()
            if not unit_id:
                continue
            try:
                qty_good = int(good_str.strip() or 0)
                qty_defect = int(defect_str.strip() or 0)
            except ValueError as exc:
                raise forms.ValidationError("Qty harus angka.") from exc
            if qty_good < 0 or qty_defect < 0:
                raise forms.ValidationError("Qty tidak boleh negatif.")
            if qty_good == 0 and qty_defect == 0:
                raise forms.ValidationError("Qty jadi atau defect harus lebih dari 0.")
            rows.append((unit_id, qty_good, qty_defect))
        if not rows:
            raise forms.ValidationError("Tambahkan minimal satu cutting unit.")
        cleaned["rows"] = rows
        return cleaned


class BundleProductForm(forms.ModelForm):
    class Meta:
        model = BundleProduct
        fields = ["series", "code", "name", "selling_price", "notes"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["series"].required = True
        self.fields["series"].widget.attrs["class"] = "form-select"
        self.fields["code"].widget.attrs["class"] = "form-control"
        self.fields["code"].widget.attrs["readonly"] = True
        self.fields["code"].required = False
        self.fields["name"].widget.attrs["class"] = "form-control"
        self.fields["selling_price"].widget.attrs["class"] = "form-control"
        self.fields["notes"].widget.attrs["class"] = "form-control"

    def clean(self):
        cleaned = super().clean()
        series = cleaned.get("series")
        name = (cleaned.get("name") or "").strip()
        if not series:
            raise forms.ValidationError("Seri produk wajib diisi.")
        if not self.instance.pk:
            cleaned["code"] = _generate_bundle_code(series, exclude_id=self.instance.pk)
            if not name:
                cleaned["name"] = _build_bundle_name(series)
        else:
            if not cleaned.get("code"):
                cleaned["code"] = self.instance.code
            if not name:
                cleaned["name"] = self.instance.name
        return cleaned


class BundleComponentForm(forms.ModelForm):
    class Meta:
        model = BundleComponent
        fields = ["product", "qty"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].widget.attrs["class"] = "form-select"
        self.fields["qty"].widget.attrs["class"] = "form-control"


class BundleProductDetailForm(forms.Form):
    product_ids = forms.CharField(widget=forms.HiddenInput())
    qtys = forms.CharField(widget=forms.HiddenInput())

    def clean(self):
        cleaned = super().clean()
        ids_raw = (cleaned.get("product_ids") or "").strip()
        qty_raw = (cleaned.get("qtys") or "").strip()
        if not ids_raw or not qty_raw:
            raise forms.ValidationError("Tambahkan minimal satu komponen bundling.")
        ids = [val.strip() for val in ids_raw.split(",") if val.strip()]
        qtys = [val.strip() for val in qty_raw.split(",") if val.strip()]
        if len(ids) != len(qtys):
            raise forms.ValidationError("Data komponen tidak konsisten.")
        rows = []
        seen = set()
        for product_id, qty_str in zip(ids, qtys):
            if product_id in seen:
                raise forms.ValidationError("Produk duplikat pada komponen bundling.")
            seen.add(product_id)
            try:
                qty = int(qty_str)
            except ValueError as exc:
                raise forms.ValidationError("Qty harus angka.") from exc
            if qty <= 0:
                raise forms.ValidationError("Qty harus lebih dari 0.")
            rows.append((product_id, qty))
        if not rows:
            raise forms.ValidationError("Tambahkan minimal satu komponen bundling.")
        cleaned["rows"] = rows
        return cleaned


class BundlingTransactionForm(forms.ModelForm):
    class Meta:
        model = BundlingTransaction
        fields = ["bundle_product", "bundle_qty", "warehouse", "transaction_date", "note"]
        widgets = {"transaction_date": DateInput()}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["bundle_product"].widget.attrs["class"] = "form-select"
        self.fields["bundle_qty"].widget.attrs["class"] = "form-control"
        self.fields["warehouse"].widget.attrs["class"] = "form-select"
        self.fields["transaction_date"].widget.attrs["class"] = "form-control"
        self.fields["note"].widget.attrs["class"] = "form-control"
        self.fields["warehouse"].queryset = Warehouse.objects.filter(type="FG")


class UnbundlingTransactionForm(forms.ModelForm):
    class Meta:
        model = UnbundlingTransaction
        fields = ["bundle_stock", "qty", "warehouse", "transaction_date", "note"]
        widgets = {"transaction_date": DateInput()}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["bundle_stock"].widget.attrs["class"] = "form-select"
        self.fields["qty"].widget.attrs["class"] = "form-control"
        self.fields["warehouse"].widget.attrs["class"] = "form-select"
        self.fields["transaction_date"].widget.attrs["class"] = "form-control"
        self.fields["note"].widget.attrs["class"] = "form-control"
        self.fields["bundle_stock"].queryset = BundleStock.objects.filter(
            status="READY", qty_remaining__gt=0
        )
        self.fields["warehouse"].queryset = Warehouse.objects.filter(type="FG")

    def clean(self):
        cleaned = super().clean()
        bundle_stock = cleaned.get("bundle_stock")
        warehouse = cleaned.get("warehouse")
        qty = cleaned.get("qty")
        if bundle_stock and warehouse and bundle_stock.warehouse_id != warehouse.id:
            raise forms.ValidationError("Gudang tidak sesuai dengan stok bundling.")
        if bundle_stock and qty and qty > bundle_stock.qty_remaining:
            raise forms.ValidationError("Qty melebihi sisa bundling.")
        return cleaned
