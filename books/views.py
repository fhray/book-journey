from django.views import generic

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
