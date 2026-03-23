import json
from decimal import Decimal
from functools import wraps

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.db.models import Avg, Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST, require_http_methods

from .forms import CheckoutForm, MenuItemForm, OrderStatusForm, RegisterForm
from .models import Cart, CartItem, CustomerProfile, MenuItem, Order, OrderItem


def get_or_create_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


def staff_required(view_func):
    return user_passes_test(lambda user: user.is_staff)(view_func)


def api_login_required(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"success": False, "message": "Authentication required."}, status=401)
        return view_func(request, *args, **kwargs)

    return wrapped


def api_staff_required(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"success": False, "message": "Authentication required."}, status=401)
        if not request.user.is_staff:
            return JsonResponse({"success": False, "message": "Admin access required."}, status=403)
        return view_func(request, *args, **kwargs)

    return wrapped


def calculate_order_totals(cart):
    subtotal = cart.subtotal
    delivery_fee = Decimal("30.00") if subtotal > 0 and subtotal < Decimal("300.00") else Decimal("0.00")
    gst_amount = (subtotal * Decimal("0.05")).quantize(Decimal("0.01"))
    total_amount = (subtotal + delivery_fee + gst_amount).quantize(Decimal("0.01"))
    return {
        "subtotal": subtotal,
        "delivery_fee": delivery_fee,
        "gst_amount": gst_amount,
        "total_amount": total_amount,
    }


def get_request_data(request):
    if request.content_type and "application/json" in request.content_type:
        try:
            return json.loads(request.body.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            return {}
    return request.POST


def parse_quantity(value, default=1, minimum=1, maximum=20):
    try:
        quantity = int(value)
    except (TypeError, ValueError):
        quantity = default
    return max(minimum, min(quantity, maximum))


def serialize_menu_item(item):
    return {
        "id": item.id,
        "name": item.name,
        "slug": item.slug,
        "category": item.category,
        "category_label": item.get_category_display(),
        "description": item.description,
        "price": f"{item.price:.2f}",
        "image_url": item.display_image_url,
        "prep_time_minutes": item.prep_time_minutes,
        "is_available": item.is_available,
        "is_featured": item.is_featured,
    }


def serialize_cart_item(cart_item):
    return {
        "id": cart_item.id,
        "quantity": cart_item.quantity,
        "line_total": f"{cart_item.total_price:.2f}",
        "menu_item": serialize_menu_item(cart_item.menu_item),
    }


def serialize_order(order, include_items=True):
    data = {
        "id": order.id,
        "customer_username": order.user.username,
        "full_name": order.full_name,
        "phone": order.phone,
        "address": order.address,
        "note": order.note,
        "status": order.status,
        "status_label": order.get_status_display(),
        "payment_method": order.payment_method,
        "payment_method_label": order.get_payment_method_display(),
        "subtotal": f"{order.subtotal:.2f}",
        "delivery_fee": f"{order.delivery_fee:.2f}",
        "gst_amount": f"{order.gst_amount:.2f}",
        "total_amount": f"{order.total_amount:.2f}",
        "total_items": order.total_items,
        "created_at": order.created_at.isoformat(),
        "updated_at": order.updated_at.isoformat(),
    }
    if include_items:
        data["items"] = [
            {
                "id": item.id,
                "menu_item_name": item.menu_item_name,
                "quantity": item.quantity,
                "unit_price": f"{item.unit_price:.2f}",
                "line_total": f"{item.line_total:.2f}",
            }
            for item in order.items.all()
        ]
    return data


def serialize_cart(cart):
    totals = calculate_order_totals(cart)
    return {
        "id": cart.id,
        "total_items": cart.total_items,
        "items": [serialize_cart_item(item) for item in cart.items.select_related("menu_item")],
        "totals": {
            "subtotal": f"{totals['subtotal']:.2f}",
            "delivery_fee": f"{totals['delivery_fee']:.2f}",
            "gst_amount": f"{totals['gst_amount']:.2f}",
            "total_amount": f"{totals['total_amount']:.2f}",
        },
    }


def create_order_from_cart(user, cleaned_data):
    cart = get_or_create_cart(user)
    if not cart.items.exists():
        raise ValueError("Your cart is empty.")

    with transaction.atomic():
        totals = calculate_order_totals(cart)
        order = Order.objects.create(
            user=user,
            full_name=cleaned_data["full_name"],
            phone=cleaned_data["phone"],
            address=cleaned_data["address"],
            note=cleaned_data["note"],
            payment_method=cleaned_data["payment_method"],
            subtotal=totals["subtotal"],
            delivery_fee=totals["delivery_fee"],
            gst_amount=totals["gst_amount"],
            total_amount=totals["total_amount"],
        )

        for cart_item in cart.items.select_related("menu_item"):
            line_total = (cart_item.menu_item.price * cart_item.quantity).quantize(Decimal("0.01"))
            OrderItem.objects.create(
                order=order,
                menu_item_name=cart_item.menu_item.name,
                quantity=cart_item.quantity,
                unit_price=cart_item.menu_item.price,
                line_total=line_total,
            )

        CustomerProfile.objects.update_or_create(
            user=user,
            defaults={
                "phone": cleaned_data["phone"],
                "address": cleaned_data["address"],
            },
        )

        cart.items.all().delete()
    return order


def home(request):
    featured_items = MenuItem.objects.filter(is_available=True, is_featured=True)[:6]
    stats = {
        "menu_count": MenuItem.objects.filter(is_available=True).count(),
        "avg_price": MenuItem.objects.filter(is_available=True).aggregate(avg=Avg("price"))["avg"] or Decimal("0.00"),
        "orders_served": Order.objects.count(),
    }
    return render(request, "restaurant/home.html", {"featured_items": featured_items, "stats": stats})


def register_view(request):
    if request.user.is_authenticated:
        return redirect("restaurant:menu_list")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your account has been created. You can start ordering now.")
            return redirect("restaurant:menu_list")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})


def menu_list(request):
    items = MenuItem.objects.filter(is_available=True)
    query = request.GET.get("q", "").strip()
    selected_category = request.GET.get("category", "").strip()
    valid_categories = {key for key, _ in MenuItem.CATEGORY_CHOICES}

    if query:
        items = items.filter(Q(name__icontains=query) | Q(description__icontains=query))

    if selected_category in valid_categories:
        items = items.filter(category=selected_category)

    context = {
        "items": items,
        "categories": MenuItem.CATEGORY_CHOICES,
        "selected_category": selected_category,
        "query": query,
    }
    return render(request, "restaurant/menu_list.html", context)


@login_required
@require_POST
def add_to_cart(request, item_id):
    menu_item = get_object_or_404(MenuItem, id=item_id, is_available=True)
    cart = get_or_create_cart(request.user)
    quantity = parse_quantity(request.POST.get("quantity", 1))
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        menu_item=menu_item,
        defaults={"quantity": quantity},
    )

    if not created:
        cart_item.quantity = min(cart_item.quantity + quantity, 20)
        cart_item.save(update_fields=["quantity"])

    messages.success(request, f"{menu_item.name} added to your cart.")
    return redirect(request.POST.get("next") or reverse("restaurant:menu_list"))


@login_required
def cart_detail(request):
    cart = get_or_create_cart(request.user)
    totals = calculate_order_totals(cart)
    return render(request, "restaurant/cart_detail.html", {"cart": cart, "totals": totals})


@login_required
@require_POST
def update_cart(request):
    cart = get_or_create_cart(request.user)
    for item in cart.items.select_related("menu_item"):
        field_name = f"quantity_{item.id}"
        if field_name not in request.POST:
            continue

        quantity = parse_quantity(request.POST.get(field_name, item.quantity), default=item.quantity, minimum=0)
        if quantity <= 0:
            item.delete()
        else:
            item.quantity = quantity
            item.save(update_fields=["quantity"])

    messages.success(request, "Your cart has been updated.")
    return redirect("restaurant:cart_detail")


@login_required
@require_POST
def remove_from_cart(request, cart_item_id):
    cart = get_or_create_cart(request.user)
    cart_item = get_object_or_404(CartItem, id=cart_item_id, cart=cart)
    item_name = cart_item.menu_item.name
    cart_item.delete()
    messages.success(request, f"{item_name} has been removed from your cart.")
    return redirect("restaurant:cart_detail")


@login_required
def checkout(request):
    cart = get_or_create_cart(request.user)
    if not cart.items.exists():
        messages.info(request, "Your cart is empty. Add a few dishes before checkout.")
        return redirect("restaurant:menu_list")

    profile = getattr(request.user, "profile", None)
    initial = {
        "full_name": f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username,
        "phone": profile.phone if profile else "",
        "address": profile.address if profile else "",
        "payment_method": "cod",
    }

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = create_order_from_cart(request.user, form.cleaned_data)
            messages.success(request, f"Order #{order.id} placed successfully.")
            return redirect("restaurant:order_detail", order_id=order.id)
    else:
        form = CheckoutForm(initial=initial)

    totals = calculate_order_totals(cart)
    return render(
        request,
        "restaurant/checkout.html",
        {
            "cart": cart,
            "totals": totals,
            "form": form,
        },
    )


@login_required
def order_list(request):
    orders = request.user.orders.prefetch_related("items").all()
    return render(request, "restaurant/order_list.html", {"orders": orders})


@login_required
def order_detail(request, order_id):
    if request.user.is_staff:
        order = get_object_or_404(Order.objects.prefetch_related("items"), id=order_id)
    else:
        order = get_object_or_404(Order.objects.prefetch_related("items"), id=order_id, user=request.user)
    status_form = OrderStatusForm(instance=order) if request.user.is_staff else None
    return render(request, "restaurant/order_detail.html", {"order": order, "status_form": status_form})


@staff_required
def dashboard(request):
    orders = Order.objects.select_related("user").prefetch_related("items")
    total_revenue = orders.aggregate(total=Sum("total_amount"))["total"] or Decimal("0.00")
    avg_order_value = orders.aggregate(avg=Avg("total_amount"))["avg"] or Decimal("0.00")
    pending_orders = orders.filter(status="pending").count()
    top_items = (
        OrderItem.objects.values("menu_item_name")
        .annotate(total_qty=Sum("quantity"))
        .order_by("-total_qty", "menu_item_name")[:5]
    )

    context = {
        "total_orders": orders.count(),
        "pending_orders": pending_orders,
        "total_revenue": total_revenue,
        "avg_order_value": avg_order_value,
        "recent_orders": orders[:10],
        "top_items": top_items,
        "menu_items_count": MenuItem.objects.count(),
    }
    return render(request, "restaurant/dashboard.html", context)


@staff_required
def admin_menu_list(request):
    items = MenuItem.objects.all()
    return render(request, "restaurant/admin_menu_list.html", {"items": items})


@staff_required
def admin_menu_create(request):
    if request.method == "POST":
        form = MenuItemForm(request.POST)
        if form.is_valid():
            item = form.save()
            messages.success(request, f"{item.name} added to the menu.")
            return redirect("restaurant:admin_menu_list")
    else:
        form = MenuItemForm(initial={"prep_time_minutes": 15, "is_available": True})

    context = {
        "form": form,
        "page_title": "Add Menu Item",
        "submit_label": "Create Item",
    }
    return render(request, "restaurant/admin_menu_form.html", context)


@staff_required
def admin_menu_update(request, item_id):
    item = get_object_or_404(MenuItem, id=item_id)
    if request.method == "POST":
        form = MenuItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, f"{item.name} updated successfully.")
            return redirect("restaurant:admin_menu_list")
    else:
        form = MenuItemForm(instance=item)

    context = {
        "form": form,
        "item": item,
        "page_title": "Update Menu Item",
        "submit_label": "Save Changes",
    }
    return render(request, "restaurant/admin_menu_form.html", context)


@staff_required
def admin_menu_delete(request, item_id):
    item = get_object_or_404(MenuItem, id=item_id)
    if request.method == "POST":
        item_name = item.name
        item.delete()
        messages.success(request, f"{item_name} deleted from the menu.")
        return redirect("restaurant:admin_menu_list")

    return render(request, "restaurant/admin_menu_confirm_delete.html", {"item": item})


@staff_required
def admin_order_list(request):
    orders = Order.objects.select_related("user").prefetch_related("items")
    return render(request, "restaurant/admin_orders.html", {"orders": orders})


@staff_required
@require_POST
def admin_order_status_update(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    form = OrderStatusForm(request.POST, instance=order)
    if form.is_valid():
        form.save()
        messages.success(request, f"Order #{order.id} status updated.")
    else:
        messages.error(request, "Unable to update order status. Please try again.")
    return redirect("restaurant:order_detail", order_id=order.id)


@require_GET
def api_menu_list(request):
    items = MenuItem.objects.filter(is_available=True)
    query = request.GET.get("q", "").strip()
    selected_category = request.GET.get("category", "").strip()
    valid_categories = {key for key, _ in MenuItem.CATEGORY_CHOICES}

    if query:
        items = items.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if selected_category in valid_categories:
        items = items.filter(category=selected_category)

    return JsonResponse(
        {
            "success": True,
            "count": items.count(),
            "results": [serialize_menu_item(item) for item in items],
        }
    )


@require_GET
def api_menu_detail(request, item_id):
    item = get_object_or_404(MenuItem, id=item_id, is_available=True)
    return JsonResponse({"success": True, "item": serialize_menu_item(item)})


@api_login_required
@require_GET
def api_cart_detail(request):
    cart = get_or_create_cart(request.user)
    return JsonResponse({"success": True, "cart": serialize_cart(cart)})


@api_login_required
@require_http_methods(["POST"])
def api_add_to_cart(request):
    data = get_request_data(request)
    menu_item = get_object_or_404(MenuItem, id=data.get("item_id"), is_available=True)
    quantity = parse_quantity(data.get("quantity", 1))
    cart = get_or_create_cart(request.user)
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        menu_item=menu_item,
        defaults={"quantity": quantity},
    )

    if not created:
        cart_item.quantity = min(cart_item.quantity + quantity, 20)
        cart_item.save(update_fields=["quantity"])

    return JsonResponse(
        {
            "success": True,
            "message": f"{menu_item.name} added to cart.",
            "cart": serialize_cart(cart),
        },
        status=201 if created else 200,
    )


@api_login_required
@require_http_methods(["POST"])
def api_update_cart_item(request, cart_item_id):
    data = get_request_data(request)
    cart = get_or_create_cart(request.user)
    cart_item = get_object_or_404(CartItem, id=cart_item_id, cart=cart)
    quantity = parse_quantity(data.get("quantity", cart_item.quantity), default=cart_item.quantity, minimum=0)

    if quantity <= 0:
        cart_item.delete()
        return JsonResponse({"success": True, "message": "Cart item removed.", "cart": serialize_cart(cart)})

    cart_item.quantity = quantity
    cart_item.save(update_fields=["quantity"])
    return JsonResponse({"success": True, "message": "Cart updated.", "cart": serialize_cart(cart)})


@api_login_required
@require_http_methods(["POST"])
def api_remove_cart_item(request, cart_item_id):
    cart = get_or_create_cart(request.user)
    cart_item = get_object_or_404(CartItem, id=cart_item_id, cart=cart)
    cart_item.delete()
    return JsonResponse({"success": True, "message": "Cart item removed.", "cart": serialize_cart(cart)})


@api_login_required
@require_http_methods(["POST"])
def api_checkout(request):
    form = CheckoutForm(get_request_data(request))
    if not form.is_valid():
        return JsonResponse(
            {
                "success": False,
                "message": "Validation failed.",
                "errors": form.errors.get_json_data(),
            },
            status=400,
        )

    try:
        order = create_order_from_cart(request.user, form.cleaned_data)
    except ValueError as exc:
        return JsonResponse({"success": False, "message": str(exc)}, status=400)

    return JsonResponse(
        {
            "success": True,
            "message": f"Order #{order.id} placed successfully.",
            "order": serialize_order(order),
        },
        status=201,
    )


@api_login_required
@require_GET
def api_order_list(request):
    orders = request.user.orders.prefetch_related("items").all()
    return JsonResponse(
        {
            "success": True,
            "count": orders.count(),
            "results": [serialize_order(order, include_items=False) for order in orders],
        }
    )


@api_login_required
@require_GET
def api_order_detail(request, order_id):
    if request.user.is_staff:
        order = get_object_or_404(Order.objects.prefetch_related("items"), id=order_id)
    else:
        order = get_object_or_404(Order.objects.prefetch_related("items"), id=order_id, user=request.user)
    return JsonResponse({"success": True, "order": serialize_order(order)})


@api_staff_required
@require_GET
def api_admin_order_list(request):
    orders = Order.objects.select_related("user").prefetch_related("items")
    return JsonResponse(
        {
            "success": True,
            "count": orders.count(),
            "results": [serialize_order(order, include_items=False) for order in orders],
        }
    )
