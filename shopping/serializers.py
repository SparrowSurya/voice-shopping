from rest_framework import serializers

from . import models


class AudioFileSerializer(serializers.Serializer):
    """Voice command sent by the user."""

    audio = serializers.FileField()


class AudioTextSerializer(serializers.Serializer):
    """Voice text command sent by the browser."""

    text = serializers.CharField()


class CategorySerializer(serializers.Serializer):

    name = serializers.CharField()

    class Meta:
        model = models.Category
        fields = ["name"]


class MeasurementSerializer(serializers.Serializer):

    name = serializers.CharField()

    class Meta:
        model = models.Measurement
        fields = ["name"]


class ItemSerializer(serializers.Serializer):

    name = serializers.CharField()
    measurement = serializers.SlugRelatedField(slug_field="name", read_only=True)
    category = serializers.SlugRelatedField(slug_field="name", read_only=True)

    class Meta:
        model = models.Item
        fields = ["name", "measurement", "category"]


class ShoplistSerializer(serializers.Serializer):
    """Viewable shopping list."""

    name = serializers.CharField()
    done = serializers.BooleanField()

    class Meta:
        model = models.Shoplist
        fields = ["name", "done"]


class ShopItemSerializer(serializers.Serializer):
    """Viewable shopping item."""

    item = ItemSerializer()
    quantity = serializers.DecimalField(5, 2)

    class Meta:
        model = models.ShopItem
        fields = ["item", "quantity"]


class AddRawItemsSerializer(serializers.Serializer):
    """User provided items."""

    name = serializers.CharField()
    quantity = serializers.DecimalField(5, 2)
