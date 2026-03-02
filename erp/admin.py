from django.contrib import admin

from . import models


admin.site.register(models.CompanySetting)
admin.site.register(models.Supplier)
admin.site.register(models.Warehouse)
admin.site.register(models.FabricSeries)
admin.site.register(models.FabricSeriesColor)
admin.site.register(models.FabricReceipt)
admin.site.register(models.FabricBundle)
admin.site.register(models.FabricItem)
admin.site.register(models.Product)
admin.site.register(models.Material)
admin.site.register(models.Subcontractor)
admin.site.register(models.CuttingBatch)
admin.site.register(models.CuttingBatchFabric)
admin.site.register(models.CuttingUnit)
admin.site.register(models.FinishedGood)
admin.site.register(models.WarehouseStockLedger)
admin.site.register(models.WarehouseTransfer)
admin.site.register(models.WarehouseTransferItem)
admin.site.register(models.MaterialMovement)
admin.site.register(models.Sale)
admin.site.register(models.SaleItem)
admin.site.register(models.ClosingPeriod)
