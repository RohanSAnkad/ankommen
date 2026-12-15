from django import forms

from .models import Profile


class DateInput(forms.DateInput):
    input_type = "date"


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = [
            "arrival_date",
            "move_in_date",
            "citizenship",
            "purpose",
            "visa_expiry",
            "has_blocked_account",
            "has_foreign_licence",
        ]
        widgets = {
            "arrival_date": DateInput(format="%Y-%m-%d"),
            "move_in_date": DateInput(format="%Y-%m-%d"),
            "visa_expiry": DateInput(format="%Y-%m-%d"),
            "citizenship": forms.RadioSelect(attrs={"class": "form-check-input"}),
            "purpose": forms.RadioSelect(attrs={"class": "form-check-input"}),
        }
        labels = {
            "arrival_date": "Arrival in Berlin",
            "move_in_date": "Move-in date of your flat",
            "citizenship": "Citizenship",
            "purpose": "Main reason for your stay",
            "visa_expiry": "Visa valid until",
            "has_blocked_account": "I have a blocked account (Sperrkonto)",
            "has_foreign_licence": "I have a non-EU driving licence and want to drive in Germany",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Radio buttons need no empty "---------" choice: both questions are required.
        self.fields["citizenship"].choices = Profile.Citizenship.choices
        self.fields["purpose"].choices = Profile.Purpose.choices
