from django.contrib.auth.views import LoginView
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
