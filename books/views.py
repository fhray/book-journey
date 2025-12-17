from django.shortcuts import redirect, render
from django.views import generic

from books.forms import BookForm

from .logic import create_new_book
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
            create_new_book(title=title, author=author, language=language, pub_year=pub_year)
            return redirect("/books/")  # Redirect after successful POST

    # if a GET (or any other method) we'll create a blank form
    else:
        form = BookForm()
    return render(request, "books/new.html", {"form": form})
