from django.db.models import manager

from users.models import User


class CategoryManager(manager.Manager):
    """Custom manager for category model."""

    def matches(self, name: str):
        """Matching category."""
        return self.get_queryset().filter(name__iexact=name).first()


class MeasurementManager(manager.Manager):
    """Custom manager for measurement model."""

    def matches(self, name: str):
        """Matching measurement unit."""
        return self.get_queryset().filter(name__iexact=name).first()


class ItemManager(manager.Manager):
    """Custom manager for inventory item model."""

    def matches(self, name: str):
        """Matching measurement unit."""
        return self.get_queryset().filter(name__iexact=name).first()


class ShoplistManager(manager.Manager):
    """Custom manager for the shoplist."""

    def recent(self, user: User):
        """Recent shopping list which isn't done."""
        return self.get_queryset().filter(user=user, done=False).order_by("-created_on").first()

    def get_or_create_recent(self, user: User, name: str = ""):
        """Get recent shopping list. Create if not found."""
        shoplist = self.recent(user)
        if shoplist is None:
            return self.create(user=user, name=name), True
        return shoplist, False


class ShopItemManager(manager.Manager):
    """Custom manager for shopitem."""
