from datetime import time

from django import forms
from django.shortcuts import get_object_or_404

from .models import Product


class CheckoutForm(forms.Form):
    """
    Форма оформления заказа.

    В конструктор передаётся cart (список товаров в корзине),
    на его основе строятся поля для каждого товара: размер и количество.
    """

    street = forms.CharField(
        label="Улица доставки",
        max_length=255,
        help_text="Например: Ул. Леонова 2 кв. 3",
    )
    delivery_time = forms.TimeField(
        label="Время доставки",
        help_text="С 10:00 до 22:00",
        input_formats=["%H:%M"],
    )

    def __init__(self, *args, **kwargs):
        self.cart = kwargs.pop("cart", [])
        super().__init__(*args, **kwargs)

        # для каждого товара добавим поля размера и количества
        for index, item in enumerate(self.cart):
            product = get_object_or_404(Product, id=item["product_id"])
            
            # Определяем диапазон размеров в зависимости от категории
            if product.category == "sneakers":  # Кроссовки
                min_size, max_size = 35, 67
                size_label = f"Размер для {product.name} (размер обуви)"
            else:  # Одежда (зипки, худи)
                min_size, max_size = 55, 100
                size_label = f"Размер для {product.name} (см)"
            
            self.fields[f"size_{index}"] = forms.IntegerField(
                label=size_label,
                min_value=min_size,
                max_value=max_size,
                help_text=f"От {min_size} до {max_size}",
            )
            self.fields[f"quantity_{index}"] = forms.IntegerField(
                label=f"Количество для {product.name}",
                min_value=1,
                max_value=10,
            )

    def clean_street(self):
        street = self.cleaned_data["street"]
        # Простая проверка: должны быть буквы, пробелы, "ул." или "Ул."
        if len(street) < 5 or any(ch.isdigit() for ch in street) is False:
            raise forms.ValidationError(
                "Введите реальный адрес, например: Ул. Леонова 2 кв. 3"
            )
        return street

    def clean_delivery_time(self):
        t: time = self.cleaned_data["delivery_time"]
        if not (time(10, 0) <= t <= time(22, 0)):
            raise forms.ValidationError(
                "Время доставки должно быть от 10:00 до 22:00"
            )
        return t

    def clean(self):
        cleaned_data = super().clean()
        items = []
        for index, item in enumerate(self.cart):
            size = cleaned_data.get(f"size_{index}")
            quantity = cleaned_data.get(f"quantity_{index}")
            if size and quantity:
                items.append(
                    {
                        "product_id": item["product_id"],
                        "size": size,
                        "quantity": quantity,
                    }
                )
        cleaned_data["items"] = items
        return cleaned_data



