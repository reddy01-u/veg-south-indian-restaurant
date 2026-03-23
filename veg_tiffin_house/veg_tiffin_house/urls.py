from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from restaurant.forms import StyledAuthenticationForm
from restaurant.views import register_view


urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "accounts/login/",
        auth_views.LoginView.as_view(
            template_name="accounts/login.html",
            authentication_form=StyledAuthenticationForm,
        ),
        name="login",
    ),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("accounts/register/", register_view, name="register"),
    path("", include(("restaurant.urls", "restaurant"), namespace="restaurant")),
]
