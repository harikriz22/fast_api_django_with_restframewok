# URLs of the shop API. All of them start with /api/ (see config/urls.py).

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from shop import views

# The router creates the product URLs for us:
#   /api/products/  and  /api/products/{id}/
router = DefaultRouter()
router.register("products", views.ProductViewSet)

urlpatterns = [
    path("register/", views.RegisterView.as_view()),
    path("login/", views.LoginView.as_view()),
    path("cart/", views.CartView.as_view()),
    path("cart/add/", views.AddToCartView.as_view()),
    path("orders/", views.OrderView.as_view()),
    path("", include(router.urls)),
]
