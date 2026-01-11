from django.contrib import admin

from .models import Order, OrderItem, Product, Review


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price")
    list_filter = ("category",)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ("product", "size", "quantity")
    readonly_fields = ("product", "size", "quantity")
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "street", "delivery_time", "created_at", "get_items_summary")
    list_filter = ("created_at", "user")
    search_fields = ("user__username", "street")
    readonly_fields = ("created_at",)
    inlines = [OrderItemInline]

    def get_items_summary(self, obj):
        items = obj.items.all()
        summary = ", ".join([f"{item.product.name} ({item.size}см) x{item.quantity}" for item in items])
        return summary or "—"
    get_items_summary.short_description = "Товары"


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("name", "stars", "created_at", "comment_short")
    list_filter = ("stars", "created_at")
    search_fields = ("name", "comment")
    readonly_fields = ("created_at",)
    
    def comment_short(self, obj):
        return obj.comment[:50] + "..." if len(obj.comment) > 50 else obj.comment
    comment_short.short_description = "Комментарий"
