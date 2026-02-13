from django.contrib.gis.geos import Point
from django.test import TestCase

from books.geo import calculate_distance

from .models import Book, CheckIn


# no two checkins on the same day
# new checkin must be later than last checkin
class GeoTests(TestCase):
    def test_distance(self):
        point1 = Point(13.4050, 52.5200)  # Berlin
        point2 = Point(2.3522, 48.8566)  # Paris
        d = calculate_distance(point1, point2)
        self.assertAlmostEqual(d.km, 879, delta=1)  # Approx
        point3 = Point(13.7372, 51.05)  # Dresden
        d = calculate_distance(point1, point3)
        self.assertAlmostEqual(d.km, 165, delta=1)  # Approx
        point4 = Point(151.21, -33.87)  # Sydney
        d = calculate_distance(point1, point4)
        self.assertAlmostEqual(d.km, 16039, delta=100)

    def test_distance_travelled_by_book(self):
        book = Book.objects.create(codename="TestBook", title="Test Book", author="Author")
        CheckIn.objects.create(book=book, checkin_time="2024-01-01T10:00:00Z", location=Point(13.4050, 52.5200), location_name="Berlin")
        d = book.distance_travelled_km
        self.assertAlmostEqual(d, 0, delta=0)
        CheckIn.objects.create(book=book, checkin_time="2024-01-02T10:00:00Z", location=Point(2.3522, 48.8566), location_name="Paris")
        CheckIn.objects.create(book=book, checkin_time="2024-01-03T10:00:00Z", location=Point(13.7372, 51.05), location_name="Dresden")
        # 879.39 + 852.12 = 1731.51 km
        d = book.distance_travelled_km
        self.assertAlmostEqual(d, 1731.51, delta=5)
