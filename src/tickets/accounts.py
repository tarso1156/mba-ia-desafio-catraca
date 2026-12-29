from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import Group
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods


ORGANIZER = "organizer"
PARTICIPANT = "participant"

User = get_user_model()
EMAIL_MAX_LENGTH = User._meta.get_field("username").max_length
DUPLICATE_EMAIL = "Já existe uma conta com este e-mail."


def account_role(user):
    """Resolve o papel a partir dos grupos persistidos da conta autenticada."""
    if not user.is_authenticated:
        return None
    roles = set(user.groups.filter(name__in=[ORGANIZER, PARTICIPANT]).values_list("name", flat=True))
    if len(roles) == 1:
        return roles.pop()
    return None


def account_role_context(request):
    return {"account_role": account_role(request.user)}


class EmailLoginForm(AuthenticationForm):
    username = forms.EmailField(
        label="E-mail",
        max_length=EMAIL_MAX_LENGTH,
        widget=forms.EmailInput(attrs={"class": "input", "autocomplete": "username"}),
    )
    password = forms.CharField(
        label="Senha",
        strip=False,
        widget=forms.PasswordInput(attrs={"class": "input", "autocomplete": "current-password"}),
    )

    def clean_username(self):
        return self.cleaned_data["username"].lower()


class ParticipantSignupForm(forms.Form):
    name = forms.CharField(
        label="Nome",
        max_length=User._meta.get_field("first_name").max_length,
        widget=forms.TextInput(attrs={"class": "input", "autocomplete": "name"}),
    )
    email = forms.EmailField(
        label="E-mail",
        max_length=EMAIL_MAX_LENGTH,
        widget=forms.EmailInput(attrs={"class": "input", "autocomplete": "email"}),
    )
    password = forms.CharField(
        label="Senha",
        strip=False,
        max_length=4096,
        widget=forms.PasswordInput(attrs={"class": "input", "autocomplete": "new-password"}),
    )

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError(DUPLICATE_EMAIL)
        return email

    def create_participant(self):
        email = self.cleaned_data["email"]
        with transaction.atomic():
            user = User.objects.create_user(
                username=email,
                email=email,
                first_name=self.cleaned_data["name"],
                password=self.cleaned_data["password"],
            )
            group, _ = Group.objects.get_or_create(name=PARTICIPANT)
            user.groups.add(group)


@sensitive_post_parameters("password")
@require_http_methods(["GET", "POST"])
def signup(request):
    if request.user.is_authenticated:
        return redirect("storefront")

    form = ParticipantSignupForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        try:
            form.create_participant()
        except IntegrityError:
            if not User.objects.filter(username=form.cleaned_data["email"]).exists():
                raise
            form.add_error("email", DUPLICATE_EMAIL)
        else:
            return redirect("login")

    return render(request, "tickets/signup.html", {"form": form})
