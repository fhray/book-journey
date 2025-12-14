from django.contrib.gis.db import models as gis_models
from django.db import models


class Book(models.Model):
    codename = models.CharField(max_length=100, blank=False, null=False, unique=True)
    title = models.CharField(max_length=200, blank=False, null=False)
    author = models.CharField(max_length=200, blank=False, null=False)
    language = models.CharField(max_length=50, blank=True, null=True)
    pub_year = models.IntegerField("year published", blank=True, null=True)

    def __str__(self):
        return f"{self.title} ({self.author})"


class CheckIn(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="checkins")
    checkin_time = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, null=True)
    location = gis_models.PointField(geography=True, null=True, blank=True)
    location_name = models.CharField(max_length=200)

    def __str__(self):
        return f"Check-in of {self.book.codename} at {self.location_name} on {self.checkin_time}"
