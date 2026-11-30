import zoneinfo
from datetime import datetime
from unittest.mock import MagicMock

from django.contrib.gis.geos import Point
from django.test import TestCase
from django.utils import timezone

from books.geo import calculate_distance, get_town_and_country_str
from books.logic import check_valid_checkin_time

from .models import Book, CheckIn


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

    def test_location_name_str(self):
        mock_location = MagicMock()
        mock_location.raw = {"address": {"city": "Berlin", "country": "Germany"}}
        result = get_town_and_country_str(mock_location)
        self.assertEqual(result, "Berlin, Germany")
        mock_location.raw = {"address": {"town": "Banff", "country": "Canada"}}
        result = get_town_and_country_str(mock_location)
        self.assertEqual(result, "Banff, Canada")
        mock_location.raw = {
            "address": {
                "hamlet": "Torrington",  # GOPHER TOWN!
                "county": "Kneehill County",
                "state": "Alberta",
                "postcode": "T0M 2B0",
                "country": "Canada",
            }
        }
        result = get_town_and_country_str(mock_location)
        self.assertEqual(result, "Torrington, Kneehill County, Canada")


class CheckInTests(TestCase):
    def test_checkin_time_validation(self):
        book = Book.objects.create(codename="TestBook2", title="Test Book 2", author="Author")
        CheckIn.objects.create(book=book, checkin_time="2024-01-01T10:00:00Z", location=Point(13.4050, 52.5200), location_name="Berlin")
        naive_dt1 = datetime(2024, 1, 1, 15, 0, 0)  # Jan 1, 2024 at 3:00 PM (naive)
        tz = zoneinfo.ZoneInfo("UTC")
        d1 = naive_dt1.replace(tzinfo=tz)
        self.assertFalse(check_valid_checkin_time(book, d1))  # same date
        naive_dt2 = datetime(2023, 12, 31, 15, 0, 0)  # Dec 31, 2023 at 3:00 PM (naive)
        d2 = naive_dt2.replace(tzinfo=tz)
        self.assertFalse(check_valid_checkin_time(book, d2))  # earlier than last check
        future_dt = timezone.now() + timezone.timedelta(seconds=10)
        self.assertFalse(check_valid_checkin_time(book, future_dt))  # later than last check but in the future

    def test_location_history_of_book(self):
        book = Book.objects.create(codename="TestBook3", title="Test Book 3", author="Author")
        CheckIn.objects.create(book=book, checkin_time="2024-01-01T10:00:00Z", location=Point(13.4050, 52.5200), location_name="Berlin")
        CheckIn.objects.create(book=book, checkin_time="2024-01-02T10:00:00Z", location=Point(2.3522, 48.8566), location_name="Paris")
        CheckIn.objects.create(book=book, checkin_time="2024-01-03T10:00:00Z", location=Point(13.7372, 51.05), location_name="Dresden")
        history = book.get_location_history()
        print(history)
        expected_history = [
            (13.4050, 52.5200),  # Berlin
            (2.3522, 48.8566),  # Paris
            # (13.7372, 51.05),  # Dresden is not in the list!
        ]
        self.assertEqual(history, expected_history)
