from datetime import date
from django import forms
from .models import Booking


class BookingForm(forms.ModelForm):
    waiver_override = forms.BooleanField(required=False)

    class Meta:
        model = Booking
        fields = ["driver", "amount"]

    def __init__(self, *args, slot=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.slot = slot

    def clean(self):
        cleaned = super().clean()
        if self.slot is None:
            raise forms.ValidationError("Slot is required.")
        if self.slot.date < date.today():
            raise forms.ValidationError("Cannot book past slots.")
        if self.slot.bookings.count() >= self.slot.capacity:
            raise forms.ValidationError("Slot at capacity (full).")
        driver = cleaned.get("driver")
        if driver and not driver.waiver_signed and not cleaned.get("waiver_override"):
            raise forms.ValidationError("Driver has no valid waiver; check override to proceed.")
        return cleaned

    def save(self, commit=True):
        self.instance.slot = self.slot
        return super().save(commit)
