from django import forms
from django.contrib.auth.models import User
from .models import UserProfile


class RegistrationForm(forms.ModelForm):

    password = forms.CharField(
        widget=forms.PasswordInput
    )

    role = forms.ChoiceField(
        choices=UserProfile.ROLE_CHOICES
    )

    date_of_birth = forms.DateField(
        widget=forms.DateInput(
            attrs={"type": "date"}
        )
    )

    gender = forms.ChoiceField(
        choices=[
            ("MALE", "Male"),
            ("FEMALE", "Female"),
            ("OTHER", "Other"),
        ]
    )

    phone = forms.CharField(
        max_length=10,
        widget=forms.TextInput(
            attrs={
                "type": "tel",
                "inputmode": "numeric",
                "pattern": "[0-9]*"
            }
        )
    )

    address = forms.CharField(
        widget=forms.Textarea
    )

    emergency_contact = forms.CharField(
        max_length=100
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password",
            "role",
            "date_of_birth",
            "gender",
            "phone",
            "address",
            "emergency_contact",
        ]

    def save(self, commit=True):

        user = super().save(commit=False)

        user.set_password(
            self.cleaned_data["password"]
        )

        if commit:

            user.save()

            UserProfile.objects.create(
                user=user,
                role=self.cleaned_data["role"]
            )

        return user

    def clean_phone(self):
        phone = self.cleaned_data["phone"]

        if not phone.isdigit():
            raise forms.ValidationError(
            "Phone number must contain only numbers."
            )

        if len(phone) != 10:
            raise forms.ValidationError(
                "Phone number must be exactly 10 digits."
            )

        return phone
    def clean_date_of_birth(self):
        dob = self.cleaned_data["date_of_birth"]

        from django.utils import timezone

        if dob > timezone.localdate():
            raise forms.ValidationError(
                "Date of birth cannot be in the future."
            )

        return dob