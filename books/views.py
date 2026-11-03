from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views import generic

from accounts.emails import notify_followers_about_checkin
from books.forms import AnonymousCheckinForm, BookForm, CheckInForm, GetBookForm

from .cover_crawler import get_book_cover_image_url_from_google_books
from .geo import find_location_by_name, get_map_boundaries, get_town_and_country_str
from .logic import (
    add_isbn_to_book,
    add_reader_to_book,
    check_valid_checkin_time,
    create_anonymous_checkin,
    create_checkin_by_user,
    create_new_book,
    get_last_known_location_str,
    get_latest_locations_dict_for_books,
    get_most_travelled_books,
    set_book_owner,
)
from .models import Book


class IndexView(generic.TemplateView):
    template_name = "books/index.html"
    context_object_name = "index_object"  # change how the queryset is referenced in response.context (default: "object_list")

    def get(self, request, *args, **kwargs):
        user = request.user
        if not user.is_authenticated and request.GET:
            form = GetBookForm(request.GET)
            if form.is_valid():
                codename = form.cleaned_data["codename"]
                try:
                    book = Book.objects.get(codename=codename)
                    latest_checkin = book.checkins.order_by("-checkin_time").first()
                    request.session["checkin_book_id"] = book.id  # to retrieve the book in the next step
                    checkin_form = AnonymousCheckinForm()
                    return render(
                        request,
                        "books/anonymous_checkin.html",
                        {"book": book, "latest_checkin": latest_checkin, "form": checkin_form},
                    )
                except Book.DoesNotExist:
                    error_msg = f"Sorry, no book with codename '{codename}' was found."
                    messages.error(request, error_msg)
                    return render(request, "books/index.html", {"form": form, "error": error_msg, "logged_in": user.is_authenticated})
            return render(request, "books/index.html", {"form": form, "logged_in": user.is_authenticated})
        context = self.get_context_data(**kwargs)
        return render(request, "books/index.html", context)

    def post(self, request, *args, **kwargs):
        user = request.user
        form = AnonymousCheckinForm(request.POST)
        if form.is_valid():
            book_id = request.session.get("checkin_book_id")
            if not book_id:
                return redirect("/books/anonymous_checkin")  # session expired
            book = Book.objects.get(id=book_id)
            if request.POST.get("confirmed_location_name"):  # user confirmed location, create checkin
                confirmed_name = request.POST.get("confirmed_location_name")
                confirmed_latitude = float(request.POST.get("confirmed_lat"))
                confirmed_longitude = float(request.POST.get("confirmed_lon"))
                print("User confirmed location:", confirmed_name)
                checkin_time = timezone.now()
                notes = form.cleaned_data.get("notes") if form.cleaned_data.get("notes") else None
                _ = create_anonymous_checkin(book, confirmed_latitude, confirmed_longitude, confirmed_name, notes, checkin_time)
                messages.success(request, "Check-in created successfully! Thanks for updating this book's location.")
                return redirect("/books/")
            # get location from user input
            location_name = form.cleaned_data["location_name"]
            location = find_location_by_name(location_name)
            if not location:
                error_msg = f"Sorry, I could not find any matching location: {location_name}. Try again?"
                messages.error(request, error_msg)
                return render(request, "books/anonymous_checkin.html", {"form": form, "error": error_msg})
            pending_location_name = get_town_and_country_str(location)
            return render(
                request,
                "books/anonymous_checkin.html",
                {
                    "form": form,
                    "book": book,
                    "pending_location_name": pending_location_name,  # triggers modal in template
                    "pending_latitude": location.latitude,
                    "pending_longitude": location.longitude,
                    "logged_in": user.is_authenticated,
                },
            )
        return render(request, "books/anonymous_checkin.html", {"form": form, "logged_in": user.is_authenticated})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context["logged_in"] = self.request.user.is_authenticated
        if user.is_authenticated:
            if user.is_superuser:
                context["msg"] = "You are viewing all books as a superuser."
                books = Book.objects.all()
            else:
                books = Book.objects.filter(Q(created_by=user) | Q(readers=user)).distinct()
            context["locations"] = get_latest_locations_dict_for_books(books)
            context["books"] = books
        else:
            form = GetBookForm()
            context["form"] = form
            context["most_travelled_books"] = get_most_travelled_books(3)
        return context


class DetailView(generic.DetailView, LoginRequiredMixin):
    model = Book
    template_name = "books/detail.html"
    context_object_name = "book"
    slug_field = "codename"
    slug_url_kwarg = "codename"

    def get_queryset(self):
        user = self.request.user
        if user.is_anonymous:
            return Book.objects.none()
        if user.is_superuser:
            return Book.objects.all()
        return Book.objects.filter(Q(created_by=user) | Q(readers=user)).distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        book = self.get_object()
        user = self.request.user
        all_checkins = book.checkins.all()
        context["map_boundaries"] = {"min_lon": -180, "min_lat": -90, "max_lon": 180, "max_lat": 90}
        context["location_data"] = []
        if all_checkins:
            all_checkins = sorted(all_checkins, key=lambda c: c.checkin_time)
            min_bound, max_bound = get_map_boundaries([checkin.location for checkin in all_checkins if checkin.location is not None])
            context["map_boundaries"] = {"min_lon": min_bound.x, "min_lat": min_bound.y, "max_lon": max_bound.x, "max_lat": max_bound.y}
            location_data = [
                {
                    "lon": checkin.location.x,
                    "lat": checkin.location.y,
                    "name": checkin.location_name,
                    "date": checkin.checkin_time.date().strftime("%d %B %Y"),
                }
                for checkin in all_checkins
            ]
            context["location_data"] = location_data
        context["is_owner"] = book.user_is_owner(user)
        context["is_reader"] = book.user_is_reader(user)
        context["owner"] = book.get_owner_username() or "Unknown"
        context["owner_flag_path"] = book.get_owner_country_flag() or ""
        context["checkins_reversed"] = book.checkins.order_by("-checkin_time")
        context["book_cover_url"] = get_book_cover_image_url_from_google_books(book.isbn_10) if book.isbn_10 else ""
        context["col_card_class"] = (
            "col-sm-5" if context["book_cover_url"] else "col-sm-6"
        )  # size of other cards depends on if we have a book cover to show
        return context


def new_book(request):
    # if this is a POST request we need to process the form data
    user = request.user
    if user.is_anonymous:
        return redirect("books/please_login.html")
    if request.method == "POST":
        # create a form instance and populate it with data from the request:
        form = BookForm(request.POST)
        if form.is_valid():
            title = form.cleaned_data["title"]
            author = form.cleaned_data["author"]
            language = form.cleaned_data.get("language") if form.cleaned_data.get("language") else None
            pub_year = form.cleaned_data.get("pub_year") if form.cleaned_data.get("pub_year") else None
            new_book = create_new_book(title=title, author=author, language=language, pub_year=pub_year)
            set_book_owner(new_book, user)
            add_isbn_to_book(new_book)
            messages.success(request, f"Book '{new_book.title}' created successfully!")
            return redirect("/books/" + str(new_book.codename) + "/checkin")  # Redirect to check-in after successful POST

    # if a GET (or any other method) we'll create a blank form
    else:
        form = BookForm()
    return render(request, "books/new.html", {"form": form})


def checkin_get_book(request):
    user = request.user
    if user.is_anonymous:
        return redirect("books/please_login.html")
    if request.method == "POST":
        form = GetBookForm(request.POST)
        if form.is_valid():
            codename = form.cleaned_data["codename"]
            try:
                book = Book.objects.get(codename=codename)
                return redirect(f"/books/{book.codename}/checkin")
            except Book.DoesNotExist:
                error_msg = f"Sorry, no book with codename '{codename}' was found."
                return render(request, "books/checkin_get_book.html", {"form": form, "error": error_msg})
    else:
        form = GetBookForm()
    return render(request, "books/checkin_get_book.html", {"form": form})


class CheckinDetailsView(generic.TemplateView):
    template_name = "books/checkin_details.html"

    def get(self, request, *args, **kwargs):
        user = request.user
        if not user.is_authenticated:
            return redirect("books/please_login.html")
        if request.GET:
            form = CheckInForm(request.GET)
        else:
            form = CheckInForm()
        codename = kwargs["codename"]
        book = Book.objects.get(codename=codename)
        latest_checkin = book.checkins.order_by("-checkin_time").first()
        return render(
            request,
            "books/checkin_details.html",
            {"book": book, "latest_checkin": latest_checkin, "error": None, "form": form},
        )

    # def checkin_at_location(request, codename: str):
    def post(self, request, *args, **kwargs):
        """Creates a new check-in for a given book. This will also add the user as a reader to the book."""
        codename = kwargs["codename"]
        book = Book.objects.get(codename=codename)
        latest_checkin = book.checkins.order_by("-checkin_time").first()

        # create a form instance and populate it with data from the request:
        form = CheckInForm(request.POST)
        user = request.user
        if form.is_valid():
            if request.POST.get("confirmed_location_name"):  # user confirmed location, create checkin
                confirmed_name = request.POST.get("confirmed_location_name")
                confirmed_latitude = float(request.POST.get("confirmed_lat"))
                confirmed_longitude = float(request.POST.get("confirmed_lon"))
                checkin_time = timezone.now()
                if not form.cleaned_data.get("checkin_time_now"):
                    manual_date = form.cleaned_data.get("checkin_manual_date")
                    if manual_date:
                        checkin_time = timezone.make_aware(
                            timezone.datetime(
                                year=manual_date.year,
                                month=manual_date.month,
                                day=manual_date.day,
                                hour=12,
                                minute=0,
                                second=0,
                            )
                        )
                if not check_valid_checkin_time(book, checkin_time):
                    error_msg = "Invalid check-in time. (No two checkins on the same day and new checkin must be later than the last one.)"
                    messages.error(request, error_msg)
                    return render(
                        request,
                        "books/checkin_details.html",
                        {"book": book, "latest_location": latest_checkin, "error": error_msg, "form": form},
                    )
                notes = form.cleaned_data.get("notes") if form.cleaned_data.get("notes") else None
                checkin = create_checkin_by_user(book, confirmed_latitude, confirmed_longitude, confirmed_name, notes, checkin_time, user)
                print(f"Check-in created: {checkin}")
                if not book.user_is_reader_or_owner(user):
                    add_reader_to_book(book, user)
                messages.success(request, "Check-in created successfully! Thanks for updating this book's location.")
                notify_followers_about_checkin(book)
                return redirect(f"/books/{book.codename}/")
            # get location from user input
            location_name = form.cleaned_data["location_name"]
            pending_location = find_location_by_name(location_name)
            if not pending_location:
                error_msg = f"Sorry, we could not find any matching location: {location_name}. Try again?"
                messages.error(request, error_msg)
                return render(
                    request,
                    "books/checkin_details.html",
                    {"book": book, "latest_location": latest_checkin, "error": error_msg, "form": form},
                )
            pending_location_name = get_town_and_country_str(pending_location)
            return render(
                request,
                "books/checkin_details.html",
                {
                    "form": form,
                    "book": book,
                    "pending_location_name": pending_location_name,  # triggers modal in template
                    "pending_latitude": pending_location.latitude,
                    "pending_longitude": pending_location.longitude,
                },
            )
        return render(
            request,
            "books/checkin_details.html",
            {"book": book, "latest_location": latest_checkin, "error": form.errors, "form": form},
        )


def follow(request):
    user = request.user
    if user.is_anonymous:
        return redirect("books/please_login.html")
    if request.method == "POST":
        form = GetBookForm(request.POST)
        if form.is_valid():
            codename = form.cleaned_data["codename"]
            try:
                book = Book.objects.get(codename=codename)
                add_reader_to_book(book, user)
                return redirect(f"/books/{book.id}/")
            except Book.DoesNotExist:
                error_msg = f"Sorry, no book with codename '{codename}' was found."
                messages.error(request, error_msg)
                return render(request, "books/follow.html", {"form": form, "error": error_msg})
    else:
        form = GetBookForm()
    return render(request, "books/follow.html", {"form": form})


def anonymous_checkin(request):
    if request.method == "POST":
        step = request.POST.get("step")
        if step == "get_book":
            form = GetBookForm(request.POST)
            if form.is_valid():
                codename = form.cleaned_data["codename"]
                try:
                    book = Book.objects.get(codename=codename)
                    last_locations_str = get_last_known_location_str(book)
                    request.session["checkin_book_id"] = book.id
                    print("Found book for anonymous check-in:", book)
                    form = AnonymousCheckinForm()
                    return render(
                        request, "books/anonymous_checkin.html", {"form": form, "book": book, "last_locations_str": last_locations_str}
                    )
                except Book.DoesNotExist:
                    error_msg = f"Sorry, no book with codename '{codename}' was found."
                    print("Anonymous check-in: book not found for codename:", codename)
                    return render(request, "books/anonymous_checkin.html", {"form": form, "error_msg": error_msg})
        elif step == "set_location":
            form = AnonymousCheckinForm(request.POST)
            if form.is_valid():
                book_id = request.session.get("checkin_book_id")
                if not book_id:
                    return redirect("/books/anonymous_checkin")  # session expired
                book = Book.objects.get(id=book_id)

                location_name = form.cleaned_data["location_name"]
                print("Anonymous check-in: looking for location:", location_name, "(User input)")
                location = find_location_by_name(location_name)
                if not location:
                    error_msg = f"Sorry, I could not find any matching location: {location_name}. Try again?"
                    messages.success(request, error_msg)
                    return render(request, "books/anonymous_checkin.html", {"form": form, "error": error_msg})

                checkin_time = timezone.now()
                notes = form.cleaned_data.get("notes") if form.cleaned_data.get("notes") else None
                checkin = create_checkin_by_user(book, location, notes=notes, time=checkin_time, user=None)
                print(f"Anonymous check-in created: {checkin}")
                messages.success(request, "Check-in created successfully! Thanks for updating the book's location.")
                notify_followers_about_checkin(book)
                return render(request, "books/anonymous_checkin.html", {"success": True})

    else:
        form = GetBookForm()
    return render(request, "books/anonymous_checkin.html", {"form": form})


def unfollow(request, codename):
    user = request.user
    if user.is_anonymous:
        return redirect("books/please_login.html")
    try:
        book = Book.objects.get(codename=codename)
    except Book.DoesNotExist:
        return redirect("/books/")

    if request.method == "POST":
        if book.user_is_reader(user):
            book.remove_reader(user)
            print(f"User {user.username} unfollowed book {book.title} (ID: {book.id})")
        return redirect("/books/")  # Redirect to index after unfollowing

    return redirect(f"books/{codename}")


def delete_book(request, pk):
    user = request.user
    if user.is_anonymous:
        return redirect("books/please_login.html")
    try:
        book = Book.objects.get(pk=pk)
    except Book.DoesNotExist:
        return redirect("/books/")

    if request.method == "POST":
        if book.user_is_owner(user) or user.is_superuser:
            book.remove_owner()
            print(f"User {user.username} removed themselves as owner of book {book.codename}")
            if book.delete():
                print(f"Book {book.title} (ID: {book.id}) deleted by user {user.username}")
            else:
                print(f"Book {book.title} (ID: {book.id}) could not be deleted because it has readers.")
        messages.INFO(request, f"Book '{book.title}' deleted!")
        return redirect("/books/")  # Redirect to index after deletion

    return redirect("books/")


def view_all_books(request):
    all_books = Book.objects.all()
    focused = request.GET.get("focused")  # to focus a specific book in the view (centered and popup active)
    user = request.user
    context_data = {}
    if focused:
        try:
            focused = int(focused)
            if focused < 1 or focused > len(all_books):
                raise ValueError("Rank out of bounds")
        except ValueError:
            focused = ""
        context_data["books"] = get_latest_locations_dict_for_books(all_books, including_book_info=True, sort_by_latest_checkin=False)
    else:
        context_data["books"] = get_latest_locations_dict_for_books(all_books, including_book_info=True, sort_by_latest_checkin=True)
    context_data["focused"] = focused
    most_travelled_books = []
    if user.is_authenticated:
        most_travelled_books = get_most_travelled_books(3)
    return render(
        request,
        "books/view_all_books.html",
        {
            "context_data": context_data,
            "most_travelled_books": most_travelled_books,
            "logged_in": user.is_authenticated,
        },
    )


def about(request):
    return render(request, "books/about.html")
