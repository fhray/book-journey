from django.conf import settings
from django.contrib.gis.db import models as gis_models
from django.db import models
from django.utils import timezone

from .geo import calculate_distance

User = settings.AUTH_USER_MODEL


class Book(models.Model):
    codename = models.CharField(max_length=100, blank=False, null=False, unique=True)
    title = models.CharField(max_length=200, blank=False, null=False)
    author = models.CharField(max_length=200, blank=False, null=False)
    language = models.CharField(max_length=50, blank=True, null=True)
    pub_year = models.IntegerField("year published", blank=True, null=True)
    isbn_10 = models.CharField("ISBN-10", max_length=10, blank=True, null=True)

    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name="created_by", blank=True, null=True)
    readers = models.ManyToManyField(User, related_name="readers", blank=True)

    def __str__(self):
        return f"{self.title} ({self.author})"

    def user_is_owner(self, user) -> bool:
        """Check if a given user is the creator/owner of the book."""
        if user.is_anonymous:
            return False
        return self.created_by == user

    def user_is_reader(self, user) -> bool:
        """Check if a given user is a reader of the book."""
        if user.is_anonymous:
            return False
        return self.readers.filter(id=user.id).exists()

    def user_is_reader_or_owner(self, user) -> bool:
        """Check if a given user is either the creator/owner of the book or a reader."""
        if user.is_anonymous:
            return False
        return self.user_is_owner(user) or self.user_is_reader(user)

    def remove_reader(self, user) -> None:
        """Remove a given user from the readers of the book."""
        if user.is_anonymous:
            return
        self.readers.remove(user)
        self.save()

    def remove_owner(self) -> None:
        """Remove the owner of the book (set to None)."""
        self.created_by = None
        self.save()

    def delete(self) -> bool:
        """Delete the book if it has no readers."""
        if self.readers.count() > 0:
            return False
        super().delete()
        return True

    def get_owner_username(self):
        """Return the username of the owner, or None if there is no owner."""
        if self.created_by is None:
            return None
        return self.created_by.username

    def get_owner_country_flag(self):
        """Return the country flag of the owner, or None if there is no owner or no country set."""
        if self.created_by is None or self.created_by.home_country is None:
            return None
        return self.created_by.home_country.flag

    def get_latest_checkin(self):
        return self.checkins.order_by("-checkin_time").first()

    @property
    def current_location_str(self) -> str:
        latest_checkin = self.checkins.order_by("-checkin_time").first()
        if not latest_checkin:
            return "-"
        return latest_checkin.location_name

    @property
    def current_location(self):
        latest_checkin = self.checkins.order_by("-checkin_time").first()
        if not latest_checkin:
            return None
        return latest_checkin

    @property
    def latest_checkin_date(self):
        latest_checkin = self.checkins.order_by("-checkin_time").first()
        if not latest_checkin:
            return None
        return latest_checkin.checkin_date

    @property
    def latest_checkin_date_str(self, format="%d.%m.%Y") -> str:
        latest_checkin = self.checkins.order_by("-checkin_time").first()
        if not latest_checkin:
            return "-"
        return latest_checkin.checkin_date.strftime(format)

    @property
    def number_of_followers(self) -> int:
        """Return the number of readers following the book."""
        if self.created_by is None:
            return self.readers.count()
        return self.readers.count() + 1  # Including the owner

    @property
    def total_checkins(self) -> int:
        """Return the total number of check-ins for the book."""
        return self.checkins.count()

    @property
    def list_of_readers(self):
        """Return a list of usernames of all readers and the owner (if any)."""
        return list(self.readers.values_list("username", flat=True))

    @property
    def owner_username(self):
        """Return the username of the owner, or 'No Owner' if there is none."""
        if self.created_by is None:
            return "-"
        return self.created_by.username

    @property
    def distance_travelled_km(self) -> float:
        """Calculate the total distance in km travelled by a book based on its check-ins history."""
        checkins = self.checkins.order_by("checkin_time")
        total_distance = 0.0

        if checkins.count() < 2:
            return total_distance

        previous_checkin = None
        for checkin in checkins:
            if previous_checkin:
                dist = calculate_distance(previous_checkin.location, checkin.location)
                dist_in_km = dist.km
                total_distance += dist_in_km
            previous_checkin = checkin
        return round(total_distance, None)

    def get_location_history(self) -> list[tuple[float, float]]:
        """Get the location history of a book as a list of (longitude, latitude) tuples. Doesn't include the current location!"""
        checkins = self.checkins.order_by("checkin_time")[::1]
        checkins = checkins[:-1]  # Exclude the latest check-in
        return [
            {
                "lon": checkin.location.x,
                "lat": checkin.location.y,
                "locationName": checkin.location_name,
                "date": checkin.checkin_date.strftime("%d/%m/%Y"),
            }
            for checkin in checkins
        ]

    list_of_readers.fget.short_description = "Readers"


class CheckIn(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="checkins")
    checkin_time = models.DateTimeField()
    notes = models.TextField(blank=True, null=True)
    location = gis_models.PointField(geography=True, null=True, blank=True)
    location_name = models.CharField(max_length=200)
    by_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="checkins", null=True)

    def __str__(self):
        return f"Check-in of {self.book.codename} at {self.location_name} on {self.checkin_time}"

    @property
    def checkin_date(self):
        local_time = timezone.localtime(self.checkin_time)
        return local_time.date()
