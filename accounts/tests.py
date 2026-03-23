from django.test import TestCase

from accounts.forms import CustomUserCreationForm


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
