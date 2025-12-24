from django import forms


class BookForm(forms.Form):
    title = forms.CharField(label="Title", max_length=200)
    author = forms.CharField(label="Author", max_length=200)
    language = forms.CharField(label="Language (optional)", max_length=50, required=False)
    pub_year = forms.IntegerField(label="Year Published (optional)", required=False)


class CheckInForm(forms.Form):
    location_name = forms.CharField(label="Location (Town, Country)", max_length=200)
    notes = forms.CharField(label="Add a note! (optional)", widget=forms.Textarea, required=False)
