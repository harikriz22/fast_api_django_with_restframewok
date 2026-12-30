# DRF VIEWS: the main shop API (users, products, cart, orders)
#
# These views run on the Django server, port 8000.
# request.user is the logged-in user. DRF finds it from the token.

from django.contrib.auth import authenticate
from django.db import transaction
from rest_framework import generics, permissions, status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from shop.models import Cart, CartItem, Order, OrderItem, Product
from shop.serializers import (
    AddToCartSerializer,
    CartItemSerializer,
    LoginSerializer,
    OrderSerializer,
    ProductSerializer,
    RegisterSerializer,
)


# ---------------------------------------------------------------
# 1. Register and login
# ---------------------------------------------------------------


class RegisterView(generics.CreateAPIView):
    """POST /api/register/"""

    # CreateAPIView already knows how to: check data -> save -> return 201.
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]  # no login needed here


class LoginView(generics.GenericAPIView):
    """POST /api/login/ -> gives a token"""

    serializer_class = LoginSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)  # wrong data -> 400 error

        # authenticate() checks the username and password.
        # It returns the user, or None if they are wrong.
        user = authenticate(request, **serializer.validated_data)
        if user is None:
            raise ValidationError({"detail": "Wrong username or password"})

        # A token is a long random text that proves who you are.
        # get_or_create: use the old token if there is one, else make a new one.
        token, created = Token.objects.get_or_create(user=user)
        return Response({"user_id": user.id, "token": token.key})


# ---------------------------------------------------------------
# 2. Products
# ---------------------------------------------------------------


class IsAdminOrReadOnly(permissions.BasePermission):
    """Everyone can look at products. Only staff can add or change them."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:  # GET, HEAD, OPTIONS
            return True
        return request.user.is_staff


class ProductViewSet(viewsets.ModelViewSet):
    """
    GET   /api/products/       all products
    POST  /api/products/       add a product (staff only)
    GET   /api/products/{id}/  one product
    PATCH /api/products/{id}/  change a product (staff only)
    """

    # select_related gets each product AND its category in one query.
    # Without it, 100 products would need 101 database queries.
    queryset = Product.objects.select_related("category")
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]
    http_method_names = ["get", "post", "patch", "head", "options"]


# ---------------------------------------------------------------
# 3. Cart
# ---------------------------------------------------------------


def cart_response(cart):
    """Both cart views return the same data, so we write it once."""
    items = cart.items.select_related("product")
    total = sum(item.product.price * item.quantity for item in items)
    return Response(
        {"items": CartItemSerializer(items, many=True).data, "total": total}
    )


class CartView(APIView):
    """GET /api/cart/"""

    def get(self, request):
        cart, created = Cart.objects.get_or_create(user=request.user)
        return cart_response(cart)


class AddToCartView(generics.GenericAPIView):
    """POST /api/cart/add/  with {"product": 1, "quantity": 2}"""

    serializer_class = AddToCartSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.validated_data["product"]
        quantity = serializer.validated_data["quantity"]

        cart, created = Cart.objects.get_or_create(user=request.user)

        # Is this product already in the cart?
        item = CartItem.objects.filter(cart=cart, product=product).first()
        if item is None:
            item = CartItem(cart=cart, product=product, quantity=0)
        item.quantity += quantity

        if item.quantity > product.stock:
            raise ValidationError({"detail": f"Only {product.stock} in stock"})

        item.save()
        return cart_response(cart)


# ---------------------------------------------------------------
# 4. Orders
# ---------------------------------------------------------------


class OrderView(generics.ListAPIView):
    """
    GET  /api/orders/  my orders
    POST /api/orders/  buy everything in my cart (send no data)
    """

    serializer_class = OrderSerializer

    def get_queryset(self):
        # Only this user's orders. Never show another customer's orders.
        # prefetch_related loads all the items together (faster).
        return Order.objects.filter(user=self.request.user).prefetch_related(
            "items__product"
        )

    # atomic = "all or nothing". If any step fails, every change is undone.
    # So we never get a half-finished order.
    @transaction.atomic
    def post(self, request):
        cart, created = Cart.objects.get_or_create(user=request.user)
        cart_items = list(cart.items.all())
        if not cart_items:
            raise ValidationError({"detail": "Your cart is empty"})

        order = Order.objects.create(user=request.user)

        for item in cart_items:
            # select_for_update locks this product until we finish, so two
            # customers can't buy the last piece together.
            # (SQLite ignores this lock. PostgreSQL uses it.)
            product = Product.objects.select_for_update().get(id=item.product_id)

            if product.stock < item.quantity:
                raise ValidationError(
                    {"detail": f"Only {product.stock} left of {product.name}"}
                )

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=item.quantity,
                price=product.price,
            )
            product.stock -= item.quantity
            product.save()
            order.total += product.price * item.quantity

        order.save()
        cart.items.all().delete()  # the cart is empty after buying

        return Response(self.get_serializer(order).data, status.HTTP_201_CREATED)
