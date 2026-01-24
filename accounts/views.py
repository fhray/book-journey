from django.contrib.auth.views import LoginView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views import generic

from .forms import CustomUserCreationForm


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


class UserDetailView(generic.TemplateView):
    template_name = "accounts/user_detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        if user.is_anonymous:
            return redirect("accounts:login")
        context["user"] = user
        context["home_country_flag_path"] = user.home_country.flag if user.home_country else None
        return context
