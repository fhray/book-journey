from django.contrib import admin

from .models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = [
        "username",
        "email",
        "home_country",
        "receive_email_notifications",
        "number_of_books_created",
        "number_of_books_reading",
    ]
