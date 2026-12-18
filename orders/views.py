from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Order, OrderItem
from .serializers import OrderSerializer, OrderStatusSerializer
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db import transaction
from .pagination import OrderPagination

class OrderView(APIView):
    permission_classes = [IsAuthenticated]
    

    def get(self, request, pk=None):
        if pk is not None:
            order = get_object_or_404(Order, pk=pk)
            serializer = OrderSerializer(order)
            return Response(serializer.data, status=status.HTTP_200_OK)

        # orders = Order.objects.all().order_by("-created_at")
        orders = Order.objects.prefetch_related(
            "order_items__product"
        ).order_by("-created_at")
        paginator = OrderPagination
        paginated_orders = paginator.paginate_queryset(
            orders, request
        )
        serializer = OrderSerializer(paginated_orders, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = OrderSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class OrderCancelAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)

        # prevent repeated cancellation
        if order.status == "Cancelled":
            return Response({"detail": "Order is already cancelled."}, status=status.HTTP_400_BAD_REQUEST)

        # completed orders cannot be cancelled
        if order.status == "completed":
            return Response({"detail": "Completed orders cannot be cancelled."}, status=status.HTTP_400_BAD_REQUEST)

        # restore stock for every item
        for item in order.order_items.all():
            product = item.product
            product.stock_quantity = F("stock_quantity") + item.quantity
            product.save(update_fields=["stock_quantity"])

        order.status = "cancelled"
        order.save(update_fields=["status"])

        return Response({
            "message" : "Order cancelled successfully.",
            "order_id" : order.id,
            "status" : order.status
        },
        status=status.HTTP_200_OK)


class OrderStatusUpdateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        serializer = OrderStatusSerializer(order, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)