from django import forms
from django.utils import timezone


class BookForm(forms.Form):
    title = forms.CharField(label="Title", max_length=200)
    author = forms.CharField(label="Author", max_length=200)
    language = forms.CharField(label="Language (optional)", max_length=50, required=False)
    pub_year = forms.IntegerField(label="Year Published (optional)", required=False)


class CheckInForm(forms.Form):
    location_name = forms.CharField(label="Location (Town, Country)", max_length=200)
    notes = forms.CharField(label="Add a note! (optional)", widget=forms.Textarea, required=False)
    checkin_time_now = forms.BooleanField(label="Check in today?", required=False, initial=True)
    years = [year for year in range(timezone.now().year - 20, timezone.now().year + 1)]
    checkin_manual_date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}), label="Set manual check-in date", required=False)

    def __init__(self, *args, **kwargs):
        super(CheckInForm, self).__init__(*args, **kwargs)
        # self.fields["checkin_manual_date"].disabled = True

    def clean(self):
        cleaned_data = super().clean()
        checkin_time_now = cleaned_data.get("checkin_time_now")
        checkin_manual_date = cleaned_data.get("checkin_manual_date")
        notes = cleaned_data.get("notes")

        if not checkin_time_now and not checkin_manual_date:
            raise forms.ValidationError("Please either select 'Check in today?' or provide a manual date.")

        if not checkin_time_now and checkin_manual_date > timezone.now().date():
            raise forms.ValidationError("Manual check-in date cannot be in the future.")

        if len(notes or "") > 1500:
            raise forms.ValidationError("Notes cannot exceed 1500 characters.")

        return cleaned_data


class GetBookForm(forms.Form):
    codename = forms.CharField(label="Simply look it up via the codename that is noted in the book.", max_length=50)
    # step = forms.CharField(widget=forms.HiddenInput(), initial="get_book")


class AnonymousCheckinForm(forms.Form):
    location_name = forms.CharField(label="Location (Town, Country)", max_length=100)
    notes = forms.CharField(
        label="Add a note! Did you enjoy the book? Where did you read it? (optional)", widget=forms.Textarea, required=False
    )
    # step = forms.CharField(widget=forms.HiddenInput(), initial="set_location")
