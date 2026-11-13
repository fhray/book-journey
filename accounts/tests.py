from django.contrib.gis.geos import Point
from django.test import TestCase

from accounts.emails import EmailService
from accounts.forms import CustomUserCreationForm
from books.logic import add_reader_to_book
from books.models import Book, CheckIn

from .models import User


class UserModelTests(TestCase):
    def test_bad_words_username(self):
        bad_names = ["fuck", "+gt_12.1-1*fuck#zzzz#yyyy", "__kkk__", "#fuk"]
        for bad_name in bad_names:
            form_data = {
                "username": bad_name,
            }
            form = CustomUserCreationForm(data=form_data)
            self.assertFalse(form.is_valid())
            self.assertIn("username", form.errors)
        good_names = ["_unproblematic", "+my_name", "abc5555"]
        for good_name in good_names:
            form_data = {
                "username": good_name,
            }
            form = CustomUserCreationForm(data=form_data)
            self.assertNotIn("username", form.errors)

    def test_illegal_chars_username(self):
        illegal_names = ["user name", "user,name", "user:name", "user'name", 'user"name']
        for illegal_name in illegal_names:
            form_data = {
                "username": illegal_name,
            }
            form = CustomUserCreationForm(data=form_data)
            self.assertFalse(form.is_valid())
            self.assertIn("username", form.errors)

    def test_double_users(self):
        user = User.objects.create_user(username="testuser", password="bcz5e$wsw", email="testuser@example.com")
        self.assertIsNotNone(user)
        form_data = {
            "username": "testuser",
            "email": "testuserr@example.com",
            "password1": "testpDVd123+",
            "password2": "testpDVd123+",
        }
        form = CustomUserCreationForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn("username", form.errors)

    def test_double_email(self):
        user = User.objects.create_user(username="testuser", password="bcz5e$wsw", email="testuser@example.com")
        self.assertIsNotNone(user)
        form_data = {
            "username": "testuser-2",
            "email": "testuser@example.com",
            "password1": "testpDVd123+",
            "password2": "testpDVd123+",
        }
        form = CustomUserCreationForm(data=form_data)
        self.assertFalse(form.is_valid())
        print(form.errors)
        self.assertIn("email", form.errors)


class UserPropertyTests(TestCase):
    def test_my_books_distance(self):
        user = User.objects.create_user(username="testuser2", password="bcz5e$wsw", email="testuser2@example.com")
        book1 = Book.objects.create(codename="Book1", title="Book 1", author="Author 1", created_by=user)
        book2 = Book.objects.create(codename="Book2", title="Book 2", author="Author 2", created_by=user)
        CheckIn.objects.create(book=book1, checkin_time="2024-01-01T10:00:00Z", location=Point(13.4050, 52.5200), location_name="Berlin")
        CheckIn.objects.create(book=book2, checkin_time="2024-01-01T10:00:00Z", location=Point(13.4050, 52.5200), location_name="Berlin")
        self.assertEqual(user.distance_travelled_by_my_books_km, 0.0)
        CheckIn.objects.create(book=book1, checkin_time="2024-01-15T10:00:00Z", location=Point(2.3522, 48.8566), location_name="Paris")
        CheckIn.objects.create(book=book2, checkin_time="2024-01-15T10:00:00Z", location=Point(13.7372, 51.05), location_name="Dresden")
        self.assertAlmostEqual(user.distance_travelled_by_my_books_km, 165 + 879, delta=5)
        user3 = User.objects.create_user(username="testuser3", password="bcz5e$wsw", email="bla")  # unrelated user
        book3 = Book.objects.create(codename="Book3", title="Book 3", author="Author 3", created_by=user3)
        add_reader_to_book(book3, user)
        CheckIn.objects.create(book=book3, checkin_time="2024-01-01T10:00:00Z", location=Point(13.4050, 52.5200), location_name="Berlin")
        CheckIn.objects.create(book=book3, checkin_time="2024-01-15T10:00:00Z", location=Point(2.3522, 48.8566), location_name="Paris")
        self.assertAlmostEqual(user.distance_travelled_by_my_books_km, 165 + 879, delta=5)  # still the same distance

    def test_books_i_read_distance(self):
        user = User.objects.create_user(username="testuser2", password="bcz5e$wsw", email="testuser2@example.com")
        book1 = Book.objects.create(codename="Book1", title="Book 1", author="Author 1", created_by=user)
        book2 = Book.objects.create(codename="Book2", title="Book 2", author="Author 2", created_by=user)
        CheckIn.objects.create(book=book1, checkin_time="2024-01-01T10:00:00Z", location=Point(13.4050, 52.5200), location_name="Berlin")
        CheckIn.objects.create(book=book2, checkin_time="2024-01-01T10:00:00Z", location=Point(13.4050, 52.5200), location_name="Berlin")
        CheckIn.objects.create(book=book1, checkin_time="2024-01-15T10:00:00Z", location=Point(2.3522, 48.8566), location_name="Paris")
        CheckIn.objects.create(book=book2, checkin_time="2024-01-15T10:00:00Z", location=Point(13.7372, 51.05), location_name="Dresden")
        user3 = User.objects.create_user(username="testuser3", password="bcz5e$wsw", email="bla")  # unrelated user
        book3 = Book.objects.create(codename="Book3", title="Book 3", author="Author 3", created_by=user3)
        add_reader_to_book(book3, user)
        CheckIn.objects.create(book=book3, checkin_time="2024-01-01T10:00:00Z", location=Point(13.4050, 52.5200), location_name="Berlin")
        CheckIn.objects.create(book=book3, checkin_time="2024-01-15T10:00:00Z", location=Point(2.3522, 48.8566), location_name="Paris")
        self.assertAlmostEqual(user.distance_travelled_by_books_i_read, 879, delta=1)  # only the distance of book3


class EmailTests(TestCase):
    def test_get_recipients(self):
        user1 = User.objects.create_user(username="user1", password="bcz5e$wsw", email="user1@example.com")
        user2 = User.objects.create_user(username="user2", password="bcz5e$wsw", email="user2@example.com")
        user3 = User.objects.create_user(username="user3", password="bcz5e$wsw", email="user3@example.com")
        book = Book.objects.create(codename="Book1", title="Book 1", author="Author 1", created_by=user1)
        email_service = EmailService(book.id)
        recipients = email_service.get_recipients(user1)  # check-in by owner, should not receive email
        self.assertNotIn(user1, recipients)
        self.assertNotIn(user2, recipients)
        add_reader_to_book(book, user2)
        recipients = email_service.get_recipients(None)  # anonymous checkin
        self.assertIn(user1, recipients)
        self.assertIn(user2, recipients)
        add_reader_to_book(book, user3)
        recipients = email_service.get_recipients(user2)  # check-in by user2
        self.assertIn(user1, recipients)
        self.assertNotIn(user2, recipients)
        self.assertIn(user3, recipients)
