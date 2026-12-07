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

    def get(self, request, slug):
        # Prima cerco lo slug italiano, poi quello inglese (/en/categories/chairs).
        # first() restituisce None se non trova niente (get() solleverebbe un'eccezione).
        # `or`: se la prima ricerca dà None, Python valuta la seconda.
        # L'ordine conta: se lo slug IT di una categoria fosse uguale allo slug EN
        # di un'altra, vince quello italiano (risultato sempre prevedibile).
        category = (
            Category.objects.filter(slug=slug).first()
            or Category.objects.filter(slug_en=slug).first()
        )
        
        if category is None:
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
