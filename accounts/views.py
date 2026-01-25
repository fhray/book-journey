from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views import generic

from .forms import CustomUserCreationForm
from .models import User


class SignUpView(generic.CreateView):
    form_class = CustomUserCreationForm
    success_url = reverse_lazy("accounts:login")
    template_name = "accounts/signup.html"


class UserLoginView(LoginView):
    template_name = "accounts/login.html"


class PasswordResetView(generic.TemplateView):
    template_name = "accounts/password_reset.html"


class PasswordResetDoneView(generic.TemplateView):
    template_name = "accounts/password_reset_done.html"


class MyAccountView(generic.TemplateView):
    template_name = "accounts/my_account.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        if user.is_anonymous:
            return redirect("accounts:login")
        context["user"] = user
        context["home_country_flag_path"] = user.home_country.flag if user.home_country else None
        return context


class UserDetailView(generic.DetailView, LoginRequiredMixin):
    template_name = "accounts/user_detail.html"
    context_object_name = "user"

    def get_object(self):
        username = self.kwargs.get("username")
        return User.objects.get(username=username)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.get_object()
        context["home_country_flag_path"] = user.home_country.flag if user.home_country else None
        return context
