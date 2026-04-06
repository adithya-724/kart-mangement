from django import forms

from .models import Driver


class DriverForm(forms.ModelForm):
    class Meta:
        model = Driver
        fields = [
            "name",
            "phone",
            "email",
            "date_of_birth",
            "waiver_signed",
            "waiver_signed_date",
            "waiver_version",
            "notes",
        ]
