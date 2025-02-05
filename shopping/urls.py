from django.urls import path
from django.shortcuts import render

from . import views
from . import api_views


urlpatterns = [
    path("", lambda request: render(request, template_name="shopping/voice.html"), name="shop"),
    path("voice/", api_views.AudioUploadView.as_view(), name="voice"),
    path("voicetext/", api_views.AudioTextUploadView.as_view(), name="voice-text"),

    path("create/", views.ShoplistCreateView.as_view(), name="create"),
    path("<int:pk>/delete/", views.ShoplistDeleteView.as_view(), name="delete"),
    path("list/", views.ShoplistsView.as_view(), name="list"),
    path("<int:pk>/rename/", views.ShoplistRenameView.as_view(), name="rename"),
    path("<int:pk>/", views.ShoplistDetailView.as_view(), name="detail"),

    path("<int:pk>/add/", views.ShopitemCreateView.as_view(), name="add-item"),
    path("<int:pk1>/item/<int:pk>", views.ShopitemDetailView.as_view(), name="detail-item"),
    path("<int:pk1>/update/<int:pk>", views.ShopitemUpdateView.as_view(), name="update-item"),
    path("<int:pk1>/delete/<int:pk>", views.ShopitemDeleteView.as_view(), name="delete-item"),

    path("<int:pk>/checklist", views.ShoppingView.as_view(), name="checklist"),

    path("<int:pk>/add-bulk/", api_views.AddItemsAPIView.as_view(), name="add-bulk")
]
