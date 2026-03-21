from django.urls import path

from . import views

app_name = "books"
urlpatterns = [
    path("", views.IndexView.as_view(), name="index"),
    path("new", views.new_book, name="new"),
    path("checkin", views.checkin_get_book, name="checkin_get_book"),
    path("<int:pk>/", views.DetailView.as_view(), name="detail"),
    path("<slug:codename>/", views.DetailView.as_view(), name="detail"),
    path("<slug:codename>/checkin/", views.CheckinDetailsView.as_view(), name="checkin"),
    path("<slug:codename>/unfollow/", views.unfollow, name="unfollow"),
    path("<slug:codename>/delete/", views.delete_book, name="delete"),
    path("follow", views.follow, name="follow"),
    path("anonymous_checkin", views.anonymous_checkin, name="anonymous_checkin"),
    path("view_all", views.view_all_books, name="view_all_books"),
    path("about", views.about, name="about"),
]
