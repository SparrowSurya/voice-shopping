from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.core.validators import MaxLengthValidator, MinLengthValidator, MinValueValidator, MaxValueValidator

from users.models import User
from shopping import managers



class Category(models.Model):
    """Item category."""

    name = models.CharField(max_length=32, validators=[MinLengthValidator(3), MaxLengthValidator(32)])

    objects = managers.CategoryManager()
    class Meta:
        db_table = "categories"
        verbose_name = _("category")
        verbose_name_plural = _("categories")

    def __str__(self):
        return self.name


class Measurement(models.Model):
    """Item measurement."""

    name = models.CharField(max_length=16, validators=[MinLengthValidator(1), MaxLengthValidator(16)])

    class Meta:
        db_table = "measurements"
        verbose_name = _("measurement")
        verbose_name_plural = _("measurements")

    def __str__(self):
        return self.name


class Item(models.Model):
    """Inventory item."""

    name = models.CharField(max_length=64, blank=False, null=False, validators=[MinLengthValidator(3), MaxLengthValidator(64)])
    quantity = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])

    measurement = models.ForeignKey(Measurement, on_delete=models.SET_NULL, null=True, related_name="items")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name="items")

    objects = managers.ItemManager()

    class Meta:
        db_table = "items"
        verbose_name = _("item")
        verbose_name_plural = _("items")

    def __str__(self):
        return self.name


class Shoplist(models.Model):
    """Represents a collection of shoppping lists."""

    name = models.CharField(max_length=32, blank=True, validators=[MaxLengthValidator(32)])
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="shopping_lists")
    created_on = models.DateTimeField(auto_now=True)
    updated_on = models.DateTimeField(auto_now_add=True)
    done = models.BooleanField(_("shoplist status"), default=False)

    objects = managers.ShoplistManager()

    class Meta:
        db_table = "shopping_lists"
        verbose_name = _("shopping list")
        verbose_name_plural = _("shopping lists")

    def __str__(self):
        return self.name or str(self.created_on)

    def save(self, *args, **kwargs):
        self.name = self.name.strip()
        if not self.created_on:
            self.created_on = timezone.now()
        if not self.name:
            self.name = self.created_on.strftime("%d-%m-%Y %H:%M:%S")
        if self.done is None:
            self.done = False
        return super().save(*args, **kwargs)


class ShopItem(models.Model):
    """Represents a shopping item."""

    item = models.ForeignKey(Item, on_delete=models.SET_NULL, null=True, related_name="shopping_items")
    quantity = models.DecimalField(max_digits=6, decimal_places=2)

    created_on = models.DateTimeField(auto_now=True)
    updated_on = models.DateTimeField(auto_now_add=True)

    purchased = models.BooleanField(_("purchase status"), default=False)
    shoplist = models.ForeignKey(Shoplist, on_delete=models.CASCADE, related_name="items")

    objects = managers.ShopItemManager()

    class Meta:
        db_table = "shopping_items"
        verbose_name = _("shopping item")
        verbose_name_plural = _("shopping items")

    def __str__(self):
        return f"{self.item.name} - {self.shoplist!s}"
