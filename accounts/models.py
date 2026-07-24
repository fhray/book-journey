from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from django_countries.fields import CountryField


class User(AbstractUser):
    username = models.CharField(
        _("username"),
        max_length=50,
        unique=True,
    )
    home_country = CountryField()
    about_me = models.TextField(blank=True, null=True)
    receive_email_notifications = models.BooleanField(default=True)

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

    @property
    def distance_travelled_by_my_books_km(self) -> float:
        """Calculate the total distance travelled by all books created by the user."""
        total_distance = 0.0
        for book in self.created_by.all():
            total_distance += book.distance_travelled_km
        return round(total_distance)

    @property
    def distance_travelled_by_books_i_read(self) -> float:
        """Calculate the total distance travelled by all books the user is reading."""
        total_distance = 0.0
        for book in self.readers.all():
            total_distance += book.distance_travelled_km
        return round(total_distance)
