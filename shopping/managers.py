from django.db import models

from users.models import User


class ShoplistManager(models.Manager):
    """Custom manager for the shoplist."""

    def recent(self, user: User):
        """Recent shopping list which isn't done."""
        return self.get_queryset().filter(user=user, done=False).order_by("-created_on").first()

    def get_or_create_recent(self, user: User, name: str = ""):
        """Get recent shopping list. Create if not found."""
        shoplist = self.recent(user)
        if shoplist is None:
            shoplist = self.create(user=user, name=name)
        return shoplist


class ShopItemManager(models.Manager):
    """Custom manager for shopitem."""
