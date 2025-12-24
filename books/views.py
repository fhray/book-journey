from django.shortcuts import redirect, render
from django.utils import timezone
from django.views import generic

from books.forms import BookForm, CheckInForm

from .geo import find_location_by_name
from .logic import create_new_book, create_new_checkin
from .models import Book


class IndexView(generic.ListView):
    template_name = "books/index.html"
    context_object_name = "all_books_list"  # change how the queryset is referenced in response.context (default: "object_list")

    def get_queryset(self):
        return Book.objects.all()


class DetailView(generic.DetailView):
    model = Book
    template_name = "books/detail.html"
    context_object_name = "book"


def new_book(request):
    # if this is a POST request we need to process the form data
    if request.method == "POST":
        # create a form instance and populate it with data from the request:
        form = BookForm(request.POST)
        if form.is_valid():
            title = form.cleaned_data["title"]
            author = form.cleaned_data["author"]
            language = form.cleaned_data.get("language") if form.cleaned_data.get("language") else None
            pub_year = form.cleaned_data.get("pub_year") if form.cleaned_data.get("pub_year") else None
            new_book = create_new_book(title=title, author=author, language=language, pub_year=pub_year)
            return redirect("/books/" + str(new_book.id) + "/checkin")  # Redirect to check-in after successful POST

    # if a GET (or any other method) we'll create a blank form
    else:
        form = BookForm()
    return render(request, "books/new.html", {"form": form})


def checkin_at_location(request, pk):
    # Placeholder for check-in at location view
    book = Book.objects.get(pk=pk)
    latest_checkin = book.checkins.order_by("-checkin_time").first()

    if request.method == "POST":
        # create a form instance and populate it with data from the request:
        form = CheckInForm(request.POST)
        if form.is_valid():
            location_name = form.cleaned_data["location_name"]
            location = find_location_by_name(location_name)
            if not location:
                error_msg = f"Sorry, I could not find location: {location_name}. Try again?"
                return render(
                    request,
                    "books/checkin.html",
                    {"book": book, "latest_location": latest_checkin, "error": error_msg, "form": form},
                )
            notes = form.cleaned_data.get("notes") if form.cleaned_data.get("notes") else None
            checkin_time = timezone.now()
            if not form.cleaned_data.get("checkin_time_now"):
                manual_date = form.cleaned_data.get("checkin_manual_date")
                if manual_date:
                    checkin_time = timezone.make_aware(
                        timezone.datetime(
                            year=manual_date.year,
                            month=manual_date.month,
                            day=manual_date.day,
                            hour=12,  # set to noon to avoid timezone issues
                            minute=0,
                            second=0,
                        )
                    )
            checkin = create_new_checkin(book, location, notes, checkin_time)
            print(f"Check-in created: {checkin}")
            return redirect(f"/books/{book.id}")  # Redirect after successful POST

    # if a GET (or any other method) we'll create a blank form
    else:
        form = CheckInForm()
    return render(
        request,
        "books/checkin.html",
        {"book": book, "latest_location": latest_checkin, "error": None, "form": form},
    )
