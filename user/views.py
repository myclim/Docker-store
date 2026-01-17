from django.urls import reverse_lazy
from django.shortcuts import redirect
from django.contrib.auth.views import LoginView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView, UpdateView, DetailView
from django.contrib import messages
from django.contrib.auth import login, logout

from cart.utils import Cart
from product.models import Product
from user.models import User
from user.forms import UserRegisterForm, UserLoginForm, UserUpdateForm


class UserProfileView(LoginRequiredMixin, DetailView):
    template_name = "user/profile.html"
    context_object_name = "user"

    def get_object(self):
        return self.request.user

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = f"Мой профиль {self.request.user.username}"
        context["user_items"] = Product.objects.filter(user=self.request.user)
        return context


class UserLoginView(LoginView):
    template_name = "user/login.html"
    form_class = UserLoginForm

    def get_success_url(self):
        return reverse_lazy("main")

    def form_valid(self, form):
        response = super().form_valid(form)
        cart = Cart(self.request)
        cart._sync_with_session()
        messages.success(self.request, "Успешный вход")
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Вход в аккаунт"
        return context


class UserUpdateView(LoginRequiredMixin, UpdateView):
    template_name = "user/update.html"
    context_object_name = "user"
    form_class = UserUpdateForm

    def get_success_url(self):
        return reverse_lazy("user:profile")

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "Профиль успешно обновлен")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Обновление профиля"
        return context


class UserRegisterView(CreateView):
    model = User
    form_class = UserRegisterForm
    template_name = "user/register.html"

    def get_success_url(self):
        return reverse_lazy("user:profile")

    def form_valid(self, form):
        user = form.save(commit=False)
        password = form.cleaned_data["password1"]
        user.set_password(password)
        user.save()

        login(self.request, user)

        messages.success(self.request, "Регистрация прошла успешно!")
        return redirect(self.get_success_url())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Регистрация"
        return context


def user_logout(request):
    if request.user.is_authenticated:
        logout(request)
        messages.success(request, "Вы успешно вышли из системы")
    else:
        messages.error(request, "Вы не авторизованы")

    return redirect("main")
