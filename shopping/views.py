from django.conf import settings
from django.contrib import messages
from django.urls import reverse_lazy
from django.http import HttpResponseRedirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.views.generic import View, CreateView, UpdateView, ListView, DetailView, DeleteView

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from . import utils
from .models import ShopItem, Shoplist
from .serializers import AudioFileSerializer, AudioTextSerializer


def convert_to_text(audio_file, sample_rate, sample_width) -> tuple[str, bool]:
    """Converts the audio file received from form to text.
    Returns the text and error status.
    """
    try:
        return utils.speech_to_text(audio_file.read(), sample_rate, sample_width), False
    except utils.UnknownValueError:
        return "Unable to understand", True
    except utils.RequestError:
        return "something went wrong with the request", True
    except Exception as error:
        return str(error), True


class AudioUploadView(APIView):

    permission_classes = [IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        serializer = AudioFileSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        audio_file = serializer.validated_data['audio']
        text, error = convert_to_text(audio_file, 16000, 4)
        if error:
            return Response({"message": text, "error": error}, status=status.HTTP_200_OK)

        result = utils.process_command(text, settings.MODEL)
        return process_result(request, result)


class AudioTextUploadView(APIView):

    permission_classes = [IsAuthenticated]
    parser_classes = (JSONParser,)

    def post(self, request, *args, **kwargs):
        serializer = AudioTextSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        text = serializer.validated_data['text']
        if not text:
            return Response({"error": "No text provided."}, status=status.HTTP_400_BAD_REQUEST)

        result = utils.process_command(text, settings.MODEL)
        return process_result(request, result)


def process_result(request, result):
    if result["action"] == "addItem":
        shoplist = Shoplist.objects.filter(done=False, user=request.user).order_by("-created_on").first()
        if shoplist is None:
            shoplist = Shoplist.objects.create(user=request.user, name="", done=False)

        for item in result["items"]:
            ShopItem.objects.create(**item, shoplist=shoplist)

        length = len(result["items"])
        return Response({"message": f"added {length} items"}, status=status.HTTP_200_OK)

    if result["action"] == "removeItem":
        shoplist = Shoplist.objects.filter(done=False, user=request.user).order_by("-created_on").first()
        if shoplist is None:
            return Response({"message": "list is empty"}, status=status.HTTP_200_OK)

        for item in result["items"]:
            ShopItem.objects.filter(name__icontains=item).delete()

        length = len(result["items"])
        return Response({"message": f"removed {length} items"}, status=status.HTTP_200_OK)

    if result["action"] == "searchItem":
        shoplist = Shoplist.objects.filter(done=False, user=request.user).order_by("-created_on").first()
        if shoplist is None:
            return Response({"message": "list is empty"}, status=status.HTTP_200_OK)

        items = [item for query in result["items"] for item in ShopItem.objects.filter(name__iexact=query, shoplist=shoplist)]
        length = len(items)
        if length == 1:
            item = items[0]
            return Response({"message": f"found one item {item.name} - {item.quantity}{item.unit}"}, status=status.HTTP_200_OK)
        else:
            return Response({"message": f"found {length} items"}, status=status.HTTP_200_OK)

    if result["action"] == "createList":
        shoplist = Shoplist.objects.create(name=result.get("name", ""), user=request.user)
        return Response({"message": "created new list"}, status=status.HTTP_200_OK)

    if result["action"] == "deleteList":
        Shoplist.objects.filter(done=False, user=request.user).order_by("-created_on").first().delete()
        return Response({"message": "deleted recent list"}, status=status.HTTP_200_OK)

    if result["action"] == "renameList":
        shoplist = Shoplist.objects.filter(done=False, user=request.user).order_by("-created_on").first()
        if shoplist is None:
            return Response({"message": "no shopping list found"}, status=status.HTTP_200_OK)

        shoplist.name = result["name"]
        shoplist.save()
        return Response({"message": f"rename recent list to {shoplist.name}"}, status=status.HTTP_200_OK)

    if result["action"] == "countItem":
        if name := result["name"]:
            shoplist = Shoplist.objects.filter(name_iexact=name, user=request.user).order_by("-created_on").first()
        else:
            shoplist = Shoplist.objects.filter(done=False, user=request.user).order_by("-created_on").first()

        if shoplist is None:
            return Response({"message": "no shopping list found"}, status=status.HTTP_200_OK)

        count = ShopItem.objects.filter(shoplist=shoplist).count()
        return Response({"message": f"{count} shopping items found in {shoplist.name}"}, status=status.HTTP_200_OK)

    return Response({"message": "invalid command", "error": True}, status=status.HTTP_200_OK)


class ShoplistCreateView(LoginRequiredMixin, CreateView):

    model = Shoplist
    template_name = "shopping/create-shopping-list.html"
    fields = ["name"]
    success_url = reverse_lazy("shop:list")

    def form_valid(self, form):
        form.instance.user = self.request.user
        if not form.instance.name:
            form.instance.name = str(form.instance.created_on)
        return super().form_valid(form)


class ShoplistsView(LoginRequiredMixin, ListView):
    """View to display shopping lists for the current user."""

    model = Shoplist
    template_name = "shopping/shopping-lists.html"
    context_object_name = "shoplists"
    ordering = ["-created_on"]

    def get_queryset(self):
        return self.model.objects.filter(user=self.request.user).order_by(*self.ordering)



class ShoplistDetailView(LoginRequiredMixin, DetailView):

    model = Shoplist
    template_name = "shopping/shopping-list.html"
    context_object_name = "shoplist"

    def get_context_data(self, **kwargs):
        kwargs["shopitems"] = ShopItem.objects.filter(shoplist=self.get_object()).all()
        return super().get_context_data(**kwargs)


class ShoplistDeleteView(LoginRequiredMixin, DeleteView):

    model = Shoplist
    template_name = "shopping/delete-shopping-list.html"
    success_url = reverse_lazy("shop:list")


class ShopitemCreateView(LoginRequiredMixin, CreateView):

    model = ShopItem
    template_name = "shopping/add-item.html"
    fields = ["name", "quantity", "unit"]

    def get_context_data(self, **kwargs):
        kwargs["shoplist"] = Shoplist.objects.get(pk=self.kwargs["pk"])
        return super().get_context_data(**kwargs)

    def post(self, request, *args, **kwargs):
        shoplist = Shoplist.objects.filter(user=request.user, done=False).first()
        if shoplist is None:
            shoplist = Shoplist.object.create(name="", user=request.user, done=False)
        name = request.POST["name"]
        quantity = request.POST["quantity"]
        unit = request.POST["unit"]
        ShopItem.objects.create(name=name, quantity=quantity, unit=unit, category="", purchased=False, shoplist=shoplist)
        return HttpResponseRedirect(reverse_lazy("shop:detail", kwargs={"pk": shoplist.id}))


class ShopitemDetailView(LoginRequiredMixin, DetailView):

    model = ShopItem
    template_name = 'shopping/shopitem-detail.html'
    context_object_name = 'shopitem'


class ShopitemUpdateView(LoginRequiredMixin, UpdateView):

    model = ShopItem
    template_name = "shopping/update-item.html"
    context_object_name = "shopitem"
    fields = ["name", "quantity", "unit"]

    def form_valid(self, form):
        shopitem = form.save(commit=False)
        shopitem.save()
        return HttpResponseRedirect(reverse_lazy("shop:detail", kwargs={"pk": shopitem.shoplist.id}))


class ShopitemDeleteView(LoginRequiredMixin, DeleteView):

    model = ShopItem
    template_name = "shopping/delete-item.html"
    context_object_name = "shopitem"

    def get_queryset(self):
        return ShopItem.objects.filter(shoplist__user=self.request.user)

    def get_success_url(self):
        shoplist_id = self.object.shoplist.id
        return reverse_lazy("shop:detail", kwargs={"pk": shoplist_id})


class ShoppingView(LoginRequiredMixin, View):
    """View for displaying shopping items with checkboxes to mark purchased items."""

    template_name = "shopping/checklist.html"

    def get(self, request, *args, **kwargs):
        pk = kwargs["pk"]
        shoplist = Shoplist.objects.get(pk=pk)
        if shoplist is None or shoplist.user != request.user:
            messages.error(request, "no shopping list found")
            return redirect(reverse_lazy("shop:list"))
        items = shoplist.items.all()
        return render(request, self.template_name, {"shoplist": shoplist, "items": items})

    def post(self, request, *args, **kwargs):
        pk = kwargs["pk"]
        shoplist = Shoplist.objects.filter(pk=pk, user=request.user).first()

        if not shoplist.done:
            checked_item_ids = request.POST.getlist("items")
            ShopItem.objects.filter(id__in=checked_item_ids).update(purchased=True)
            shoplist.done = True
            shoplist.save()

        return redirect(reverse_lazy("shop:list"))
