from django.http import JsonResponse

def home(request):
    return JsonResponse({
        "message": "Добро пожаловать в API систему аутентификации",
        "endpoints": {
            "auth": {
                "register": "POST /api/auth/register/",
                "login": "POST /api/auth/login/",
                "profile": "GET/PUT/DELETE /api/auth/profile/",
                "logout": "POST /api/auth/logout/"
            },
            "business": {
                "products": "GET /api/business/products/",
                "create_product": "POST /api/business/products/create/",
                "orders": "GET /api/business/orders/",
                "create_order": "POST /api/business/orders/create/",
                "admin_only": "GET /api/business/admin-only/"
            }
        }
    })
