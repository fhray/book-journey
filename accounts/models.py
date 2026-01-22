from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    home_country = models.CharField(max_length=100, blank=True)
