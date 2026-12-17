from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Profile

INPUT = {"class": "form-input"}


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=40, required=True,
                                 widget=forms.TextInput(attrs={**INPUT, "placeholder": "Your name"}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={**INPUT, "placeholder": "you@email.com"}))

    class Meta:
        model = User
        fields = ["username", "first_name", "email", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update({**INPUT, "placeholder": "Choose a username"})
        self.fields["password1"].widget.attrs.update({**INPUT, "placeholder": "Create a password"})
        self.fields["password2"].widget.attrs.update({**INPUT, "placeholder": "Repeat the password"})

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update({**INPUT, "placeholder": "Username"})
        self.fields["password"].widget.attrs.update({**INPUT, "placeholder": "Password"})


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=40, required=False, widget=forms.TextInput(attrs=INPUT))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs=INPUT))

    class Meta:
        model = Profile
        fields = ["phone", "city", "email_alerts"]
        widgets = {"phone": forms.TextInput(attrs={**INPUT, "placeholder": "9876543210"}),
                   "city": forms.TextInput(attrs={**INPUT, "placeholder": "Mumbai"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["first_name"].initial = self.instance.user.first_name
        self.fields["email"].initial = self.instance.user.email

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.user_id).exists():
            raise forms.ValidationError("Another account already uses this email.")
        return email

    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.user
        user.first_name = self.cleaned_data["first_name"]
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            profile.save()
        return profile
