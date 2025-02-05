from django.conf import settings
from django.urls import reverse

from rest_framework import status
from rest_framework.response import Response

from . import utils
from . import serializers
from .models import ShopItem, Shoplist, Item




class CommandResponseMixin:

    def process_command(self, request, text_command):
        try:
            result = utils.process_command(text_command, settings.MODEL)
        except Exception:
            import traceback
            print(traceback.format_exc())
            data = {"message": "unable to process the command"}
            return Response(data, status.HTTP_400_BAD_REQUEST)

        if result.get("error"):
            return Response({"message": result["error"]})

        print("Result:", result)
        action = result.get("action", "")

        if action == "addItem":
            response = self.add_item(request, *result["items"])
        elif action == "removeItem":
            response = self.remove_item(request, *result["items"])
        elif action == "searchItem":
            response = self.search_item(request, *result["items"])
        elif action == "createList":
            response = self.create_list(request, result["name"])
        elif action == "deleteList":
            response = self.delete_list(request, result["name"])
        elif action == "renameList":
            response = self.rename_list(request, result["oldname"], result["newname"])
        else:
            data = {"message": f"Inavlid action: {action}" if action else "invalid voice command"}
            return Response(data, status.HTTP_400_BAD_REQUEST)

        response.data["action"] = action
        return response

    def add_item(self, request, *items):
        shoplist, *_ = Shoplist.objects.get_or_create_recent(user=request.user)

        invalid = []
        duplicates = []
        available = []
        limited = []
        unavailable = []

        for item in items:
            item_obj = Item.objects.matches(item["name"])

            if item_obj:
                if shoplist.items.filter(item__name__iexact=item["name"]):
                    duplicates.append(item)

                if item["quantity"] <= 0:
                    invalid.append(item)
                elif item["quantity"] <= item_obj.quantity:
                    available.append(item)
                else:
                    limited.append(item)
            else:
                unavailable.append(item)

        data = {
            "data": {
                "duplicates": duplicates,
                "available": available,
                "limited": limited,
                "unavailable": unavailable,
                "invalid": invalid,
            },
            "shoplist": shoplist.name,
            "url": reverse("shop:add-bulk", kwargs={'pk': shoplist.pk}),
        }
        return Response(data, status.HTTP_200_OK)


    def remove_item(self, request, *items):
        shoplist = Shoplist.objects.recent(user=request.user)
        if shoplist is None:
            data = {"data": None, "message": "no recent shopping list found"}
            return Response(data, status.HTTP_404_NOT_FOUND)

        deleted_items = [
            item for item_name in items
            for item in ShopItem.objects.filter(shoplist=shoplist, item__name__iexact=item_name)
        ]

        for item in deleted_items:
            item.delete()

        item_serializer = serializers.ShopItemSerializer(deleted_items, many=True)
        data = {"data": item_serializer.data}
        return Response(data, status.HTTP_200_OK)


    def search_item(self, request, *items):
        shoplist = Shoplist.objects.recent(user=request.user)
        if shoplist is None:
            data = {"data": None, "message": "no recent shopping list found"}
            return Response(data, status.HTTP_404_NOT_FOUND)

        items_found = [
            item for item_name in items
            for item in ShopItem.objects.filter(shoplist=shoplist, item__name__iexact=item_name)
        ]

        item_serializer = serializers.ShopItemSerializer(items_found, many=True)
        data = {"data": item_serializer.data}
        return Response(data, status.HTTP_200_OK)


    def create_list(self, request, name = ""):
        shoplist = Shoplist.objects.create(user=request.user, name=name)
        shoplist_serializer = serializers.ShoplistSerializer(shoplist)
        data = {"data": shoplist_serializer.data}
        return Response(data, status.HTTP_200_OK)


    def delete_list(self, request, name):
        shoplist = (
            Shoplist.objects.filter(user=request.user, name__iexact=name).first()
            if name else
            Shoplist.objects.recent(user=request.user)
        )
        if shoplist is None:
            data = {"message": f"no shopping list found with name {name}" if name else "no shopping list were found"}
            return Response(data, status.HTTP_404_NOT_FOUND)

        shoplist.delete()
        shoplist_serializer = serializers.ShoplistSerializer(shoplist)
        data = {"data": shoplist_serializer.data}
        return Response(data, status.HTTP_200_OK)


    def rename_list(self, request, old_name, new_name):
        shoplist = (
            Shoplist.objects.filter(user=request.user, name__iexact=old_name).first()
            if old_name else
            Shoplist.objects.recent(user=request.user)
        )
        if shoplist is None:
            data = {
                "message": (
                    f"no shopping list found with name '{old_name}'"
                    if old_name else
                    "no recent shopping lists found"
                )
            }
            return Response(data, status.HTTP_404_NOT_FOUND)

        shoplist.name = new_name
        shoplist.save()
        shoplist_serializer = serializers.ShoplistSerializer(shoplist)
        data = {"data": shoplist_serializer.data}
        return Response(data, status.HTTP_200_OK)
