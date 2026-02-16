from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Product
from .serializers import ProductRequestSerializer, MainResponseSerializer
from .utils import calculate_materials_required


class CalculateMaterialsView(APIView):
    """
    Mahsulot ishlab chiqarish uchun kerakli xomashyolarni hisoblash API'si
    
    So'rov formati:
    [
        {"product_code": 238923, "quantity": 30},
        {"product_code": 498723, "quantity": 20}
    ]
    """
    
    @swagger_auto_schema(
        request_body=ProductRequestSerializer(many=True),
        responses={
            200: MainResponseSerializer(),
            400: "Xato so'rov",
            404: "Mahsulot topilmadi"
        },
        operation_description="Mahsulotlar uchun kerakli xomashyolarni hisoblash",
        examples={
            'application/json': [
                {"product_code": 238923, "quantity": 30},
                {"product_code": 498723, "quantity": 20}
            ]
        }
    )
    def post(self, request):
        # So'rovni tekshirish
        serializer = ProductRequestSerializer(data=request.data, many=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        products_data = serializer.validated_data
        
        # Mahsulot kodlarini tekshirish
        for item in products_data:
            if not Product.objects.filter(product_code=item['product_code']).exists():
                return Response(
                    {"error": f"Mahsulot kodi {item['product_code']} topilmadi"},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        # Hisoblash
        result = calculate_materials_required(products_data)
        
        # Javobni formatlash
        response_serializer = MainResponseSerializer(data={'result': result})
        response_serializer.is_valid()
        
        return Response(response_serializer.data, status=status.HTTP_200_OK)