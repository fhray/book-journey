from django.contrib.gis.geos import Point
from django.test import TestCase

from books.geo import calculate_distance


# no two checkins on the same day
# new checkin must be later than last checkin
class GeoTests(TestCase):
    def test_distance(self):
        point1 = Point(52.5200, 13.4050)  # Berlin
        point2 = Point(48.8566, 2.3522)  # Paris
        d = calculate_distance(point1, point2)
        self.assertAlmostEqual(d.km, 879, delta=1)  # Approx
        point3 = Point(51.05, 13.7372)  # Dresden
        d = calculate_distance(point1, point3)
        self.assertAlmostEqual(d.km, 165, delta=1)  # Approx
        point4 = Point(-33.87, 151.21)  # Sydney
        d = calculate_distance(point1, point4)
        self.assertAlmostEqual(d.km, 16039, delta=100)
