from django.urls import path

from . import views


app_name = "restaurant"


urlpatterns = [
    path("", views.home, name="home"),
    path("menu/", views.menu_list, name="menu_list"),
    path("menu/add/<int:item_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/update/", views.update_cart, name="update_cart"),
    path("cart/remove/<int:cart_item_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("checkout/", views.checkout, name="checkout"),
    path("orders/", views.order_list, name="order_list"),
    path("orders/<int:order_id>/", views.order_detail, name="order_detail"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/menu/", views.admin_menu_list, name="admin_menu_list"),
    path("dashboard/menu/add/", views.admin_menu_create, name="admin_menu_create"),
    path("dashboard/menu/<int:item_id>/edit/", views.admin_menu_update, name="admin_menu_update"),
    path("dashboard/menu/<int:item_id>/delete/", views.admin_menu_delete, name="admin_menu_delete"),
    path("dashboard/orders/", views.admin_order_list, name="admin_order_list"),
    path(
        "dashboard/orders/<int:order_id>/status/",
        views.admin_order_status_update,
        name="admin_order_status_update",
    ),
    path("api/menu/", views.api_menu_list, name="api_menu_list"),
    path("api/menu/<int:item_id>/", views.api_menu_detail, name="api_menu_detail"),
    path("api/cart/", views.api_cart_detail, name="api_cart_detail"),
    path("api/cart/add/", views.api_add_to_cart, name="api_add_to_cart"),
    path("api/cart/<int:cart_item_id>/update/", views.api_update_cart_item, name="api_update_cart_item"),
    path("api/cart/<int:cart_item_id>/remove/", views.api_remove_cart_item, name="api_remove_cart_item"),
    path("api/checkout/", views.api_checkout, name="api_checkout"),
    path("api/orders/", views.api_order_list, name="api_order_list"),
    path("api/orders/<int:order_id>/", views.api_order_detail, name="api_order_detail"),
    path("api/admin/orders/", views.api_admin_order_list, name="api_admin_order_list"),
]
