from django.contrib import admin
from orders.models import Order, OrderItem

# Register your models here.
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["id", "customer_name", "total_amount", "status"]

admin.site.register(OrderItem)