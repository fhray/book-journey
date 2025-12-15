# myapp/forms.py
from django import forms


class BookForm(forms.Form):
    title = forms.CharField(label="Title", max_length=200)
    author = forms.CharField(label="Author", max_length=200)
    language = forms.CharField(label="Language", max_length=50, required=False)
    pub_year = forms.IntegerField(label="Year Published", required=False)
