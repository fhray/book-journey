from django.conf import settings
from django.contrib import admin

from .models import Book, CheckIn

User = settings.AUTH_USER_MODEL


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = [
        "codename",
        "title",
        "author",
        "pub_year",
        "created_by",
        "number_of_followers",
        "total_checkins",
        "list_of_readers",
        "distance_travelled_km",
    ]


@admin.register(CheckIn)
class CheckInAdmin(admin.ModelAdmin):
    list_display = ["book", "checkin_time", "location_name"]
