from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views import generic

from .forms import AboutMeForm, CustomUserCreationForm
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


class PasswordChangeView(SuccessMessageMixin, auth_views.PasswordChangeView):
    template_name = "accounts/password_change.html"
    success_url = reverse_lazy("books:index")
    success_message = "Password changed successfully!"


class MyAccountView(generic.TemplateView):
    template_name = "accounts/my_account.html"

    def dispatch(self, request, *args, **kwargs):  # redirect to login if not authenticated
        if request.user.is_anonymous:
            return redirect("accounts:login")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context["user"] = user
        context["home_country_flag_path"] = user.home_country.flag if user.home_country else None
        context["form"] = AboutMeForm(instance=user)
        return context

    def post(self, request, *args, **kwargs):
        form = AboutMeForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Saved!")
            return redirect("accounts:my_account")  # PRG pattern

        # If invalid, re-render page with errors
        context = self.get_context_data()
        context["form"] = form
        return self.render_to_response(context)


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
