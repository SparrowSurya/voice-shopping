from django.db import models
from django.utils.translation import gettext_lazy as _

from users.models import User


class Shoplist(models.Model):
    """Represents a collection of shoppping lists."""

    name = models.CharField(max_length=32, blank=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="shoplists")
    created_on = models.DateTimeField(auto_now=True)
    updated_on = models.DateTimeField(auto_now_add=True)
    done = models.BooleanField(_("shoplist status"), default=False)

    def __str__(self):
        return self.name or str(self.created_on)


class ShopItem(models.Model):
    """Represents a shopping item."""

    name = models.CharField(_("item name"), max_length=64, blank=False, null=False, default="")
    quantity = models.DecimalField(max_digits=6, decimal_places=2)
    unit = models.CharField(_("measurement of item"), max_length=8, blank=True)
    category = models.CharField(max_length=64, blank=True)

    created_on = models.DateTimeField(auto_now=True)
    updated_on = models.DateTimeField(auto_now_add=True)

    purchased = models.BooleanField(_("purchase status"), default=False)
    shoplist = models.ForeignKey(Shoplist, on_delete=models.CASCADE, related_name="items")

    def __str__(self):
        return f"{self.name} - {self.shoplist!s}"
