from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from .models import Product, Order
from django.shortcuts import get_object_or_404

@method_decorator(csrf_exempt, name='dispatch')
class ProductListView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        products = Product.objects.all()
        data = [
            {
                "id": p.id,
                "name": p.name,
                "price": float(p.price),
                "stock": p.stock,
                "created_by": p.created_by.email if p.created_by else "System",
                "created_at": p.created_at.strftime("%Y-%m-%d %H:%M:%S") if p.created_at else None
            }
            for p in products
        ]
        return Response(data)

@method_decorator(csrf_exempt, name='dispatch')
class CreateProductView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        if not request.user.is_superuser and not request.user.is_staff:
            return Response(
                {"error": "У вас недостаточно прав для создания товаров"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        name = request.data.get('name')
        price = request.data.get('price')
        stock = request.data.get('stock', 0)
        
        if not name or not price:
            return Response(
                {"error": "Название и цена товара обязательны"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        product = Product.objects.create(
            name=name,
            price=price,
            stock=stock,
            created_by=request.user
        )
        
        return Response(
            {
                "message": f"Товар '{product.name}' создан",
                "product": {
                    "id": product.id,
                    "name": product.name,
                    "price": float(product.price),
                    "stock": product.stock,
                    "created_by": product.created_by.email if product.created_by else "System"
                }
            },
            status=status.HTTP_201_CREATED
        )

@method_decorator(csrf_exempt, name='dispatch')
class OrderListView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        orders = Order.objects.filter(user=request.user)
        data = [
            {
                "id": o.id,
                "product_name": o.product.name if o.product else "Удалённый товар",
                "quantity": o.quantity,
                "total": float(o.total) if o.total else 0,
                "status": o.status,
                "created_at": o.created_at.strftime("%Y-%m-%d %H:%M:%S") if o.created_at else None
            }
            for o in orders
        ]
        return Response(data)

@method_decorator(csrf_exempt, name='dispatch')
class CreateOrderView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        product_id = request.data.get('product_id')
        quantity = request.data.get('quantity', 1)
        
        if not product_id:
            return Response(
                {"error": "ID товара обязателен"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        product = get_object_or_404(Product, id=product_id)
        
        if product.stock < quantity:
            return Response(
                {"error": f"Недостаточно товара. В наличии: {product.stock}"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        total = float(product.price) * quantity
        
        order = Order.objects.create(
            user=request.user,
            product=product,
            quantity=quantity,
            total=total,
            status='pending'
        )
        
        product.stock -= quantity
        product.save()
        
        return Response({
            "message": "Заказ создан",
            "order": {
                "id": order.id,
                "product": product.name,
                "quantity": quantity,
                "total": total,
                "status": order.status
            }
        }, status=status.HTTP_201_CREATED)

@method_decorator(csrf_exempt, name='dispatch')
class AdminOnlyView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        if not request.user.is_superuser:
            return Response(
                {"error": "Доступ только для администраторов"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        users_count = request.user.__class__.objects.count()
        products_count = Product.objects.count()
        orders_count = Order.objects.count()
        
        return Response({
            "message": "Добро пожаловать, администратор!",
            "stats": {
                "users_count": users_count,
                "products_count": products_count,
                "orders_count": orders_count
            }
        })
