from django.urls import path

from . import views

app_name = "books"
urlpatterns = [
    path("", views.IndexView.as_view(), name="index"),
    path("new", views.new_book, name="new"),
    path("checkin", views.checkin_get_book, name="checkin_get_book"),
    path("<int:pk>/", views.DetailView.as_view(), name="detail"),
    path("<int:pk>/checkin/", views.checkin_at_location, name="checkin"),
    path("<int:pk>/unfollow/", views.unfollow, name="unfollow"),
    path("<int:pk>/delete/", views.delete_book, name="delete"),
    path("follow", views.follow, name="follow"),
    path("anonymous_checkin", views.anonymous_checkin, name="anonymous_checkin"),
    path("view_all", views.view_all_books, name="view_all_books"),
]
