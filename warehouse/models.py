from django.db import models

class Product(models.Model):
    """Mahsulot modeli"""
    product_name = models.CharField(max_length=200)
    product_code = models.IntegerField(unique=True)
    
    def __str__(self):
        return f"{self.product_name} ({self.product_code})"
    
    class Meta:
        ordering = ['product_name']


class Material(models.Model):
    """Xomashyo modeli"""
    material_name = models.CharField(max_length=200, unique=True)
    
    def __str__(self):
        return self.material_name
    
    class Meta:
        ordering = ['material_name']


class ProductMaterial(models.Model):
    """Mahsulot uchun kerakli xomashyolar"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='materials')
    material = models.ForeignKey(Material, on_delete=models.CASCADE)
    quantity = models.FloatField()  # 1 dona mahsulot uchun kerakli xomashyo miqdori
    
    def __str__(self):
        return f"{self.product.product_name} - {self.material.material_name}: {self.quantity}"
    
    class Meta:
        unique_together = ['product', 'material']


class Warehouse(models.Model):
    """Omborxona (partiyalar)"""
    material = models.ForeignKey(Material, on_delete=models.CASCADE, related_name='warehouses')
    remainder = models.FloatField()  # Qolgan miqdor
    price = models.DecimalField(max_digits=10, decimal_places=2)  # Narxi
    
    def __str__(self):
        return f"{self.material.material_name} - Qoldiq: {self.remainder}, Narx: {self.price}"
    
    class Meta:
        ordering = ['material', 'price']  # Arzon narx birinchi
        verbose_name_plural = "Warehouses"