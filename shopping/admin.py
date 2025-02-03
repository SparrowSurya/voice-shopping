from django.contrib import admin

from . import models


admin.site.register(models.Category)
admin.site.register(models.Measurement)
admin.site.register(models.Item)
admin.site.register(models.Shoplist)
admin.site.register(models.ShopItem)
