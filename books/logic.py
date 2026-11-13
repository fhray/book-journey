import os
import random

import requests
from django.contrib.gis.geos import Point
from django.utils import timezone

from accounts.models import User

from .models import Book, CheckIn


def create_new_book(title, author, language=None, pub_year=None) -> Book:
    """Create and return a new Book instance."""
    codename = create_random_codename()
    while Book.objects.filter(codename=codename).exists() or len(codename) >= 21:  # make sure to create a unique codename
        codename = create_random_codename()
    if language:
        language = language.lower()
    book = Book(codename=codename, title=title, author=author, language=language, pub_year=pub_year)
    book.save()
    return book


def set_book_owner(book: Book, user) -> None:
    """Set the creator/owner of a book."""
    book.created_by = user
    book.save()


def load_words(path) -> list[str]:
    with open(path) as f:
        return [line.strip() for line in f]


def create_random_codename() -> str:
    """Generate a unique codename for a new Book in CamelCaseFormat."""
    verbs = load_words("resources/codewords/verblist.txt")
    nouns = load_words("resources/codewords/nounlist.txt")
    adjectives = load_words("resources/codewords/adjectivelist.txt")

    patterns = [
        "{adjective1}{adjective2}{noun1}",
        "{verb1}{verb2}{noun1}",
        "{verb1}{adjective2}{noun1}",
        "{adjective1}{verb1}{noun1}",
        "{adjective1}{noun1}{noun2}",
        "{verb1}{noun1}{noun2}",
    ]

    pattern = random.choice(patterns)
    codeword = pattern.format(
        adjective1=random.choice(adjectives).capitalize(),
        adjective2=random.choice(adjectives).capitalize(),
        noun1=random.choice(nouns).capitalize(),
        noun2=random.choice(nouns).capitalize(),
        verb1=random.choice(verbs).capitalize(),
        verb2=random.choice(verbs).capitalize(),
    )
    return codeword


def create_checkin_by_user(
    book: Book, latitude: float, longitude: float, location_name: str, notes: str, time: timezone.datetime, user: User
) -> CheckIn:
    """Create and return a new CheckIn instance."""
    # longitude: x-axis, latitude: y-axis
    location_point = Point(longitude, latitude)
    checkin = CheckIn(book=book, location=location_point, location_name=location_name, notes=notes, checkin_time=time, by_user=user)
    checkin.save()
    return checkin


def create_anonymous_checkin(
    book: Book, latitude: float, longitude: float, location_name: str, notes: str, time: timezone.datetime
) -> CheckIn:
    """Create and return a new CheckIn instance."""
    # longitude: x-axis, latitude: y-axis
    location_point = Point(longitude, latitude)
    checkin = CheckIn(book=book, location=location_point, location_name=location_name, notes=notes, checkin_time=time, by_user=None)
    checkin.save()
    return checkin


def add_reader_to_book(book: Book, user) -> None:
    """Add a user as a reader to a book."""
    book.readers.add(user)
    book.save()
    print("User", user, "added as reader to book", book)
    print("User", user, "is reading ", user.readers.count(), "books now.")


def get_last_known_location_str(book: Book) -> str | None:
    """Get the last known location of a book as a string."""
    latest_checkin = book.checkins.order_by("-checkin_time").first()
    if latest_checkin:
        return latest_checkin.location_name
    else:
        return None


def get_last_checkin_time(book: Book) -> timezone.datetime | None:
    """Get the time of the last check-in of a book."""
    latest_checkin = book.checkins.order_by("-checkin_time").first()
    if latest_checkin:
        return latest_checkin.checkin_time
    else:
        return None


def check_valid_checkin_time(book: Book, new_checkin_time: timezone.datetime) -> bool:
    """Check if the new check-in time is valid (not on the same day as the last check-in and later than the last check-in)."""
    last_checkin_time = get_last_checkin_time(book)
    if last_checkin_time:
        if new_checkin_time.date() == last_checkin_time.date():
            return False
        if new_checkin_time.date() < last_checkin_time.date():
            return False
    now = timezone.now()
    if new_checkin_time > now:
        return False
    return True


def get_latest_locations_dict_for_books(
    books: list[Book], including_book_info: bool = True, sort_by_latest_checkin: bool = False
) -> list[dict[str, str | None]]:
    """Returns a dictionary of books with their current location, sorted. Filters out books that were never checked in!"""
    location_data = []
    books_with_checkins = [book for book in books if book.current_location is not None]
    if sort_by_latest_checkin:
        books_sorted = sorted(books_with_checkins, key=lambda b: b.latest_checkin_date)
    else:
        books_sorted = sorted(books_with_checkins, key=lambda b: b.distance_travelled_km, reverse=True)
    for book in books_sorted:
        if book.current_location is not None:
            book_location = book.current_location.location
            book_location_name = book.current_location.location_name
            location_history = book.get_location_history()
            d = {"lon": book_location.x, "lat": book_location.y, "location_name": book_location_name, "location_history": location_history}
            if including_book_info:
                d["title"] = book.title
                d["author"] = book.author
            location_data.append(d)
    return location_data


def add_isbn_to_book(book: Book) -> str | None:
    """Find the ISBN-10 for a book using the Google Books API."""

    query = f"{book.title} {book.author}"
    api_key = os.getenv("GOOGLE_BOOKS_API_KEY")
    url = f"https://www.googleapis.com/books/v1/volumes?q={query}&key={api_key}"

    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        if "items" in data and len(data["items"]) > 0:
            volume_info = data["items"][0]["volumeInfo"]
            if "industryIdentifiers" in volume_info:
                for identifier in volume_info["industryIdentifiers"]:
                    if identifier["type"] == "ISBN_10":
                        isbn_10 = identifier["identifier"]
                        book.isbn_10 = isbn_10
                        book.save()
                        print(f"Found ISBN-10 for '{book.title}': {isbn_10}")
                        return
    print(f"No ISBN-10 found for {book.author} - '{book.title}'")


def get_most_travelled_books(n: int) -> list[Book]:
    """Get the n most travelled books based on the number of check-ins."""
    all_books = Book.objects.all()
    sorted_by_distance_travelled = sorted(all_books, key=lambda b: b.distance_travelled_km, reverse=True)
    return sorted_by_distance_travelled[:n]
