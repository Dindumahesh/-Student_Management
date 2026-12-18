
from django import forms
from django.contrib.auth import get_user_model
import re

User = get_user_model()


class RegistrationForm(forms.Form):

    username = forms.CharField(
        max_length=150,
        label="Username"
    )

    email = forms.EmailField(
        label="Email"
    )

    password1 = forms.CharField(
        min_length=8,
        widget=forms.PasswordInput,
        label="Password"
    )

    password2 = forms.CharField(
        min_length=8,
        widget=forms.PasswordInput,
        label="Confirm Password"
    )

    def clean_username(self):
        username = self.cleaned_data["username"].strip()

        if not re.fullmatch(r"[A-Za-z0-9]+", username):
            raise forms.ValidationError(
                "Username lo letters and numbers matrame use cheyyali."
            )

        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("Username already exists.")

        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Email already registered.")

        return email

    def clean(self):
        cleaned_data = super().clean()

        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 and password2:
            if password1 != password2:
                self.add_error("password2", "Passwords do not match.")

            if len(password1) < 8:
                self.add_error("password1", "Password minimum 8 characters undali.")

        return cleaned_data

    def save(self):
        user = User(
            username=self.cleaned_data["username"],
            email=self.cleaned_data["email"]
        )

        user.set_password(self.cleaned_data["password1"])
        user.is_active = True
        user.save()

        return user
