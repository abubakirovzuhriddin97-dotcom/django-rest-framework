from .models import Product, Warehouse, ProductMaterial
from collections import defaultdict
from decimal import Decimal

def calculate_materials_required(products_data):
    """
    Mahsulotlar uchun kerakli xomashyolarni hisoblash
    """
    result = []
    
    # 1. Barcha mahsulotlar uchun kerakli xomashyolarni yig'ish
    all_required_materials = []
    
    for item in products_data:
        product_code = item['product_code']
        requested_qty = item['quantity']
        
        try:
            product = Product.objects.get(product_code=product_code)
        except Product.DoesNotExist:
            continue
        
        # Mahsulot uchun kerakli xomashyolar
        product_materials = ProductMaterial.objects.filter(product=product).select_related('material')
        
        product_result = {
            'product_name': product.product_name,
            'product_qty': requested_qty,
            'product_materials': []
        }
        
        # Har bir xomashyo uchun kerakli umumiy miqdorni hisoblash
        for pm in product_materials:
            total_required = pm.quantity * requested_qty
            
            all_required_materials.append({
                'product_name': product.product_name,
                'product_qty': requested_qty,
                'material_name': pm.material.material_name,
                'material_id': pm.material.id,
                'required_qty': total_required,
                'product_result': product_result
            })
        
        result.append(product_result)
    
    # 2. Xomashyolar bo'yicha guruhlash va ombordan olish
    # Barcha xomashyolarni material bo'yicha guruhlash
    materials_by_type = defaultdict(list)
    for req in all_required_materials:
        materials_by_type[req['material_id']].append(req)
    
    # 3. Har bir xomashyo turi uchun ombordan olishni hisoblash
    for material_id, requirements in materials_by_type.items():
        # Ombor partiyalarini olish (narxi bo'yicha tartiblangan)
        warehouses = Warehouse.objects.filter(
            material_id=material_id,
            remainder__gt=0
        ).order_by('price', 'id')
        
        # Barcha talablarni birlashtirish
        total_required = sum(req['required_qty'] for req in requirements)
        
        # Ombor partiyalaridan olish
        warehouse_allocations = []
        remaining_to_allocate = total_required
        
        for warehouse in warehouses:
            if remaining_to_allocate <= 0:
                break
            
            take_from_this = min(warehouse.remainder, remaining_to_allocate)
            
            warehouse_allocations.append({
                'warehouse_id': warehouse.id,
                'material_name': warehouse.material.material_name,
                'qty': take_from_this,
                'price': warehouse.price,
                'remaining_in_warehouse': warehouse.remainder - take_from_this
            })
            
            remaining_to_allocate -= take_from_this
        
        # Agar yetarli bo'lmasa, null qo'shamiz
        if remaining_to_allocate > 0:
            warehouse_allocations.append({
                'warehouse_id': None,
                'material_name': requirements[0]['material_name'],
                'qty': remaining_to_allocate,
                'price': None,
                'remaining_in_warehouse': 0
            })
        
        # 4. Har bir mahsulotga allocationlarni taqsimlash
        allocated_index = 0
        for req in requirements:
            material_qty_for_product = req['required_qty']
            taken_for_product = 0
            
            while taken_for_product < material_qty_for_product and allocated_index < len(warehouse_allocations):
                allocation = warehouse_allocations[allocated_index]
                
                # Bu allocationdan qancha olish mumkin
                available_from_this = allocation['qty']
                need_from_this = material_qty_for_product - taken_for_product
                take_from_this = min(available_from_this, need_from_this)
                
                req['product_result']['product_materials'].append({
                    'warehouse_id': allocation['warehouse_id'],
                    'material_name': allocation['material_name'],
                    'qty': take_from_this,
                    'price': allocation['price']
                })
                
                # Allocationdan olingan qismini ayirish
                allocation['qty'] -= take_from_this
                taken_for_product += take_from_this
                
                # Agar allocation tugagan bo'lsa, keyingisiga o'tish
                if allocation['qty'] == 0:
                    allocated_index += 1
    
    return result