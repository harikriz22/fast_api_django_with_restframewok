# DATABASE TABLES
#
# Both DRF and FastAPI use these same models, so we write them only once.
#
#   Category --< Product
#   User ---- Cart --< CartItem >-- Product
#   User --< Order --< OrderItem >-- Product
#
#   "--<" means "one has many". Example: one Category has many Products.
#
# We don't create a User model, because Django already has one.

from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name_plural = "categories"  # the admin would show "Categorys"

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=200)

    # PROTECT = a category can't be deleted while it still has products.
    category = models.ForeignKey(Category, on_delete=models.PROTECT)

    # Use DecimalField for money. FloatField makes small rounding mistakes.
    price = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    stock = models.PositiveIntegerField(default=0)  # how many are left

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name

    @property
    def category_name(self):
        # Lets us write product.category_name. DRF and FastAPI both use it.
        return self.category.name


class Cart(models.Model):
    # OneToOne = each user has exactly one cart.
    # CASCADE = if the user is deleted, delete the cart too.
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    def __str__(self):
        return f"Cart of {self.user.username}"


class CartItem(models.Model):
    # related_name="items" lets us write cart.items.all()
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        # The same product can't appear twice in one cart.
        # Adding it again increases the quantity instead.
        constraints = [
            models.UniqueConstraint(
                fields=["cart", "product"], name="one_row_per_product_in_cart"
            )
        ]

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)  # filled automatically

    class Meta:
        ordering = ["-id"]  # newest order first

    def __str__(self):
        return f"Order {self.id} by {self.user.username}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()

    # We copy the price here. If the product price changes next month,
    # old orders must still show what the customer really paid.
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"
