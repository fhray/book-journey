from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django_countries.fields import CountryField

User = get_user_model()


class CustomUserCreationForm(UserCreationForm):
    """Extended UserCreationForm to include mandatory email field."""

    email = forms.EmailField(required=True, label="Email")
    home_country = CountryField(blank_label="Select Country").formfield(required=True, label="Home Country")
    about_me = forms.CharField(widget=forms.Textarea, required=False, label="About Me")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def save(self, commit=True):
        user = super(UserCreationForm, self).save(commit=False)
        user.email = self.cleaned_data["email"]
        user.home_country = self.cleaned_data.get("home_country")
        user.about_me = self.cleaned_data.get("about_me")
        if commit:
            user.save()
        return user

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        if email and User.objects.filter(email=email).exists():
            self.add_error("email", "A user with that email already exists.")
        return cleaned_data


User = get_user_model()


class AboutMeForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["about_me"]
        widgets = {
            "about_me": forms.Textarea(
                attrs={
                    "rows": 4,
                    "cols": 80,
                }
            )
        }
