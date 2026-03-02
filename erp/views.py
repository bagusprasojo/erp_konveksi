from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseForbidden
from django.db.models import Avg, Count, F, Q, Sum
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, ListView, UpdateView

from .forms import (
    ClosingPeriodForm,
    CuttingBatchForm,
    CuttingBatchFabricForm,
    FabricItemForm,
    FabricReceiptForm,
    FabricBundleReceiveForm,
    FabricItemQtyForm,
    FabricSeriesColorForm,
    FinishedGoodReceiptForm,
    FinishedGoodReceiptDetailForm,
    ProductManufakturForm,
    BundleProductForm,
    BundleComponentForm,
    BundleProductDetailForm,
    BundlingTransactionForm,
    UnbundlingTransactionForm,
    MaterialMovementForm,
    SaleForm,
    SaleItemEntryForm,
    SubconDispatchMultiForm,
    TransferItemEntryForm,
    WarehouseTransferForm,
)
from .models import (
    ClosingPeriod,
    CuttingBatch,
    CuttingBatchFabric,
    CuttingUnit,
    CuttingUnitStatus,
    FabricItem,
    FabricReceipt,
    FabricBundle,
    FabricSeriesColor,
    FabricStatus,
    FabricSeries,
    FinishedGood,
    FinishedGoodReceipt,
    FinishedGoodReceiptItem,
    BundleProduct,
    BundleComponent,
    BundleStock,
    BundlingTransaction,
    UnbundlingTransaction,
    Material,
    MaterialMovement,
    Product,
    ProductSeries,
    Sale,
    SaleItem,
    SaleItemType,
    Subcontractor,
    Supplier,
    TransferStatus,
    Warehouse,
    WarehouseStockLedger,
    WarehouseTransfer,
    WarehouseTransferItem,
)
from .services import (
    create_ledger_entry,
    process_cutting_batch,
    process_material_movement,
    process_bundling,
    process_unbundling,
    process_sale,
    process_transfer_receive,
    process_transfer_send,
    receive_finished_goods,
    run_closing,
)


ROLE_ADMIN = "Admin"
ROLE_WAREHOUSE = "Admin Gudang"
ROLE_CUTTING = "Tukang Potong"
ROLE_SALES = "Bagian Toko"
ROLE_FINANCE = "Keuangan"
ROLE_OWNER = "Owner"


def role_required(*roles):
    def decorator(view_func):
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect("login")
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            if request.user.groups.filter(name__in=roles).exists():
                return view_func(request, *args, **kwargs)
            return HttpResponseForbidden("Anda tidak punya akses.")

        return _wrapped

    return decorator


@login_required
def dashboard(request):
    fabric_count = FabricItem.objects.count()
    cutting_ready = (
        CuttingUnit.objects.filter(status=CuttingUnitStatus.READY).aggregate(total=Sum("qty_remaining"))[
            "total"
        ]
        or 0
    )
    cutting_subcon = (
        CuttingUnit.objects.filter(status=CuttingUnitStatus.AT_SUBCON).aggregate(
            total=Sum("qty_remaining")
        )["total"]
        or 0
    )
    fg_ready = (
        FinishedGood.objects.filter(status="READY").aggregate(total=Sum("qty_remaining"))["total"]
        or 0
    )
    sales_count = Sale.objects.count()
    return render(
        request,
        "erp/dashboard.html",
        {
            "fabric_count": fabric_count,
            "cutting_ready": cutting_ready,
            "cutting_subcon": cutting_subcon,
            "fg_ready": fg_ready,
            "sales_count": sales_count,
        },
    )


class GenericListView(LoginRequiredMixin, ListView):
    template_name = "erp/generic_list.html"
    paginate_by = 50
    title = ""
    create_url = ""
    columns = []
    actions = []
    edit_url_name = ""
    detail_url_name = ""
    delete_url_name = ""
    delete_confirm_message = ""
    search_fields = []

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get("q", "").strip()
        if query and self.search_fields:
            filters = Q()
            for field in self.search_fields:
                filters |= Q(**{f"{field}__icontains": query})
            queryset = queryset.filter(filters)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = self.title
        context["create_url"] = self.create_url
        context["columns"] = self.columns
        context["actions"] = self.actions
        context["edit_url_name"] = self.edit_url_name
        context["detail_url_name"] = self.detail_url_name
        context["delete_url_name"] = self.delete_url_name
        context["delete_confirm_message"] = self.delete_confirm_message
        context["search_query"] = self.request.GET.get("q", "")
        context["has_search"] = bool(self.search_fields)
        return context


class GenericCreateView(LoginRequiredMixin, CreateView):
    template_name = "erp/generic_form.html"
    success_url = reverse_lazy("dashboard")
    title = ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = self.title
        return context


class GenericUpdateView(LoginRequiredMixin, UpdateView):
    template_name = "erp/generic_form.html"
    success_url = reverse_lazy("dashboard")
    title = ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = self.title
        return context


class SupplierListView(GenericListView):
    model = Supplier
    title = "Master Supplier"
    create_url = "erp:supplier_create"
    edit_url_name = "erp:supplier_update"
    columns = [("Nama", "name"), ("Telepon", "phone"), ("Alamat", "address")]
    search_fields = ["name", "phone", "address"]


class SupplierCreateView(GenericCreateView):
    model = Supplier
    fields = ["name", "phone", "address"]
    title = "Tambah Supplier"
    success_url = reverse_lazy("erp:supplier_list")


class SupplierUpdateView(GenericUpdateView):
    model = Supplier
    fields = ["name", "phone", "address"]
    title = "Edit Supplier"
    success_url = reverse_lazy("erp:supplier_list")


class WarehouseListView(GenericListView):
    model = Warehouse
    title = "Master Gudang"
    create_url = "erp:warehouse_create"
    edit_url_name = "erp:warehouse_update"
    columns = [("Nama", "name"), ("Tipe", "type")]
    search_fields = ["name", "type"]


class WarehouseCreateView(GenericCreateView):
    model = Warehouse
    fields = ["name", "type"]
    title = "Tambah Gudang"
    success_url = reverse_lazy("erp:warehouse_list")


class WarehouseUpdateView(GenericUpdateView):
    model = Warehouse
    fields = ["name", "type"]
    title = "Edit Gudang"
    success_url = reverse_lazy("erp:warehouse_list")


class FabricSeriesListView(GenericListView):
    model = FabricSeries
    title = "Master Seri Kain"
    create_url = "erp:fabric_series_create"
    edit_url_name = "erp:fabric_series_update"
    detail_url_name = "erp:fabric_series_colors"
    delete_url_name = "erp:fabric_series_delete"
    columns = [("Kode", "code"), ("Motif", "motif"), ("Supplier", "supplier")]
    search_fields = ["code", "motif", "supplier__name"]


class FabricSeriesCreateView(GenericCreateView):
    model = FabricSeries
    fields = ["code", "motif", "supplier", "notes"]
    title = "Tambah Seri Kain"

    def form_valid(self, form):
        series = form.save()
        messages.success(self.request, "Seri kain disimpan. Silakan tambah warna default.")
        return redirect("erp:fabric_series_colors", pk=series.id)


class FabricSeriesUpdateView(GenericUpdateView):
    model = FabricSeries
    fields = ["code", "motif", "supplier", "notes"]
    title = "Edit Seri Kain"
    success_url = reverse_lazy("erp:fabric_series_list")


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def fabric_series_colors(request, pk):
    series = get_object_or_404(FabricSeries, pk=pk)
    colors = FabricSeriesColor.objects.filter(series=series).order_by("name")
    if request.method == "POST":
        form = FabricSeriesColorForm(request.POST)
        if form.is_valid():
            color = form.save(commit=False)
            color.series = series
            try:
                color.save()
                messages.success(request, "Warna default ditambahkan.")
            except IntegrityError:
                messages.error(request, "Warna sudah ada di seri ini.")
            return redirect("erp:fabric_series_colors", pk=series.id)
    else:
        form = FabricSeriesColorForm()
    return render(
        request,
        "erp/fabric_series_colors.html",
        {"series": series, "colors": colors, "form": form},
    )


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def fabric_series_delete(request, pk):
    series = get_object_or_404(FabricSeries, pk=pk)
    if FabricReceipt.objects.filter(series=series).exists():
        messages.warning(request, "Seri tidak bisa dihapus karena sudah ada penerimaan.")
        return redirect("erp:fabric_series_list")
    if request.method == "POST":
        series.delete()
        messages.success(request, "Seri kain dihapus.")
    return redirect("erp:fabric_series_list")


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def fabric_series_color_edit(request, series_pk, color_pk):
    series = get_object_or_404(FabricSeries, pk=series_pk)
    color = get_object_or_404(FabricSeriesColor, pk=color_pk, series=series)
    if request.method == "POST":
        form = FabricSeriesColorForm(request.POST, instance=color)
        if form.is_valid():
            form.save()
            messages.success(request, "Warna default diperbarui.")
            return redirect("erp:fabric_series_colors", pk=series.id)
    else:
        form = FabricSeriesColorForm(instance=color)
    return render(
        request,
        "erp/generic_form.html",
        {"form": form, "title": f"Edit Warna Seri {series.code}"},
    )


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def fabric_series_color_delete(request, series_pk, color_pk):
    series = get_object_or_404(FabricSeries, pk=series_pk)
    color = get_object_or_404(FabricSeriesColor, pk=color_pk, series=series)
    if request.method == "POST":
        color.delete()
        messages.success(request, "Warna default dihapus.")
    return redirect("erp:fabric_series_colors", pk=series.id)


class FabricReceiptListView(GenericListView):
    model = FabricReceipt
    title = "Penerimaan Kain"
    create_url = "erp:fabric_receipt_create"
    detail_url_name = "erp:fabric_receipt_detail"
    edit_url_name = "erp:fabric_receipt_edit"
    delete_url_name = "erp:fabric_receipt_delete"
    delete_confirm_message = "Yakin hapus penerimaan kain ini?"
    columns = [
        ("Tanggal", "receipt_date"),
        ("Seri", "series"),
        ("Supplier", "supplier"),
        ("Gudang", "warehouse"),
        ("Harga/M", "price_per_meter"),
    ]
    search_fields = ["series__code", "supplier__name", "warehouse__name"]


def _next_bundle_code(series: FabricSeries) -> str:
    prefix = f"{series.code}-"
    max_counter = 0
    for code in FabricBundle.objects.filter(receipt__series=series, code__startswith=prefix).values_list(
        "code", flat=True
    ):
        suffix = code.replace(prefix, "")
        if suffix.isdigit():
            max_counter = max(max_counter, int(suffix))
    counter = max_counter + 1
    candidate = f"{prefix}{counter:05d}"
    while FabricBundle.objects.filter(receipt__series=series, code=candidate).exists():
        counter += 1
        candidate = f"{prefix}{counter:05d}"
    return candidate


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def fabric_receipt_create(request):
    if request.method == "POST":
        form = FabricReceiptForm(request.POST)
        if form.is_valid():
            receipt = form.save(commit=False)
            if receipt.supplier is None and receipt.series and receipt.series.supplier:
                receipt.supplier = receipt.series.supplier
            receipt.save()
            messages.success(request, "Penerimaan kain disimpan.")
            return redirect("erp:fabric_receipt_detail", pk=receipt.id)
    else:
        form = FabricReceiptForm()
    return render(request, "erp/generic_form.html", {"form": form, "title": "Penerimaan Kain"})


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def fabric_receipt_edit(request, pk):
    receipt = get_object_or_404(FabricReceipt, pk=pk)
    if request.method == "POST":
        form = FabricReceiptForm(request.POST, instance=receipt)
        if form.is_valid():
            updated = form.save(commit=False)
            if updated.supplier is None and updated.series and updated.series.supplier:
                updated.supplier = updated.series.supplier
            updated.save()
            messages.success(request, "Penerimaan kain diperbarui.")
            return redirect("erp:fabric_receipt_detail", pk=receipt.id)
    else:
        form = FabricReceiptForm(instance=receipt)
    return render(request, "erp/generic_form.html", {"form": form, "title": "Edit Penerimaan Kain"})


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def fabric_receipt_delete(request, pk):
    receipt = get_object_or_404(FabricReceipt, pk=pk)
    if FabricBundle.objects.filter(receipt=receipt).exists():
        messages.warning(request, "Penerimaan tidak bisa dihapus karena sudah ada bundling.")
        return redirect("erp:fabric_receipt_detail", pk=receipt.id)
    if request.method == "POST":
        receipt.delete()
        messages.success(request, "Penerimaan kain dihapus.")
    return redirect("erp:fabric_receipt_list")


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def fabric_receipt_detail(request, pk):
    receipt = get_object_or_404(FabricReceipt, pk=pk)
    bundles = FabricBundle.objects.filter(receipt=receipt).prefetch_related("items")
    default_colors = list(receipt.series.colors.values_list("name", flat=True))
    if request.method == "POST":
        form = FabricBundleReceiveForm(request.POST, colors=default_colors)
        if form.is_valid():
            if receipt.warehouse is None:
                messages.error(request, "Gudang penerimaan belum ditentukan.")
                return redirect("erp:fabric_receipt_detail", pk=receipt.id)
            if not form.color_fields:
                messages.error(request, "Tambahkan warna default dulu.")
                return redirect("erp:fabric_receipt_detail", pk=receipt.id)
            try:
                with transaction.atomic():
                    bundle_code = _next_bundle_code(receipt.series)
                    bundle = FabricBundle.objects.create(receipt=receipt, code=bundle_code)
                    for color_field, length_field in form.color_fields:
                        color = form.cleaned_data[color_field].strip()
                        length = form.cleaned_data[length_field]
                        if length <= 0:
                            raise ValueError("Panjang kain harus lebih dari 0.")
                        item = FabricItem.objects.create(
                            bundle=bundle,
                            color=color,
                            length_initial_m=length,
                            length_remaining_m=length,
                            status=FabricStatus.UTUH,
                            warehouse=receipt.warehouse,
                            purchase_price_per_meter=receipt.price_per_meter,
                        )
                        create_ledger_entry(
                            warehouse=receipt.warehouse,
                            item_type="FABRIC",
                            item_id=item.id,
                            qty_in=Decimal(length),
                            ref_type="RECEIPT",
                            ref_id=receipt.id,
                        )
            except IntegrityError:
                messages.error(request, "Kode bundling sudah dipakai.")
                return redirect("erp:fabric_receipt_detail", pk=receipt.id)
            except ValueError as exc:
                messages.error(request, str(exc))
                return redirect("erp:fabric_receipt_detail", pk=receipt.id)
            messages.success(request, "Bundling berhasil ditambahkan.")
            return redirect("erp:fabric_receipt_detail", pk=receipt.id)
    else:
        form = FabricBundleReceiveForm(colors=default_colors)
    return render(
        request,
        "erp/fabric_receipt_detail.html",
        {"receipt": receipt, "bundles": bundles, "form": form, "default_colors": default_colors},
    )


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def fabric_bundle_delete(request, receipt_pk, bundle_pk):
    receipt = get_object_or_404(FabricReceipt, pk=receipt_pk)
    bundle = get_object_or_404(FabricBundle, pk=bundle_pk, receipt=receipt)
    items = list(bundle.items.all())
    if any(item.length_remaining_m != item.length_initial_m for item in items):
        messages.warning(request, "Bundling tidak bisa dihapus karena sudah ada pemakaian.")
        return redirect("erp:fabric_receipt_detail", pk=receipt.id)
    item_ids = [item.id for item in items]
    if CuttingBatchFabric.objects.filter(fabric_item_id__in=item_ids).exists():
        messages.warning(request, "Bundling tidak bisa dihapus karena sudah dipakai cutting.")
        return redirect("erp:fabric_receipt_detail", pk=receipt.id)
    if WarehouseStockLedger.objects.filter(item_id__in=item_ids).exclude(ref_type="RECEIPT").exists():
        messages.warning(request, "Bundling tidak bisa dihapus karena sudah ada transaksi lain.")
        return redirect("erp:fabric_receipt_detail", pk=receipt.id)
    if request.method == "POST":
        with transaction.atomic():
            for item in items:
                if item.length_remaining_m > 0:
                    create_ledger_entry(
                        warehouse=item.warehouse,
                        item_type="FABRIC",
                        item_id=item.id,
                        qty_out=Decimal(item.length_remaining_m),
                        ref_type="BUNDLE_DELETE",
                        ref_id=bundle.id,
                    )
                item.delete()
            bundle.delete()
        messages.success(request, "Bundling dihapus.")
    return redirect("erp:fabric_receipt_detail", pk=receipt.id)


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def fabric_item_qty_edit(request, receipt_pk, item_pk):
    receipt = get_object_or_404(FabricReceipt, pk=receipt_pk)
    item = get_object_or_404(FabricItem, pk=item_pk, bundle__receipt=receipt)
    used = Decimal(item.length_initial_m) - Decimal(item.length_remaining_m)
    if request.method == "POST":
        form = FabricItemQtyForm(request.POST, item=item)
        if form.is_valid():
            new_length = Decimal(form.cleaned_data["length_initial_m"])
            new_remaining = new_length - used
            delta = new_remaining - Decimal(item.length_remaining_m)
            item.length_initial_m = new_length
            item.length_remaining_m = new_remaining
            if item.length_remaining_m <= 0:
                item.status = FabricStatus.HABIS
            elif item.length_remaining_m < item.length_initial_m:
                item.status = FabricStatus.PARSIAL
            else:
                item.status = FabricStatus.UTUH
            item.save(update_fields=["length_initial_m", "length_remaining_m", "status", "updated_at"])
            if delta != 0:
                create_ledger_entry(
                    warehouse=item.warehouse,
                    item_type="FABRIC",
                    item_id=item.id,
                    qty_in=Decimal(delta) if delta > 0 else Decimal("0"),
                    qty_out=Decimal(-delta) if delta < 0 else Decimal("0"),
                    ref_type="ADJUST",
                    ref_id=item.id,
                )
            messages.success(request, "Qty item bundling diperbarui.")
            return redirect("erp:fabric_receipt_detail", pk=receipt.id)
    else:
        form = FabricItemQtyForm(
            initial={"length_initial_m": item.length_initial_m},
            item=item,
        )
    return render(
        request,
        "erp/generic_form.html",
        {"form": form, "title": "Edit Qty Item Bundling"},
    )


class FabricItemListView(GenericListView):
    model = FabricItem
    title = "Kain Item"
    create_url = ""
    edit_url_name = "erp:fabric_item_update"
    columns = [
        ("ID", "id"),
        ("Seri", "series_code"),
        ("Bundling", "bundle_code"),
        ("Warna", "color"),
        ("Awal (m)", "length_initial_m"),
        ("Sisa (m)", "length_remaining_m"),
        ("Status", "status"),
        ("Gudang", "warehouse"),
    ]
    search_fields = ["bundle__receipt__series__code", "color", "status", "warehouse__name", "bundle__code"]


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def fabric_item_create(request):
    if request.method == "POST":
        form = FabricItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            if not item.length_remaining_m:
                item.length_remaining_m = item.length_initial_m
            item.save()
            create_ledger_entry(
                warehouse=item.warehouse,
                item_type="FABRIC",
                item_id=item.id,
                qty_in=Decimal(item.length_initial_m),
                ref_type="FABRIC_IN",
                ref_id=item.id,
            )
            messages.success(request, "Kain berhasil ditambahkan.")
            return redirect("erp:fabric_item_list")
    else:
        form = FabricItemForm()
    return render(request, "erp/generic_form.html", {"form": form, "title": "Tambah Kain Item"})


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def fabric_item_update(request, pk):
    item = get_object_or_404(FabricItem, pk=pk)
    if request.method == "POST":
        form = FabricItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, "Kain berhasil diperbarui.")
            return redirect("erp:fabric_item_list")
    else:
        form = FabricItemForm(instance=item)
    return render(request, "erp/generic_form.html", {"form": form, "title": "Edit Kain Item"})


def _build_series_code_map(exclude_id=None) -> dict[str, str]:
    data: dict[str, str] = {}
    for series in ProductSeries.objects.all():
        prefix = f"{series.code}-"
        qs = Product.objects.filter(series=series, code__startswith=prefix)
        if exclude_id:
            qs = qs.exclude(id=exclude_id)
        max_counter = 0
        for code in qs.values_list("code", flat=True):
            suffix = code.replace(prefix, "", 1)
            if suffix.isdigit():
                max_counter = max(max_counter, int(suffix))
        data[str(series.id)] = f"{prefix}{max_counter + 1:02d}"
    return data


def _build_series_meta_map() -> dict[str, dict[str, str]]:
    return {
        str(series.id): {"name": series.name, "size": series.size or ""}
        for series in ProductSeries.objects.all()
    }


def _build_bundle_code_map(exclude_id=None) -> dict[str, str]:
    data: dict[str, str] = {}
    for series in ProductSeries.objects.all():
        prefix = f"BND-{series.code}-"
        qs = BundleProduct.objects.filter(series=series, code__startswith=prefix)
        if exclude_id:
            qs = qs.exclude(id=exclude_id)
        max_counter = 0
        for code in qs.values_list("code", flat=True):
            suffix = code.replace(prefix, "", 1)
            if suffix.isdigit():
                max_counter = max(max_counter, int(suffix))
        data[str(series.id)] = f"{prefix}{max_counter + 1:02d}"
    return data


class ProductListView(GenericListView):
    model = Product
    title = "Produk Manufaktur"
    create_url = "erp:product_create"
    edit_url_name = "erp:product_update"
    detail_url_name = "erp:product_detail"
    delete_url_name = "erp:product_delete"
    columns = [
        ("Seri", "series"),
        ("Warna", "color"),
        ("Kode", "code"),
        ("Nama", "name"),
        ("Harga Jual", "selling_price"),
    ]
    search_fields = ["code", "name", "color", "series__code", "series__name"]


class ProductCreateView(GenericCreateView):
    model = Product
    form_class = ProductManufakturForm
    template_name = "erp/product_form.html"
    title = "Tambah Produk Manufaktur"
    success_url = reverse_lazy("erp:product_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["series_code_map"] = _build_series_code_map()
        context["series_meta_map"] = _build_series_meta_map()
        return context


class ProductUpdateView(GenericUpdateView):
    model = Product
    form_class = ProductManufakturForm
    template_name = "erp/product_form.html"
    title = "Edit Produk Manufaktur"
    success_url = reverse_lazy("erp:product_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["series_code_map"] = _build_series_code_map(exclude_id=self.object.id)
        context["series_meta_map"] = _build_series_meta_map()
        return context


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(
        request,
        "erp/product_detail.html",
        {
            "product": product,
            "title": "Detail Produk Manufaktur",
        },
    )


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    in_cutting = CuttingBatch.objects.filter(product=product).exists()
    in_units = CuttingUnit.objects.filter(product=product).exists()
    in_fg = FinishedGood.objects.filter(product=product).exists()
    in_bundle = BundleComponent.objects.filter(product=product).exists()
    if in_cutting or in_units or in_fg or in_bundle:
        messages.warning(request, "Produk tidak bisa dihapus karena sudah dipakai transaksi.")
        return redirect("erp:product_list")
    if request.method == "POST":
        product.delete()
        messages.success(request, "Produk berhasil dihapus.")
    return redirect("erp:product_list")


class ProductSeriesListView(GenericListView):
    model = ProductSeries
    title = "Master Seri Produk"
    create_url = "erp:product_series_create"
    edit_url_name = "erp:product_series_update"
    columns = [("Kode", "code"), ("Nama", "name"), ("Size", "size"), ("Motif", "motif")]
    search_fields = ["code", "name", "size", "motif"]


class ProductSeriesCreateView(GenericCreateView):
    model = ProductSeries
    fields = ["code", "name", "size", "motif", "notes"]
    title = "Tambah Seri Produk"
    success_url = reverse_lazy("erp:product_series_list")


class ProductSeriesUpdateView(GenericUpdateView):
    model = ProductSeries
    fields = ["code", "name", "size", "motif", "notes"]
    title = "Edit Seri Produk"
    success_url = reverse_lazy("erp:product_series_list")


class BundleProductListView(GenericListView):
    model = BundleProduct
    title = "Produk Jual (Bundling)"
    create_url = "erp:bundle_product_wizard"
    detail_url_name = "erp:bundle_product_components"
    edit_url_name = "erp:bundle_product_edit"
    delete_url_name = "erp:bundle_product_delete"
    delete_confirm_message = "Yakin hapus produk bundling ini?"
    columns = [
        ("Kode", "code"),
        ("Nama", "name"),
        ("Seri", "series"),
        ("Isi", "bundle_size"),
        ("Harga Jual", "selling_price"),
    ]
    search_fields = ["code", "name", "series__code", "series__name"]


class BundleProductCreateView(GenericCreateView):
    model = BundleProduct
    form_class = BundleProductForm
    title = "Tambah Produk Bundling"
    success_url = reverse_lazy("erp:bundle_product_list")


class BundleProductUpdateView(GenericUpdateView):
    model = BundleProduct
    form_class = BundleProductForm
    title = "Edit Produk Bundling"
    success_url = reverse_lazy("erp:bundle_product_list")


def _bundle_product_in_use(bundle: BundleProduct) -> bool:
    if BundleStock.objects.filter(bundle_product=bundle).exists():
        return True
    if BundlingTransaction.objects.filter(bundle_product=bundle).exists():
        return True
    if UnbundlingTransaction.objects.filter(bundle_stock__bundle_product=bundle).exists():
        return True
    if SaleItem.objects.filter(item_type=SaleItemType.BUNDLE, item_id=bundle.id).exists():
        return True
    return False


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def bundle_product_edit(request, pk):
    bundle = get_object_or_404(BundleProduct, pk=pk)
    if request.method == "POST":
        form = BundleProductForm(request.POST, instance=bundle)
        if form.is_valid():
            form.save()
            messages.success(request, "Header produk bundling diperbarui.")
            return redirect("erp:bundle_product_edit_detail", pk=bundle.id)
    else:
        form = BundleProductForm(instance=bundle)
    return render(
        request,
        "erp/bundle_product_wizard_header.html",
        {
            "form": form,
            "title": "Edit Produk Jual (Bundling) - Header",
            "next_label": "Simpan & Lanjut",
            "bundle_code_map": _build_bundle_code_map(exclude_id=bundle.id),
            "series_meta_map": _build_series_meta_map(),
        },
    )


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def bundle_product_edit_detail(request, pk):
    bundle = get_object_or_404(BundleProduct, pk=pk)
    if _bundle_product_in_use(bundle):
        messages.warning(request, "Produk bundling tidak bisa diubah karena sudah dipakai transaksi.")
        return redirect("erp:bundle_product_list")
    series = bundle.series
    products = (
        Product.objects.filter(series=series) if series else Product.objects.all()
    ).select_related("series")
    product_options = [
        {
            "id": str(product.id),
            "label": f"{product.code} - {product.name} ({product.color})",
        }
        for product in products
    ]
    components = BundleComponent.objects.filter(bundle_product=bundle).select_related("product")
    initial_rows = [
        {
            "id": str(comp.product_id),
            "label": f"{comp.product.code} - {comp.product.name} ({comp.product.color})",
            "qty": comp.qty,
        }
        for comp in components
    ]
    if request.method == "POST":
        form = BundleProductDetailForm(request.POST)
        if form.is_valid():
            rows = form.cleaned_data["rows"]
            try:
                with transaction.atomic():
                    BundleComponent.objects.filter(bundle_product=bundle).delete()
                    product_map = {str(p.id): p for p in products}
                    missing = [pid for pid, _ in rows if pid not in product_map]
                    if missing:
                        raise ValueError("Ada produk manufaktur tidak valid.")
                    for product_id, qty in rows:
                        BundleComponent.objects.create(
                            bundle_product=bundle,
                            product=product_map[product_id],
                            qty=qty,
                        )
                messages.success(request, "Detail produk bundling diperbarui.")
                return redirect("erp:bundle_product_list")
            except ValueError as exc:
                messages.error(request, str(exc))
                return redirect("erp:bundle_product_edit_detail", pk=bundle.id)
    else:
        form = BundleProductDetailForm()
    return render(
        request,
        "erp/bundle_product_wizard_detail.html",
        {
            "form": form,
            "title": "Edit Produk Jual (Bundling) - Detail",
            "header": bundle,
            "series": series,
            "product_options": product_options,
            "initial_rows": initial_rows,
        },
    )


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def bundle_product_delete(request, pk):
    bundle = get_object_or_404(BundleProduct, pk=pk)
    if _bundle_product_in_use(bundle):
        messages.warning(request, "Produk bundling tidak bisa dihapus karena sudah dipakai transaksi.")
        return redirect("erp:bundle_product_list")
    if request.method == "POST":
        bundle.delete()
        messages.success(request, "Produk bundling berhasil dihapus.")
    return redirect("erp:bundle_product_list")


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def bundle_product_wizard(request):
    if request.method == "POST":
        form = BundleProductForm(request.POST)
        if form.is_valid():
            request.session["bundle_wizard_header"] = {
                "series_id": str(form.cleaned_data["series"].id) if form.cleaned_data["series"] else "",
                "code": form.cleaned_data["code"],
                "name": form.cleaned_data["name"],
                "selling_price": str(form.cleaned_data["selling_price"]),
                "notes": form.cleaned_data["notes"],
            }
            return redirect("erp:bundle_product_wizard_detail")
    else:
        form = BundleProductForm()
    return render(
        request,
        "erp/bundle_product_wizard_header.html",
        {
            "form": form,
            "title": "Produk Jual (Bundling) - Header",
            "bundle_code_map": _build_bundle_code_map(),
            "series_meta_map": _build_series_meta_map(),
        },
    )


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def bundle_product_wizard_detail(request):
    header = request.session.get("bundle_wizard_header")
    if not header:
        messages.warning(request, "Silakan isi header produk bundling terlebih dahulu.")
        return redirect("erp:bundle_product_wizard")
    series = ProductSeries.objects.filter(id=header.get("series_id") or None).first()
    products = (
        Product.objects.filter(series=series) if series else Product.objects.all()
    ).select_related("series")
    product_options = [
        {
            "id": str(product.id),
            "label": f"{product.code} - {product.name} ({product.color})",
        }
        for product in products
    ]
    if request.method == "POST":
        form = BundleProductDetailForm(request.POST)
        if form.is_valid():
            rows = form.cleaned_data["rows"]
            try:
                with transaction.atomic():
                    bundle = BundleProduct.objects.create(
                        series=series,
                        code=header.get("code", ""),
                        name=header.get("name", ""),
                        selling_price=Decimal(header.get("selling_price") or 0),
                        notes=header.get("notes", ""),
                    )
                    product_map = {
                        str(p.id): p for p in products
                    }
                    missing = [pid for pid, _ in rows if pid not in product_map]
                    if missing:
                        raise ValueError("Ada produk manufaktur tidak valid.")
                    for product_id, qty in rows:
                        BundleComponent.objects.create(
                            bundle_product=bundle,
                            product=product_map[product_id],
                            qty=qty,
                        )
                request.session.pop("bundle_wizard_header", None)
                messages.success(request, "Produk bundling berhasil disimpan.")
                return redirect("erp:bundle_product_list")
            except ValueError as exc:
                messages.error(request, str(exc))
                return redirect("erp:bundle_product_wizard_detail")
    else:
        form = BundleProductDetailForm()
    return render(
        request,
        "erp/bundle_product_wizard_detail.html",
        {
            "form": form,
            "title": "Produk Jual (Bundling) - Detail",
            "header": header,
            "series": series,
            "product_options": product_options,
        },
    )


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def bundle_product_components(request, pk):
    bundle = get_object_or_404(BundleProduct, pk=pk)
    components = BundleComponent.objects.filter(bundle_product=bundle).select_related("product")
    if request.method == "POST":
        form = BundleComponentForm(request.POST)
        if form.is_valid():
            component = form.save(commit=False)
            component.bundle_product = bundle
            try:
                component.save()
                messages.success(request, "Komponen bundling ditambahkan.")
            except IntegrityError:
                messages.error(request, "Produk sudah ada di komposisi ini.")
            return redirect("erp:bundle_product_components", pk=bundle.id)
    else:
        form = BundleComponentForm()
    return render(
        request,
        "erp/bundle_product_components.html",
        {"bundle": bundle, "components": components, "form": form},
    )


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def bundle_component_edit(request, bundle_pk, component_pk):
    bundle = get_object_or_404(BundleProduct, pk=bundle_pk)
    component = get_object_or_404(BundleComponent, pk=component_pk, bundle_product=bundle)
    if request.method == "POST":
        form = BundleComponentForm(request.POST, instance=component)
        if form.is_valid():
            form.save()
            messages.success(request, "Komponen bundling diperbarui.")
            return redirect("erp:bundle_product_components", pk=bundle.id)
    else:
        form = BundleComponentForm(instance=component)
    return render(
        request,
        "erp/generic_form.html",
        {"form": form, "title": "Edit Komponen Bundling"},
    )


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def bundle_component_delete(request, bundle_pk, component_pk):
    bundle = get_object_or_404(BundleProduct, pk=bundle_pk)
    component = get_object_or_404(BundleComponent, pk=component_pk, bundle_product=bundle)
    if request.method == "POST":
        component.delete()
        messages.success(request, "Komponen bundling dihapus.")
    return redirect("erp:bundle_product_components", pk=bundle.id)


class BundleStockListView(GenericListView):
    model = BundleStock
    title = "Stok Bundling"
    columns = [
        ("Produk", "bundle_product"),
        ("Qty", "qty_remaining"),
        ("Gudang", "warehouse"),
        ("Status", "status"),
        ("Total Cost", "total_cost"),
    ]
    search_fields = ["bundle_product__name", "bundle_product__code", "warehouse__name"]


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def bundling_create(request):
    if request.method == "POST":
        form = BundlingTransactionForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    bundling = form.save()
                    process_bundling(bundling)
                messages.success(request, "Bundling berhasil diproses.")
                return redirect("erp:bundle_stock_list")
            except ValueError as exc:
                messages.error(request, str(exc))
                return redirect("erp:bundling_create")
    else:
        form = BundlingTransactionForm()
    return render(request, "erp/generic_form.html", {"form": form, "title": "Proses Bundling"})


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def unbundling_create(request):
    if request.method == "POST":
        form = UnbundlingTransactionForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    unbundling = form.save()
                    process_unbundling(unbundling)
                messages.success(request, "Unbundling berhasil diproses.")
                return redirect("erp:bundle_stock_list")
            except ValueError as exc:
                messages.error(request, str(exc))
                return redirect("erp:unbundling_create")
    else:
        form = UnbundlingTransactionForm()
    return render(request, "erp/generic_form.html", {"form": form, "title": "Proses Unbundling"})

class MaterialListView(GenericListView):
    model = Material
    title = "Master Material"
    create_url = "erp:material_create"
    edit_url_name = "erp:material_update"
    columns = [("Nama", "name"), ("Unit", "unit"), ("Harga", "price")]
    search_fields = ["name", "unit"]


class MaterialCreateView(GenericCreateView):
    model = Material
    fields = ["name", "unit", "price"]
    title = "Tambah Material"
    success_url = reverse_lazy("erp:material_list")


class MaterialUpdateView(GenericUpdateView):
    model = Material
    fields = ["name", "unit", "price"]
    title = "Edit Material"
    success_url = reverse_lazy("erp:material_list")


class SubcontractorListView(GenericListView):
    model = Subcontractor
    title = "Master Subkon"
    create_url = "erp:subcontractor_create"
    edit_url_name = "erp:subcontractor_update"
    columns = [("Nama", "name"), ("Gudang", "warehouse")]
    search_fields = ["name", "warehouse__name"]


class SubcontractorCreateView(GenericCreateView):
    model = Subcontractor
    fields = ["name", "warehouse"]
    title = "Tambah Subkon"
    success_url = reverse_lazy("erp:subcontractor_list")


class SubcontractorUpdateView(GenericUpdateView):
    model = Subcontractor
    fields = ["name", "warehouse"]
    title = "Edit Subkon"
    success_url = reverse_lazy("erp:subcontractor_list")


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def subcon_dispatch(request):
    cutting_qs = CuttingUnit.objects.filter(
        status=CuttingUnitStatus.READY, warehouse__type="WIP", qty_remaining__gt=0
    ).select_related("warehouse", "product")
    subcon_qs = Subcontractor.objects.all()
    wip_qs = Warehouse.objects.filter(type="WIP")
    if request.method == "POST":
        form = SubconDispatchMultiForm(request.POST, subcon_qs=subcon_qs, warehouse_qs=wip_qs)
        if form.is_valid():
            rows = form.cleaned_data["rows"]
            subcon = form.cleaned_data["subcontractor"]
            from_wh = form.cleaned_data["from_warehouse"]
            note = form.cleaned_data.get("note", "")
            units = {
                str(u.id): u
                for u in cutting_qs
            }
            missing = [uid for uid, _ in rows if uid not in units]
            if missing:
                messages.error(request, "Ada item WIP yang tidak valid.")
                return redirect("erp:subcon_dispatch")
            if any(units[uid].warehouse_id != from_wh.id for uid, _ in rows):
                messages.error(request, "Semua item harus dari gudang asal yang sama.")
                return redirect("erp:subcon_dispatch")
            try:
                with transaction.atomic():
                    transfer = WarehouseTransfer.objects.create(
                        from_warehouse=from_wh,
                        to_warehouse=subcon.warehouse,
                        note=note,
                    )
                    for uid, qty_send in rows:
                        unit = units[uid]
                        if qty_send > unit.qty_remaining:
                            raise ValueError("Qty melebihi sisa WIP.")
                        if qty_send < unit.qty_remaining:
                            remaining = unit.qty_remaining - qty_send
                            unit.qty = remaining
                            unit.qty_remaining = remaining
                            unit.save(update_fields=["qty", "qty_remaining", "updated_at"])

                            split_unit = CuttingUnit.objects.create(
                                batch=unit.batch,
                                product=unit.product,
                                cost_initial=unit.cost_initial,
                                qty=qty_send,
                                qty_remaining=qty_send,
                                status=CuttingUnitStatus.READY,
                                warehouse=unit.warehouse,
                            )
                            create_ledger_entry(
                                warehouse=unit.warehouse,
                                item_type="CUTTING",
                                item_id=unit.id,
                                qty_out=Decimal(qty_send),
                                ref_type="SPLIT",
                                ref_id=split_unit.id,
                            )
                            create_ledger_entry(
                                warehouse=unit.warehouse,
                                item_type="CUTTING",
                                item_id=split_unit.id,
                                qty_in=Decimal(qty_send),
                                ref_type="SPLIT",
                                ref_id=unit.id,
                            )
                            unit_to_send = split_unit
                        else:
                            unit_to_send = unit
                        WarehouseTransferItem.objects.create(
                            transfer=transfer,
                            item_type="CUTTING",
                            item_id=unit_to_send.id,
                            qty=Decimal(unit_to_send.qty_remaining),
                        )
                    process_transfer_send(transfer)
            except ValueError as exc:
                messages.error(request, str(exc))
                return redirect("erp:subcon_dispatch")
            messages.success(request, "Barang dikirim ke subkon.")
            return redirect("erp:transfer_detail", pk=transfer.id)
    else:
        form = SubconDispatchMultiForm(subcon_qs=subcon_qs, warehouse_qs=wip_qs)
    cutting_units_data = [
        {
            "id": str(unit.id),
            "product": unit.product.name,
            "qty_remaining": unit.qty_remaining,
            "warehouse_id": str(unit.warehouse_id),
            "warehouse": unit.warehouse.name,
        }
        for unit in cutting_qs
    ]
    return render(
        request,
        "erp/subcon_dispatch.html",
        {
            "form": form,
            "title": "Kirim ke Subkon",
            "cutting_units_data": cutting_units_data,
        },
    )


class CuttingBatchListView(GenericListView):
    model = CuttingBatch
    title = "Cutting Batch"
    create_url = "erp:cutting_batch_create"
    detail_url_name = "erp:cutting_batch_detail"
    columns = [
        ("Tanggal", "cut_date"),
        ("Produk", "product"),
        ("Jumlah Kain", "fabric_count"),
        ("Total Pakai (m)", "total_used_length"),
        ("Qty", "result_qty"),
        ("Gudang WIP", "wip_warehouse"),
    ]
    search_fields = ["fabrics__fabric_item__bundle__receipt__series__code", "product__name"]


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE, ROLE_CUTTING)
def cutting_batch_create(request):
    if request.method == "POST":
        form = CuttingBatchForm(request.POST)
        if form.is_valid():
            batch = form.save()
            messages.success(request, "Cutting batch dibuat. Tambahkan item kain.")
            return redirect("erp:cutting_batch_detail", pk=batch.id)
    else:
        form = CuttingBatchForm()
    return render(request, "erp/generic_form.html", {"form": form, "title": "Tambah Cutting Batch"})


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE, ROLE_CUTTING)
def cutting_batch_detail(request, pk):
    batch = get_object_or_404(CuttingBatch, pk=pk)
    items = CuttingBatchFabric.objects.filter(batch=batch).select_related("fabric_item")
    has_units = CuttingUnit.objects.filter(batch=batch).exists()
    if request.method == "POST":
        if has_units:
            messages.error(request, "Batch sudah diproses, tidak bisa tambah kain.")
            return redirect("erp:cutting_batch_detail", pk=pk)
        form = CuttingBatchFabricForm(request.POST)
        if form.is_valid():
            line = form.save(commit=False)
            line.batch = batch
            if CuttingBatchFabric.objects.filter(batch=batch, fabric_item=line.fabric_item).exists():
                messages.error(request, "Kain ini sudah ditambahkan.")
                return redirect("erp:cutting_batch_detail", pk=pk)
            if line.used_length_m <= 0:
                messages.error(request, "Panjang kain harus lebih dari 0.")
                return redirect("erp:cutting_batch_detail", pk=pk)
            if line.used_length_m > line.fabric_item.length_remaining_m:
                messages.error(request, "Panjang kain tidak mencukupi.")
                return redirect("erp:cutting_batch_detail", pk=pk)
            line.save()
            messages.success(request, "Item kain ditambahkan.")
            return redirect("erp:cutting_batch_detail", pk=pk)
    else:
        form = CuttingBatchFabricForm()
    return render(
        request,
        "erp/cutting_batch_detail.html",
        {"batch": batch, "items": items, "form": form, "has_units": has_units},
    )


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE, ROLE_CUTTING)
def cutting_batch_process(request, pk):
    batch = get_object_or_404(CuttingBatch, pk=pk)
    if CuttingUnit.objects.filter(batch=batch).exists():
        messages.info(request, "Batch sudah diproses.")
        return redirect("erp:cutting_batch_detail", pk=pk)
    try:
        process_cutting_batch(batch)
    except ValueError as exc:
        messages.error(request, str(exc))
        return redirect("erp:cutting_batch_detail", pk=pk)
    messages.success(request, "Cutting batch diproses.")
    return redirect("erp:cutting_batch_detail", pk=pk)


class CuttingUnitListView(GenericListView):
    model = CuttingUnit
    title = "Cutting Unit"
    create_url = ""
    columns = [
        ("ID", "id"),
        ("Batch", "batch"),
        ("Produk", "product"),
        ("Qty", "qty_remaining"),
        ("Status", "status"),
        ("Gudang", "warehouse"),
        ("Biaya Awal", "cost_initial"),
    ]
    search_fields = ["product__name", "status", "warehouse__name"]


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def material_movement_create(request):
    if request.method == "POST":
        form = MaterialMovementForm(request.POST)
        if form.is_valid():
            movement = form.save()
            process_material_movement(movement)
            messages.success(request, "Mutasi material disimpan.")
            return redirect("erp:material_movement_list")
    else:
        form = MaterialMovementForm()
    return render(request, "erp/generic_form.html", {"form": form, "title": "Mutasi Material"})


class MaterialMovementListView(GenericListView):
    model = MaterialMovement
    title = "Mutasi Material"
    create_url = "erp:material_movement_create"
    columns = [("Material", "material"), ("Tipe", "movement_type"), ("Qty", "qty"), ("Gudang", "warehouse")]
    search_fields = ["material__name", "movement_type", "warehouse__name"]


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def transfer_create(request):
    if request.method == "POST":
        form = WarehouseTransferForm(request.POST)
        if form.is_valid():
            transfer = form.save()
            return redirect("erp:transfer_detail", pk=transfer.id)
    else:
        form = WarehouseTransferForm()
    return render(request, "erp/generic_form.html", {"form": form, "title": "Buat Mutasi Gudang"})


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def transfer_detail(request, pk):
    transfer = get_object_or_404(WarehouseTransfer, pk=pk)
    items = WarehouseTransferItem.objects.filter(transfer=transfer)
    fabric_items = FabricItem.objects.filter(
        length_remaining_m__gt=0, warehouse=transfer.from_warehouse
    )
    cutting_units = CuttingUnit.objects.filter(
        status__in=[CuttingUnitStatus.READY, CuttingUnitStatus.AT_SUBCON],
        warehouse=transfer.from_warehouse,
        qty_remaining__gt=0,
    )
    finished_goods = FinishedGood.objects.filter(
        status="READY", warehouse=transfer.from_warehouse, qty_remaining__gt=0
    )
    bundle_stocks = BundleStock.objects.filter(
        status="READY", warehouse=transfer.from_warehouse, qty_remaining__gt=0
    )
    item_options = {
        "FABRIC": [
            {
                "id": str(item.id),
                "label": f"{item.series_code}/{item.bundle_code} - {item.color} ({item.length_remaining_m} m) [{item.warehouse.name}]",
            }
            for item in fabric_items
        ],
        "CUTTING": [
            {
                "id": str(item.id),
                "label": f"{item.product.name} ({item.status}) Qty:{item.qty_remaining} [{item.warehouse.name}]",
            }
            for item in cutting_units
        ],
        "FG": [
            {
                "id": str(item.id),
                "label": f"{item.product.name} Qty:{item.qty_remaining} [{item.warehouse.name}]",
            }
            for item in finished_goods
        ],
        "BUNDLE": [
            {
                "id": str(item.id),
                "label": f"{item.bundle_product.name} Qty:{item.qty_remaining} [{item.warehouse.name}]",
            }
            for item in bundle_stocks
        ],
    }
    if request.method == "POST":
        if transfer.status != "DRAFT":
            messages.error(request, "Transfer sudah dikirim, tidak bisa tambah item.")
            return redirect("erp:transfer_detail", pk=transfer.id)
        form = TransferItemEntryForm(
            request.POST, allowed_ids=item_options, from_warehouse=transfer.from_warehouse
        )
        if form.is_valid():
            WarehouseTransferItem.objects.create(
                transfer=transfer,
                item_type=form.cleaned_data["item_type"],
                item_id=UUID(form.cleaned_data["item_id"]),
                qty=form.cleaned_data["qty"],
            )
            messages.success(request, "Item transfer ditambahkan.")
            return redirect("erp:transfer_detail", pk=transfer.id)
    else:
        form = TransferItemEntryForm(
            allowed_ids=item_options, from_warehouse=transfer.from_warehouse
        )
    return render(
        request,
        "erp/transfer_detail.html",
        {"transfer": transfer, "items": items, "form": form, "item_options": item_options},
    )


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def transfer_send(request, pk):
    transfer = get_object_or_404(WarehouseTransfer, pk=pk)
    process_transfer_send(transfer)
    messages.success(request, "Transfer dikirim.")
    return redirect("erp:transfer_detail", pk=pk)


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def transfer_receive(request, pk):
    transfer = get_object_or_404(WarehouseTransfer, pk=pk)
    process_transfer_receive(transfer)
    messages.success(request, "Transfer diterima.")
    return redirect("erp:transfer_detail", pk=pk)


class TransferListView(GenericListView):
    model = WarehouseTransfer
    title = "Mutasi Gudang"
    create_url = "erp:transfer_create"
    detail_url_name = "erp:transfer_detail"
    columns = [("Dari", "from_warehouse"), ("Ke", "to_warehouse"), ("Status", "status")]
    search_fields = ["from_warehouse__name", "to_warehouse__name", "status"]


class SubconTransferListView(GenericListView):
    model = WarehouseTransfer
    title = "Pengiriman ke Subkon"
    create_url = "erp:subcon_dispatch"
    detail_url_name = "erp:transfer_detail"
    edit_url_name = "erp:subcon_transfer_edit"
    delete_url_name = "erp:subcon_transfer_delete"
    delete_confirm_message = "Yakin hapus pengiriman ini?"
    columns = [
        ("Tanggal", "created_at"),
        ("Dari", "from_warehouse"),
        ("Subkon", "to_warehouse"),
        ("Status", "status"),
        ("Catatan", "note"),
    ]
    search_fields = ["from_warehouse__name", "to_warehouse__name", "status", "note"]

    def get_queryset(self):
        subcon_warehouse_ids = Subcontractor.objects.values_list("warehouse_id", flat=True)
        return super().get_queryset().filter(to_warehouse_id__in=subcon_warehouse_ids)


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def subcon_transfer_edit(request, pk):
    transfer = get_object_or_404(WarehouseTransfer, pk=pk)
    if transfer.status != TransferStatus.DRAFT:
        messages.warning(request, "Pengiriman sudah diproses, tidak bisa diedit.")
        return redirect("erp:subcon_transfer_list")
    if request.method == "POST":
        form = WarehouseTransferForm(request.POST, instance=transfer)
        if form.is_valid():
            form.save()
            messages.success(request, "Pengiriman diperbarui.")
            return redirect("erp:subcon_transfer_list")
    else:
        form = WarehouseTransferForm(instance=transfer)
    subcon_warehouse_ids = Subcontractor.objects.values_list("warehouse_id", flat=True)
    form.fields["to_warehouse"].queryset = Warehouse.objects.filter(id__in=subcon_warehouse_ids)
    form.fields["from_warehouse"].queryset = Warehouse.objects.filter(type="WIP")
    return render(request, "erp/generic_form.html", {"form": form, "title": "Edit Pengiriman Subkon"})


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def subcon_transfer_delete(request, pk):
    transfer = get_object_or_404(WarehouseTransfer, pk=pk)
    if transfer.status != TransferStatus.DRAFT:
        messages.warning(request, "Pengiriman sudah diproses, tidak bisa dihapus.")
        return redirect("erp:subcon_transfer_list")
    if request.method == "POST":
        with transaction.atomic():
            WarehouseTransferItem.objects.filter(transfer=transfer).delete()
            transfer.delete()
        messages.success(request, "Pengiriman dihapus.")
    return redirect("erp:subcon_transfer_list")


@role_required(ROLE_ADMIN, ROLE_WAREHOUSE)
def finished_good_receive(request):
    cutting_qs = CuttingUnit.objects.filter(qty_remaining__gt=0).filter(
        Q(status__in=[CuttingUnitStatus.READY, CuttingUnitStatus.AT_SUBCON])
        | Q(status=CuttingUnitStatus.IN_TRANSIT, warehouse__subcontractor__isnull=False)
    )
    fg_qs = Warehouse.objects.filter(type="FG")
    subcon_qs = Subcontractor.objects.all()
    if request.method == "POST":
        header_form = FinishedGoodReceiptForm(
            request.POST, subcon_qs=subcon_qs, warehouse_qs=fg_qs
        )
        detail_form = FinishedGoodReceiptDetailForm(request.POST)
        if header_form.is_valid() and detail_form.is_valid():
            try:
                with transaction.atomic():
                    receipt = header_form.save()
                    subcon = receipt.subcontractor
                    units = {
                        str(u.id): u
                        for u in cutting_qs.select_related("warehouse", "product")
                    }
                    rows = detail_form.cleaned_data["rows"]
                    missing = [uid for uid, _, _ in rows if uid not in units]
                    if missing:
                        raise ValueError("Ada cutting unit yang tidak valid.")
                    for unit_id, qty_good, qty_defect in rows:
                        unit = units[unit_id]
                        if subcon and unit.warehouse_id != subcon.warehouse_id:
                            raise ValueError("Cutting unit tidak berada di subkon terpilih.")
                        total = qty_good + qty_defect
                        if total > unit.qty_remaining:
                            raise ValueError("Total qty melebihi sisa WIP.")
                        fg = receive_finished_goods(
                            cutting_unit=unit,
                            qty_good=qty_good,
                            qty_defect=qty_defect,
                            sewing_cost_per_pcs=receipt.sewing_cost_per_pcs,
                            fg_warehouse=receipt.fg_warehouse,
                        )
                        FinishedGoodReceiptItem.objects.create(
                            receipt=receipt,
                            cutting_unit=unit,
                            finished_good=fg,
                            qty_good=qty_good,
                            qty_defect=qty_defect,
                        )
            except ValueError as exc:
                messages.error(request, str(exc))
                return redirect("erp:finished_good_receive")
            messages.success(request, "Barang jadi diterima.")
            return redirect("erp:finished_good_list")
    else:
        header_form = FinishedGoodReceiptForm(subcon_qs=subcon_qs, warehouse_qs=fg_qs)
        detail_form = FinishedGoodReceiptDetailForm()
    cutting_units_data = [
        {
            "id": str(unit.id),
            "product": unit.product.name,
            "qty_remaining": unit.qty_remaining,
            "warehouse_id": str(unit.warehouse_id),
            "warehouse": unit.warehouse.name,
        }
        for unit in cutting_qs.select_related("warehouse", "product")
    ]
    subcon_map = {
        str(sub.id): str(sub.warehouse_id) for sub in subcon_qs
    }
    return render(
        request,
        "erp/finished_good_receive.html",
        {
            "header_form": header_form,
            "detail_form": detail_form,
            "title": "Terima Barang Jadi",
            "cutting_units_data": cutting_units_data,
            "subcon_map": subcon_map,
        },
    )


class FinishedGoodListView(GenericListView):
    model = FinishedGood
    title = "Barang Jadi"
    create_url = "erp:finished_good_receive"
    columns = [
        ("ID", "id"),
        ("Produk", "product"),
        ("Qty", "qty_remaining"),
        ("Gudang", "warehouse"),
        ("Status", "status"),
        ("Total Cost", "total_cost"),
    ]
    search_fields = ["product__name", "status", "warehouse__name"]


@role_required(ROLE_ADMIN, ROLE_SALES)
def sale_create(request):
    if request.method == "POST":
        form = SaleForm(request.POST)
        if form.is_valid():
            sale = form.save()
            return redirect("erp:sale_detail", pk=sale.id)
    else:
        form = SaleForm()
    return render(request, "erp/generic_form.html", {"form": form, "title": "Buat Penjualan"})


@role_required(ROLE_ADMIN, ROLE_SALES)
def sale_detail(request, pk):
    sale = get_object_or_404(Sale, pk=pk)
    items = SaleItem.objects.filter(sale=sale)
    fabric_items = FabricItem.objects.filter(length_remaining_m__gt=0)
    bundle_stocks = BundleStock.objects.filter(status="READY", qty_remaining__gt=0)
    item_options = {
        "FABRIC": [
            {
                "id": str(item.id),
                "label": f"{item.series_code}/{item.bundle_code} - {item.color} ({item.length_remaining_m} m) [{item.warehouse.name}]",
            }
            for item in fabric_items
        ],
        "BUNDLE": [
            {
                "id": str(item.id),
                "label": f"{item.bundle_product.name} Qty:{item.qty_remaining} [{item.warehouse.name}]",
            }
            for item in bundle_stocks
        ],
    }
    if request.method == "POST":
        if sale.processed:
            messages.error(request, "Penjualan sudah diproses, tidak bisa tambah item.")
            return redirect("erp:sale_detail", pk=pk)
        form = SaleItemEntryForm(request.POST, allowed_ids=item_options)
        if form.is_valid():
            SaleItem.objects.create(
                sale=sale,
                item_type=form.cleaned_data["item_type"],
                item_id=UUID(form.cleaned_data["item_id"]),
                qty=form.cleaned_data["qty"],
                price=form.cleaned_data["price"],
            )
            messages.success(request, "Item penjualan ditambahkan.")
            return redirect("erp:sale_detail", pk=pk)
    else:
        form = SaleItemEntryForm(allowed_ids=item_options)
    return render(
        request,
        "erp/sale_detail.html",
        {"sale": sale, "items": items, "form": form, "item_options": item_options},
    )


@role_required(ROLE_ADMIN, ROLE_SALES)
def sale_process(request, pk):
    sale = get_object_or_404(Sale, pk=pk)
    if sale.processed:
        messages.info(request, "Penjualan sudah diproses.")
        return redirect("erp:sale_detail", pk=pk)
    process_sale(sale)
    messages.success(request, "Penjualan diproses.")
    return redirect("erp:sale_detail", pk=pk)


class SaleListView(GenericListView):
    model = Sale
    title = "Penjualan"
    create_url = "erp:sale_create"
    detail_url_name = "erp:sale_detail"
    columns = [("Tanggal", "sale_date"), ("Customer", "customer_name"), ("Total", "total_amount"), ("Status", "processed")]
    search_fields = ["customer_name"]


@role_required(ROLE_ADMIN, ROLE_FINANCE)
def closing_create(request):
    if request.method == "POST":
        form = ClosingPeriodForm(request.POST)
        if form.is_valid():
            year = form.cleaned_data["year"]
            month = form.cleaned_data["month"]
            result = run_closing(year, month)
            messages.success(
                request,
                f"Closing {month}/{year} selesai. Alokasi per unit: {result.allocated_cost_per_unit:.2f}",
            )
            return redirect("erp:closing_list")
    else:
        form = ClosingPeriodForm(initial={"year": date.today().year, "month": date.today().month})
    return render(request, "erp/generic_form.html", {"form": form, "title": "Closing Bulanan"})


class ClosingListView(GenericListView):
    model = ClosingPeriod
    title = "Closing Bulanan"
    create_url = "erp:closing_create"
    columns = [("Periode", "month"), ("Tahun", "year"), ("Metode", "inventory_method"), ("Total Material", "total_material_cost")]
    search_fields = ["inventory_method"]


@login_required
def report_stock(request):
    fabric_items = FabricItem.objects.all()
    cutting_units = CuttingUnit.objects.filter(status__in=[CuttingUnitStatus.READY, CuttingUnitStatus.AT_SUBCON])
    finished_goods = FinishedGood.objects.filter(status="READY")
    bundle_stocks = BundleStock.objects.filter(status="READY")
    return render(
        request,
        "erp/report_stock.html",
        {
            "fabric_items": fabric_items,
            "cutting_units": cutting_units,
            "finished_goods": finished_goods,
            "bundle_stocks": bundle_stocks,
        },
    )


@login_required
def report_inventory_value(request):
    fabric_value_total = Decimal("0")
    for item in FabricItem.objects.all():
        fabric_value_total += Decimal(item.length_remaining_m) * Decimal(item.purchase_price_per_meter)
    cutting_value_total = Decimal("0")
    for unit in CuttingUnit.objects.filter(
        status__in=[CuttingUnitStatus.READY, CuttingUnitStatus.AT_SUBCON]
    ):
        cutting_value_total += Decimal(unit.cost_initial) * Decimal(unit.qty_remaining)
    fg_value_total = Decimal("0")
    for fg in FinishedGood.objects.filter(status="READY"):
        fg_value_total += Decimal(fg.total_cost) * Decimal(fg.qty_remaining)
    bundle_value_total = Decimal("0")
    for bundle in BundleStock.objects.filter(status="READY"):
        bundle_value_total += Decimal(bundle.total_cost) * Decimal(bundle.qty_remaining)
    total_value = fabric_value_total + cutting_value_total + fg_value_total + bundle_value_total
    return render(
        request,
        "erp/report_inventory_value.html",
        {
            "fabric_value": fabric_value_total,
            "cutting_value": cutting_value_total,
            "fg_value": fg_value_total,
            "bundle_value": bundle_value_total,
            "total_value": total_value,
        },
    )


@login_required
def report_inventory_by_warehouse(request):
    rows = []
    for wh in Warehouse.objects.all():
        fabric_value = Decimal("0")
        for item in FabricItem.objects.filter(warehouse=wh):
            fabric_value += Decimal(item.length_remaining_m) * Decimal(item.purchase_price_per_meter)
        wip_value = Decimal("0")
        for unit in CuttingUnit.objects.filter(
            warehouse=wh,
            status__in=[
                CuttingUnitStatus.READY,
                CuttingUnitStatus.AT_SUBCON,
                CuttingUnitStatus.IN_TRANSIT,
            ],
        ):
            wip_value += Decimal(unit.cost_initial) * Decimal(unit.qty_remaining)
        fg_value = Decimal("0")
        for fg in FinishedGood.objects.filter(warehouse=wh, status="READY"):
            fg_value += Decimal(fg.total_cost) * Decimal(fg.qty_remaining)
        bundle_value = Decimal("0")
        for bundle in BundleStock.objects.filter(warehouse=wh, status="READY"):
            bundle_value += Decimal(bundle.total_cost) * Decimal(bundle.qty_remaining)
        rows.append(
            {
                "warehouse": wh,
                "fabric_value": fabric_value,
                "wip_value": wip_value,
                "fg_value": fg_value,
                "bundle_value": bundle_value,
                "total": fabric_value + wip_value + fg_value + bundle_value,
            }
        )
    return render(request, "erp/report_inventory_by_warehouse.html", {"rows": rows})


@login_required
def report_hpp(request):
    hpp = []
    for row in (
        FinishedGood.objects.filter(status="READY", cutting_unit__isnull=False)
        .values("product__name")
        .annotate(total_cost=Sum(F("total_cost") * F("qty")), total_qty=Sum("qty"))
        .order_by("product__name")
    ):
        total_qty = row["total_qty"] or 0
        avg_cost = (row["total_cost"] / total_qty) if total_qty else 0
        hpp.append({"product__name": row["product__name"], "avg_cost": avg_cost})
    return render(request, "erp/report_hpp.html", {"hpp": hpp})


@login_required
def report_hpp_series(request):
    hpp = []
    rows = (
        FinishedGood.objects.filter(status="READY")
        .values(
            "cutting_unit__batch__fabric_item__bundle__receipt__series__code",
            "cutting_unit__batch__fabric_item__bundle__receipt__series__motif",
        )
        .annotate(total_cost=Sum(F("total_cost") * F("qty")), total_qty=Sum("qty"))
        .order_by("cutting_unit__batch__fabric_item__bundle__receipt__series__code")
    )
    for row in rows:
        total_qty = row["total_qty"] or 0
        avg_cost = (row["total_cost"] / total_qty) if total_qty else 0
        hpp.append(
            {
                "cutting_unit__batch__fabric_item__bundle__receipt__series__code": row[
                    "cutting_unit__batch__fabric_item__bundle__receipt__series__code"
                ],
                "cutting_unit__batch__fabric_item__bundle__receipt__series__motif": row[
                    "cutting_unit__batch__fabric_item__bundle__receipt__series__motif"
                ],
                "total_cost": row["total_cost"],
                "qty": total_qty,
                "avg_cost": avg_cost,
            }
        )
    return render(request, "erp/report_hpp_series.html", {"hpp": hpp})


@login_required
def report_subcon_productivity(request):
    subcon_data = (
        CuttingUnit.objects.filter(status=CuttingUnitStatus.AT_SUBCON)
        .values("warehouse__name")
        .annotate(total=Sum("qty_remaining"))
    )
    return render(request, "erp/report_subcon.html", {"subcon_data": subcon_data})
