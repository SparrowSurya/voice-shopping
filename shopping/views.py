from decimal import Decimal

from django.contrib import messages
from django.urls import reverse_lazy
from django.http import HttpResponseRedirect
from django.shortcuts import redirect, render
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import View, CreateView, UpdateView, ListView, DetailView, DeleteView

from .models import ShopItem, Shoplist, Item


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


class ShoplistDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):

    model = Shoplist
    template_name = "shopping/shopping-list.html"
    context_object_name = "shoplist"

    def test_func(self):
        shoplist = self.get_object()
        return shoplist.user == self.request.user

    def get_context_data(self, **kwargs):
        kwargs["shopitems"] = ShopItem.objects.filter(shoplist=self.get_object()).all()
        return super().get_context_data(**kwargs)


class ShoplistDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):

    model = Shoplist
    template_name = "shopping/delete-shopping-list.html"
    success_url = reverse_lazy("shop:list")

    def test_func(self):
        shoplist = self.get_object()
        return shoplist.user == self.request.user


class ShoplistRenameView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):

    model = Shoplist
    template_name = "shopping/rename-shopping-list.html"
    fields = ["name"]

    def get_success_url(self):
        return reverse_lazy("shop:detail", kwargs={"pk": self.object.id})

    def test_func(self):
        shoplist = self.get_object()
        return shoplist.user == self.request.user


class ShopitemCreateView(LoginRequiredMixin, CreateView):

    model = ShopItem
    template_name = "shopping/add-item.html"
    fields = ["item", "quantity"]

    def get_context_data(self, **kwargs):
        kwargs["shoplist"] = Shoplist.objects.get(pk=self.kwargs["pk"])
        return super().get_context_data(**kwargs)

    def post(self, request, *args, **kwargs):
        self.object = None
        shoplist = Shoplist.objects.get_or_create_recent(user=request.user)

        item = Item.objects.filter(name__iexact=request.POST["name"]).first()
        if item is None:
            messages.error(request, "Item does not exist in inventory")
            context = {
                "name": request.POST["name"],
                "quantity": request.POST["quantity"],
                **self.get_context_data()
            }
            return render(request, self.template_name, context)

        try:
            quantity = Decimal(request.POST["quantity"])
            assert quantity > 0
        except Exception:
            messages.error(request, "qunatity is not a proper value")
            context = {
                "name": request.POST["name"],
                "quantity": request.POST["quantity"],
                **self.get_context_data()
            }
            return render(request, self.template_name, context)

        ShopItem.objects.create(item=item, quantity=request.POST["quantity"], purchased=False, shoplist=shoplist)
        return HttpResponseRedirect(reverse_lazy("shop:detail", kwargs={"pk": shoplist.id}))


class ShopitemDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):

    model = ShopItem
    template_name = 'shopping/shopitem-detail.html'
    context_object_name = 'shopitem'

    def test_func(self):
        shopitem = self.get_object()
        return shopitem.shoplist.user == self.request.user


class ShopitemUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):

    model = ShopItem
    template_name = "shopping/shopitem-detail.html"
    context_object_name = "shopitem"
    fields = ["item", "quantity"]

    def get_context_data(self, **kwargs):
        return super().get_context_data(**kwargs)

    def post(self, request, *args, **kwargs):
        shoplist = Shoplist.objects.filter(user=request.user, pk=kwargs["pk1"]).first()
        self.object = shopitem = ShopItem.objects.get(pk=kwargs["pk"])

        if shoplist is None:
            messages.error(request, "shopping list does not exist!")
            context = {
                "name": request.POST["name"],
                "quantity": request.POST["quantity"],
            }
            return render(request, self.template_name, context)

        item = Item.objects.filter(name__iexact=request.POST["name"]).first()
        if item is None:
            messages.error(request, "Item does not exist in inventory")
            context = {
                "name": request.POST["name"],
                "quantity": request.POST["quantity"],
            }
            return render(request, self.template_name, context)

        if shopitem is None:
            messages.error("Invalid item")
            context = {
                "name": request.POST["name"],
                "quantity": request.POST["quantity"],
            }
            return render(request, self.template_name, context)

        shopitem.item = item
        try:
            shopitem.quantity = Decimal(request.POST["quantity"])
            assert shopitem.quantity > 0
        except Exception:
            messages.error(request, "qunatity is not a proper value")
            context = {
                "name": request.POST["name"],
                "quantity": request.POST["quantity"],
                **self.get_context_data()
            }
            return render(request, self.template_name, context)

        shopitem.save()
        return HttpResponseRedirect(reverse_lazy("shop:detail", kwargs={"pk": shoplist.id}))

    def test_func(self):
        shopitem = self.get_object()
        return shopitem.shoplist.user == self.request.user


class ShopitemDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):

    model = ShopItem
    template_name = "shopping/delete-item.html"
    context_object_name = "shopitem"

    def get_queryset(self):
        return ShopItem.objects.filter(shoplist__user=self.request.user)

    def get_success_url(self):
        return reverse_lazy("shop:detail", kwargs={"pk": self.object.shoplist.id})

    def test_func(self):
        shopitem = self.get_object()
        return shopitem.shoplist.user == self.request.user


class ShoppingView(LoginRequiredMixin, UserPassesTestMixin, View):
    """View for displaying shopping items with checkboxes to mark purchased items."""

    template_name = "shopping/checklist.html"

    def get(self, request, *args, **kwargs):
        shoplist = Shoplist.objects.get(pk=kwargs["pk"])
        if shoplist is None or shoplist.user != request.user:
            messages.error(request, "no shopping list found")
            return redirect(reverse_lazy("shop:list"))

        if shoplist.done:
            messages.info("shopping already done")
            return redirect(reverse_lazy("shop:list"))

        items = shoplist.items.all()
        return render(request, self.template_name, {"shoplist": shoplist, "items": items})

    def post(self, request, *args, **kwargs):
        shoplist = Shoplist.objects.filter(pk=kwargs["pk"], user=request.user).first()

        if not shoplist.done:
            checked_item_ids = request.POST.getlist("items")
            ShopItem.objects.filter(id__in=checked_item_ids).update(purchased=True)
            shoplist.done = True
            shoplist.save()

        return redirect(reverse_lazy("shop:list"))

    def test_func(self):
        shoplist = Shoplist.objects.filter(pk=self.kwargs["pk"]).first()
        return shoplist and (shoplist.user == self.request.user)
