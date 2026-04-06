from django import forms


class LapsForm(forms.Form):
    laps = forms.CharField(widget=forms.Textarea)

    def clean_laps(self):
        raw = self.cleaned_data["laps"]
        values = []
        for i, line in enumerate(raw.strip().splitlines(), start=1):
            line = line.strip()
            if not line:
                continue
            try:
                seconds = float(line)
            except ValueError:
                raise forms.ValidationError(f"Line {i}: '{line}' is not a number.")
            if seconds <= 0:
                raise forms.ValidationError(f"Line {i}: lap time must be > 0.")
            values.append(int(round(seconds * 1000)))
        if not values:
            raise forms.ValidationError("No lap times provided.")
        return values
