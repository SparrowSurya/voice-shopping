from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render

urlpatterns = [
    path('admin/', admin.site.urls),
    path("", lambda request: render(request, template_name="root.html"), name="root"),
    path("user/", include(("users.urls", "user"), namespace="user")),
    path("shop/", include(("shopping.urls", "shop"), namespace="shop")),
]

urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
