from django.conf import settings
from django.contrib.gis.db import models as gis_models
from django.db import models

User = settings.AUTH_USER_MODEL


class Book(models.Model):
    codename = models.CharField(max_length=100, blank=False, null=False, unique=True)
    title = models.CharField(max_length=200, blank=False, null=False)
    author = models.CharField(max_length=200, blank=False, null=False)
    language = models.CharField(max_length=50, blank=True, null=True)
    pub_year = models.IntegerField("year published", blank=True, null=True)

    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name="created_by", blank=True, null=True)
    readers = models.ManyToManyField(User, related_name="readers", blank=True)

    def __str__(self):
        return f"{self.title} ({self.author})"

    def user_is_reader_or_owner(self, user) -> bool:
        """Check if a given user is either the creator/owner of the book or a reader."""
        if user.is_anonymous:
            return False
        if self.created_by == user:
            return True
        if self.readers.filter(id=user.id).exists():
            return True
        return False


class CheckIn(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="checkins")
    checkin_time = models.DateTimeField()
    notes = models.TextField(blank=True, null=True)
    location = gis_models.PointField(geography=True, null=True, blank=True)
    location_name = models.CharField(max_length=200)

    def __str__(self):
        return f"Check-in of {self.book.codename} at {self.location_name} on {self.checkin_time}"

    def checkin_date(self):
        return self.checkin_time.date()
