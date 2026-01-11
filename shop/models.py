from django.conf import settings
from django.db import models


class Product(models.Model):
    CATEGORY_CHOICES = [
        ("zip", "Зипки"),
        ("hoodie", "Худи"),
        ("sneakers", "Кроссовки"),
    ]

    name = models.CharField("Название", max_length=100)
    description = models.TextField("Описание")
    price = models.DecimalField("Цена", max_digits=8, decimal_places=2)
    category = models.CharField(
        "Категория", max_length=20, choices=CATEGORY_CHOICES
    )
    image_url = models.URLField(
        "Картинка (URL)", blank=True, help_text="Можно временно использовать URL"
    )

    def __str__(self):
        return self.name


class Order(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders",
        verbose_name="Пользователь",
    )
    created_at = models.DateTimeField("Создан", auto_now_add=True)
    street = models.CharField("Улица", max_length=255)
    delivery_time = models.TimeField("Время доставки")

    def __str__(self):
        return f"Заказ #{self.id} от {self.user.username}"


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Заказ",
    )
    product = models.ForeignKey(
        Product, on_delete=models.PROTECT, verbose_name="Товар"
    )
    size = models.PositiveIntegerField("Размер")
    quantity = models.PositiveIntegerField("Количество")

    def __str__(self):
        return f"{self.product.name} x{self.quantity}"

    def get_size_display(self):
        """Возвращает размер с правильной единицей измерения"""
        if self.product.category == "sneakers":
            return f"{self.size} (размер обуви)"
        else:
            return f"{self.size} см"


class Review(models.Model):
    STAR_CHOICES = [
        (1, "⭐"),
        (2, "⭐⭐"),
        (3, "⭐⭐⭐"),
        (4, "⭐⭐⭐⭐"),
        (5, "⭐⭐⭐⭐⭐"),
    ]

    name = models.CharField("Имя", max_length=100)
    comment = models.TextField("Комментарий")
    stars = models.IntegerField("Звёзды", choices=STAR_CHOICES, default=5)
    created_at = models.DateTimeField("Дата", auto_now_add=True)

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} - {self.stars} звёзд"

    def get_stars_display(self):
        return "⭐" * self.stars
