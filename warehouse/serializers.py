from rest_framework import serializers
from .models import Product, Material, ProductMaterial, Warehouse


class ProductMaterialSerializer(serializers.ModelSerializer):
    material_name = serializers.CharField(source='material.material_name', read_only=True)
    
    class Meta:
        model = ProductMaterial
        fields = ['material_name', 'quantity']


class ProductSerializer(serializers.ModelSerializer):
    materials = ProductMaterialSerializer(source='productmaterial_set', many=True, read_only=True)
    
    class Meta:
        model = Product
        fields = ['id', 'product_name', 'product_code', 'materials']


class WarehouseSerializer(serializers.ModelSerializer):
    material_name = serializers.CharField(source='material.material_name', read_only=True)
    
    class Meta:
        model = Warehouse
        fields = ['id', 'material_name', 'remainder', 'price']


# API so'rov va javoblari uchun serializerlar
class ProductRequestSerializer(serializers.Serializer):
    product_code = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)


class MaterialResponseSerializer(serializers.Serializer):
    warehouse_id = serializers.IntegerField(allow_null=True)
    material_name = serializers.CharField()
    qty = serializers.FloatField()
    price = serializers.DecimalField(max_digits=10, decimal_places=2, allow_null=True)


class ProductResponseSerializer(serializers.Serializer):
    product_name = serializers.CharField()
    product_qty = serializers.IntegerField()
    product_materials = MaterialResponseSerializer(many=True)


class MainResponseSerializer(serializers.Serializer):
    result = ProductResponseSerializer(many=True)