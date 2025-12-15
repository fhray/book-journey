from django.shortcuts import redirect, render
from django.views import generic

from books.forms import BookForm

from .models import Book


class IndexView(generic.ListView):
    template_name = "books/index.html"
    context_object_name = "all_books_list"  # change how the queryset is referenced in response.context (default: "object_list")

    def get_queryset(self):
        return Book.objects.all()


class DetailView(generic.DetailView):
    model = Book
    template_name = "books/detail.html"
    ontext_object_name = "book"


class NewView(generic.CreateView):
    model = Book
    template_name = "books/new.html"
    fields = ["codename", "title", "author", "language", "pub_year"]
    success_url = "/"  # Redirect to index after successful creation


def new_book(request):
    # if this is a POST request we need to process the form data
    if request.method == "POST":
        # create a form instance and populate it with data from the request:
        form = BookForm(request.POST)
        if form.is_valid():
            print(form.cleaned_data["title"])  # You can access data here
            return redirect("/books/")  # Redirect after successful POST

    # if a GET (or any other method) we'll create a blank form
    else:
        form = BookForm()
    return render(request, "books/new.html", {"form": form})
