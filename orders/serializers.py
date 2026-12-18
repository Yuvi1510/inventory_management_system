from rest_framework import serializers
from .models import Order, OrderItem
from inventory.models import Product
from django.db import transaction
from django.db.models import F


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ["id","product","quantity","price"]
        read_only_fields = ["id", "price"]

class OrderSerializer(serializers.ModelSerializer):
    order_items = OrderItemSerializer(many=True, allow_empty=False)

    class Meta:
        model = Order
        fields = ["id","customer_name","status","total_amount","order_items","created_at"]
        read_only_fields = ["id","status","total_amount","created_at"]

    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop("order_items")
        print(items_data)
        order = Order.objects.create(**validated_data)

        total = 0

        for item_data in items_data:
            product = item_data.get("product")
            quantity = item_data.get("quantity")

            if(product.stock_quantity < quantity):
                raise serializers.ValidationError({
                    "stock": f"Insufficient stock for {product.name}. "
                    f"Available: {product.stock_quantity}, "
                    f"Requested: {quantity}"
                })

            price = product.price

            # create order item
            OrderItem.objects.create(
                     order = order,
                        product = product,
                        quantity = quantity,
                        price = price
                    )
            # reduce stock quantity
            product.stock_quantity = F("stock_quantity") - quantity
            product.save(update_fields=["stock_quantity"])

            total += price*quantity

            order.total_amount = total
            order.save()
            return order


class OrderStatusSerializer(serializers.ModelSerializer):
    status = serializers.ChoiceField(
        choices = [
            ("processing", "Processing"),
            ("completed", "Completed"),
        ]
    ) 

    class Meta:
        model = Order
        fields = ["status"]

    def validate_status(self, value):
        current_status = self.instance.status

        if current_status == "pending" and value != "processing":
            raise serializers.ValidationError(
                "A pending order must move to processing first."
            )

        if current_status == "processing" and value != "completed":
            raise serializers.ValidationError(
                "A processing order can only move to completed."
            )

        if current_status == "completed":
            raise serializers.ValidationError(
                "A completed order cannot be changed."
            )

        return value