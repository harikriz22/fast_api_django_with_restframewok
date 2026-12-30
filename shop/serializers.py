# DRF SERIALIZERS
#
# A serializer does the same job in DRF that a Pydantic schema does in FastAPI:
#   1. checks the data coming in
#   2. turns Django objects into JSON going out

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from shop.models import CartItem, Order, OrderItem, Product


# ---------------------------------------------------------------
# Users
# ---------------------------------------------------------------


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,  # accept the password, but never send it back
        validators=[validate_password],  # Django's rules: not too short, etc.
        style={"input_type": "password"},  # hide the letters in the browser form
    )

    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]

    def create(self, validated_data):
        # create_user() hashes (scrambles) the password before saving it.
        # User.objects.create() would save the plain password. Never do that!
        return User.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(style={"input_type": "password"})


# ---------------------------------------------------------------
# Products
# ---------------------------------------------------------------


class ProductSerializer(serializers.ModelSerializer):
    # "category" is the id (used when adding a product).
    # "category_name" is extra text for the person reading the response.
    category_name = serializers.CharField(read_only=True)

    class Meta:
        model = Product
        fields = ["id", "name", "category", "category_name", "price", "stock"]


# ---------------------------------------------------------------
# Cart
# ---------------------------------------------------------------


class AddToCartSerializer(serializers.Serializer):
    # PrimaryKeyRelatedField: the user sends an id, and we get the Product
    # object. If the id doesn't exist, DRF sends an error for us.
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())
    quantity = serializers.IntegerField(min_value=1, max_value=100, default=1)


class CartItemSerializer(serializers.ModelSerializer):
    # source="product.name" means: read this value from item.product.name
    product_name = serializers.CharField(source="product.name")
    price = serializers.DecimalField(
        source="product.price", max_digits=10, decimal_places=2
    )

    class Meta:
        model = CartItem
        fields = ["product", "product_name", "price", "quantity"]


# ---------------------------------------------------------------
# Orders
# ---------------------------------------------------------------


class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name")

    class Meta:
        model = OrderItem
        fields = ["product", "product_name", "price", "quantity"]


class OrderSerializer(serializers.ModelSerializer):
    # A serializer inside a serializer: each order shows its list of items.
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ["id", "total", "created_at", "items"]
        read_only_fields = ["total"]  # we calculate it, the user can't send it
