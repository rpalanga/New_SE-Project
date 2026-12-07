from rest_framework import serializers
from .models import Category, Product


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "name_en",
            "slug",
            "slug_en",
            "description",
            "description_en",
            "img",
            "created_at",
            "updated_at",
            "code",
        ]


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "name_en",
            "description",
            "description_en",
            "img",
            "available",
            "category",
            "created_at",
            "updated_at",
            "code",
        ]


class CategoryDetailSerializer(serializers.ModelSerializer):
    products = ProductSerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "name_en",
            "slug",
            "slug_en",
            "description",
            "description_en",
            "img",
            "created_at",
            "updated_at",
            "products",
            "code",
        ]
