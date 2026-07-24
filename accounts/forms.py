import re

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django_countries.fields import CountryField

from books.logic import load_words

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
        username = cleaned_data.get("username")
        if not username:  # django already checks for duplicate usernames. In this case username = None
            return cleaned_data
        if len(username) > 50 or len(username) < 3:
            self.add_error("username", "Username must be between 3 and 50 characters.")
        if any(char in username for char in [" ", ";", ",", "\\", ":", '"', "'", "|", "@"]):
            self.add_error("username", "Username contains invalid characters.")
        if User.objects.filter(username=username).exists():
            self.add_error("username", "A user with that username already exists.")
        if self.username_contains_bad_word(username):
            self.add_error("username", "Please check your username for inappropriate words.")
        return cleaned_data

    def username_contains_bad_word(self, username):
        bad_words = load_words("resources/bad_words.txt")
        substrings = re.split(r"[- _ . - + * #]+", username.lower())  # split using multiple delimiters
        for s in substrings:
            if len(s) > 1:
                if any(bad_word == s for bad_word in bad_words):
                    return True
        return False


User = get_user_model()


class AboutMeForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["about_me", "receive_email_notifications"]
        widgets = {
            "about_me": forms.Textarea(
                attrs={
                    "rows": 4,
                    "cols": 80,
                }
            ),
            "receive_email_notifications": forms.CheckboxInput(
                attrs={
                    "class": "form-check-input",
                    "role": "switch",
                }
            ),
        }
