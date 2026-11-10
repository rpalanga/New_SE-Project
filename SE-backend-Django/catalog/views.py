from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Category, Product
from .serializers import CategorySerializer, CategoryDetailSerializer, ProductSerializer


class CategoryListView(APIView):

    def get(self, request):

        categories = Category.objects.all()

        serializer = CategorySerializer(
            categories, many=True, context={"request": request}
        )
        return Response({"success": True, "results": serializer.data})


class CategoryDetailView(APIView):

    def get(self, request, pk):

        try:
            category = Category.objects.get(pk=pk)

        except Category.DoesNotExist:
            return Response(
                {"success": False, "error": "Categoria non trovata!!"},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = CategoryDetailSerializer(category, context={"request": request})
        return Response({"success": True, "result": serializer.data})


class ProductListView(APIView):

    def get(self, request):

        products = Product.objects.select_related("category")

        serializer = ProductSerializer(products, many=True, context={"request": request})
        return Response({"success": True, "results": serializer.data})
