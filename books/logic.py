import random

from django.contrib.gis.geos import Point
from django.utils import timezone
from geopy import Location

from .models import Book, CheckIn


def create_new_book(title, author, language=None, pub_year=None) -> Book:
    """Create and return a new Book instance."""
    codename = create_random_codename()
    while Book.objects.filter(codename=codename).exists() or len(codename) >= 22:  # make sure to create a unique codename
        codename = create_random_codename()
    if language:
        language = language.lower()
    book = Book(codename=codename, title=title, author=author, language=language, pub_year=pub_year)
    book.save()
    return book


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


def create_new_checkin(book: Book, location: Location, notes: str, time: timezone.datetime) -> CheckIn:
    """Create and return a new CheckIn instance."""

    location_point = Point(location.longitude, location.latitude)  # Note: Point takes (longitude, latitude)
    checkin = CheckIn(book=book, location=location_point, location_name=location.address, notes=notes, checkin_time=time)
    checkin.save()
    return checkin
