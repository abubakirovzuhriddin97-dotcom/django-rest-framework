from django.urls import path
from .views import CalculateMaterialsView

urlpatterns = [
    path('calculate-materials/', CalculateMaterialsView.as_view(), name='calculate-materials'),
]