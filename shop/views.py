from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render

from .models import Order, OrderItem, Product


def _get_cart(request):
    """
    Вспомогательная функция: корзина хранится в сессии как список словарей:
    [{'product_id': 1, 'size': '60', 'quantity': 2}, ...]
    """
    return request.session.get("cart", [])


def _save_cart(request, cart):
    request.session["cart"] = cart
    request.session.modified = True


def home(request):
    return render(
        request,
        "home.html",
        {
            "title": "KLDswag – Главная",
        },
    )


def clothes(request):
    products = Product.objects.all()
    return render(
        request,
        "clothes.html",
        {"title": "Одежда – KLDswag", "products": products},
    )


def about(request):
    from .models import Review
    
    # Получаем последние 9 отзывов (по 3 на каждую страницу карусели)
    reviews = Review.objects.all()[:9]
    
    # Разбиваем отзывы на группы по 3
    review_pages = []
    for i in range(0, len(reviews), 3):
        review_pages.append(reviews[i:i+3])
    
    return render(
        request,
        "about.html",
        {
            "title": "О нас – KLDswag",
            "review_pages": review_pages,
        },
    )


def faq(request):
    return render(
        request,
        "faq.html",
        {"title": "FAQ – KLDswag"},
    )


def cart_view(request):
    cart = _get_cart(request)
    items = []
    total = 0
    cart_count = 0
    for item in cart:
        product = get_object_or_404(Product, id=item["product_id"])
        quantity = item.get("quantity", 1)
        line_total = product.price * quantity
        total += line_total
        cart_count += quantity
        items.append(
            {
                "product": product,
                "size": item.get("size"),
                "quantity": quantity,
                "line_total": line_total,
            }
        )
    return render(
        request,
        "cart.html",
        {"title": "Корзина – KLDswag", "items": items, "total": total, "cart_count": cart_count},
    )


def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == "POST":
        cart = _get_cart(request)
        # по умолчанию без выбора размера/кол-ва, они задаются на этапе оформления заказа
        cart.append({"product_id": product.id, "quantity": 1})
        _save_cart(request, cart)
        messages.success(request, f"{product.name} добавлен в корзину")
        return redirect("cart")
    return render(
        request,
        "add_to_cart_confirm.html",
        {"product": product, "title": "Добавить в корзину – KLDswag"},
    )


def remove_from_cart(request, product_id):
    cart = _get_cart(request)
    cart = [item for item in cart if item["product_id"] != product_id]
    _save_cart(request, cart)
    return redirect("cart")


def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = UserCreationForm()
    return render(
        request,
        "register.html",
        {"form": form, "title": "Регистрация – KLDswag"},
    )


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("home")
    else:
        form = AuthenticationForm()
    return render(
        request,
        "login.html",
        {"form": form, "title": "Вход – KLDswag"},
    )


def logout_view(request):
    logout(request)
    messages.success(request, "Вы успешно вышли из аккаунта! 👋")
    return redirect("home")


@login_required
def checkout(request):
    from .forms import CheckoutForm

    cart = _get_cart(request)
    if not cart:
        messages.info(request, "Корзина пуста.")
        return redirect("clothes")

    if request.method == "POST":
        form = CheckoutForm(request.POST, cart=cart)
        if form.is_valid():
            order = Order.objects.create(
                user=request.user,
                street=form.cleaned_data["street"],
                delivery_time=form.cleaned_data["delivery_time"],
            )
            for item_data in form.cleaned_data["items"]:
                product = get_object_or_404(Product, id=item_data["product_id"])
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    size=item_data["size"],
                    quantity=item_data["quantity"],
                )
            # очистить корзину
            _save_cart(request, [])
            return render(
                request,
                "order_success.html",
                {"order": order, "title": "Заказ оплачен – KLDswag"},
            )
    else:
        form = CheckoutForm(cart=cart)

    return render(
        request,
        "checkout.html",
        {"form": form, "title": "Оформление заказа – KLDswag"},
    )


@login_required
def profile(request):
    orders_qs = (
        request.user.orders.prefetch_related("items__product")
        .order_by("-created_at")
    )
    orders = list(orders_qs)
    total_spent = sum(
        sum(item.product.price * item.quantity for item in order.items.all())
        for order in orders
    )
    return render(
        request,
        "profile.html",
        {
            "title": "Профиль – KLDswag",
            "orders": orders,
            "orders_count": len(orders),
            "total_spent": total_spent,
        },
    )
