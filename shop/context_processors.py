def cart_context(request):
    """
    Контекстный процессор для отображения количества товаров в корзине
    """
    cart = request.session.get("cart", [])
    cart_count = sum(item.get("quantity", 1) for item in cart)
    return {
        'cart_count': cart_count
    }