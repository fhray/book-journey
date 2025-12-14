from django.contrib import admin

from .models import Book, CheckIn


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ["codename", "title", "author", "pub_year"]


@admin.register(CheckIn)
class CheckInAdmin(admin.ModelAdmin):
    list_display = ["book", "checkin_time", "location_name"]
