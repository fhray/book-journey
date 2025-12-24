from django.urls import path

from . import views

app_name = "books"
urlpatterns = [
    path("", views.IndexView.as_view(), name="index"),
    path("new", views.new_book, name="new"),
    path("<int:pk>/", views.DetailView.as_view(), name="detail"),
    path("<int:pk>/checkin/", views.checkin_at_location, name="checkin"),
    # path("<int:question_id>/vote/", views.vote, name="vote"),
]
