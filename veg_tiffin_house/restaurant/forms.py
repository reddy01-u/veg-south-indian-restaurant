from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import CustomerProfile, MenuItem, Order


class FormStyleMixin:
    def apply_styles(self) -> None:
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.setdefault("class", "checkbox-input")
            else:
                field.widget.attrs.setdefault("class", "form-input")


class StyledAuthenticationForm(FormStyleMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_styles()
        self.fields["username"].widget.attrs.setdefault("placeholder", "Enter your username")
        self.fields["password"].widget.attrs.setdefault("placeholder", "Enter your password")


class RegisterForm(FormStyleMixin, UserCreationForm):
    first_name = forms.CharField(max_length=50)
    last_name = forms.CharField(max_length=50, required=False)
    email = forms.EmailField()
    phone = forms.CharField(max_length=15)
    address = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), required=False)

    class Meta:
        model = User
        fields = (
            "first_name",
            "last_name",
            "username",
            "email",
            "phone",
            "address",
            "password1",
            "password2",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_styles()
        self.fields["address"].widget.attrs.setdefault("placeholder", "Enter delivery address")
        self.fields["phone"].widget.attrs.setdefault("placeholder", "Enter mobile number")

    def save(self, commit: bool = True) -> User:
        user = super().save(commit=False)
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            CustomerProfile.objects.update_or_create(
                user=user,
                defaults={
                    "phone": self.cleaned_data["phone"],
                    "address": self.cleaned_data["address"],
                },
            )
        return user


class CheckoutForm(FormStyleMixin, forms.Form):
    full_name = forms.CharField(max_length=120)
    phone = forms.CharField(max_length=15)
    address = forms.CharField(widget=forms.Textarea(attrs={"rows": 4}))
    note = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 3, "placeholder": "Any delivery notes or special request?"}),
    )
    payment_method = forms.ChoiceField(choices=Order.PAYMENT_CHOICES)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_styles()
        self.fields["address"].widget.attrs.setdefault("placeholder", "Flat, street, landmark, city")
        self.fields["phone"].widget.attrs.setdefault("placeholder", "10 digit phone number")


class MenuItemForm(FormStyleMixin, forms.ModelForm):
    class Meta:
        model = MenuItem
        fields = (
            "name",
            "slug",
            "category",
            "description",
            "price",
            "image_url",
            "prep_time_minutes",
            "is_available",
            "is_featured",
        )
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_styles()
        self.fields["image_url"].widget.attrs.setdefault(
            "placeholder",
            "/static/images/menu/idly-with-sambar-and-chutney.svg",
        )
        self.fields["slug"].widget.attrs.setdefault("placeholder", "use-hyphen-separated-slug")
        self.fields["price"].widget.attrs.setdefault("placeholder", "0.00")


class OrderStatusForm(FormStyleMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = ("status",)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_styles()
