from django.views import View
from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.urls import reverse_lazy
from django.http import HttpRequest, HttpResponse
from django.contrib import messages
from django.contrib.auth.views import LoginView, LogoutView

from .models import User
from .forms import EmailAuthenticationForm


class UserRegistrationView(View):

    template_name = "users/register.html"

    def get(self, request: HttpRequest) -> HttpResponse:
        return render(request, self.template_name)

    def post(self, request: HttpRequest) -> HttpResponse:
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        context = {"username": username, "email": email}

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, self.template_name, context)

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, self.template_name, context)

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered")
            return render(request, self.template_name, context)

        user = User.objects.create_user(username=username, password=password, email=email)
        login(request, user)
        messages.success(request, "Registration successful!")
        return redirect("root")


class UserLoginView(LoginView):

    template_name = "users/login.html"
    next_page = reverse_lazy("root")
    authentication_form = EmailAuthenticationForm
    redirect_authenticated_user = True

    def form_invalid(self, form):
        messages.error(self.request, "Invalid credentials")
        return super().form_invalid(form)


class UserLogoutView(LogoutView):

    next_page = reverse_lazy("root")
