from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from django_countries.fields import CountryField


class User(AbstractUser):
    username = models.CharField(
        _("username"),
        max_length=50,
        unique=True,
        help_text=_("Required. 50 characters or fewer. Letters, digits and @/./+/-/_ only."),
    )
    home_country = CountryField()
    about_me = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.username

    @property
    def number_of_books_created(self) -> int:
        """Return the number of books created by the user."""
        return self.created_by.count()

    @property
    def number_of_books_reading(self) -> int:
        """Return the number of books the user is reading."""
        return self.readers.count()

    @property
    def number_of_checkins(self) -> int:
        """Return the number of check-ins made by the user."""
        return self.checkins.count()

    @property
    def get_country_flag(self):
        """Return the country flag URL of the user's home country, or None if not set."""
        if not self.home_country:
            return None
        return self.home_country.flag
