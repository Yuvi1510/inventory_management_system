from django.db.models.aggregates import Count
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Product, Category
from .serializers import ProductSerializer, CategorySerializer
from django.shortcuts import get_object_or_404
from django.core.paginator import Paginator
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from .permissions import IsAdminOrStaffForWrite, IsAdminOrReadOnly

class CategoryView(APIView):
    permission_classes = [IsAdminOrStaffForWrite]

    def get(self, request, pk=None):
        if pk is not None:
            # category = get_object_or_404(Category, pk=pk)
            category = get_object_or_404(
                Category.objects.annotate(product_count = Count("products")),
                pk=pk
            )
            serializer = CategorySerializer(category)
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        # categories = Category.objects.all()
        categories = Category.objects.annotate(
            product_count = Count("products")
        )
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = CategorySerializer(data= request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, pk):
        category = get_object_or_404(Category, pk=pk)

        serializer = CategorySerializer(category, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        category = get_object_or_404(Category, pk=pk)

        serializer = CategorySerializer(category, data = request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        category = get_object_or_404(Category, pk=pk)
        category.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class ProductView(APIView):
    permission_classes = [IsAdminOrStaffForWrite]
    
    def get(self, request, pk=None):
        if pk is not None:
            product = get_object_or_404(Product, pk=pk)
            serializer = ProductSerializer(product)
            return Response(serializer.data, status=status.HTTP_200_OK)

        products = Product.objects.all()

        # low stocks filtering
        low_stocks = request.query_params.get("low_stocks")
        if low_stocks and low_stocks.lower()=="true":
            products = products.filter(stock_quantity__lt=5)

        # category filtering 
        category_id = request.query_params.get("category")
        if category_id:
            products = products.filter(category__id = category_id)

        # min price filtering
        min_price = request.query_params.get("min_price")
        if min_price:
            products = products.filter(price__gte=min_price)

        # max price filtering
        max_price = request.query_params.get("max_price")
        if max_price:
            products = products.filter(price__lte=max_price)

        #search filter
        search = request.query_params.get("search")
        if search:
            products = products.filter(name__icontains = search)

        # sorting by price in descending order 
        sort_by_price = request.query_params.get("sort_by_price")
        if sort_by_price == "desc":
            products = products.order_by("-price")
        else:
            products = products.order_by("price")

        # pagination
        paginator = Paginator(products, 10)  # Show 10 products per page
        page_number = request.query_params.get("page")
        if page_number:
            products = paginator.get_page(page_number)
        else:
            products = paginator.get_page(1)

        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        serializer = ProductSerializer(product, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        serializer = ProductSerializer(product, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
