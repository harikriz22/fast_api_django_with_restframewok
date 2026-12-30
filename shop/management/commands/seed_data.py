# SAMPLE DATA
#
# Run with:  python manage.py seed_data
#
# Django finds this command because of the folder names management/commands.
# The file name (seed_data) becomes the command name.
#
# These users and passwords are only for learning on your own computer.

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction

from shop.models import Category, Order, OrderItem, Product

PASSWORD = "demo12345"

# category -> list of (name, price, stock)
PRODUCTS = {
    "Computers": [("Laptop", 55000, 10), ("Monitor", 12000, 15)],
    "Accessories": [
        ("Wireless Mouse", 800, 50),
        ("Mechanical Keyboard", 3500, 30),
        ("Basic Keyboard", 600, 40),
        ("Laptop Bag", 1500, 25),
    ],
    "Audio": [("Headphones", 2500, 20), ("Bluetooth Speaker", 1800, 0)],
}

# username -> list of (product name, quantity)
# Arun, Priya and Rahul all bought a Laptop, so they are "similar customers".
ORDERS = {
    "arun": [("Laptop", 1)],
    "priya": [("Laptop", 1), ("Wireless Mouse", 2), ("Laptop Bag", 1)],
    "rahul": [("Laptop", 1), ("Wireless Mouse", 1), ("Mechanical Keyboard", 1)],
    "meena": [("Headphones", 3)],
}


class Command(BaseCommand):
    help = "Add sample products, users and orders"

    @transaction.atomic
    def handle(self, *args, **options):
        # Don't add the same data twice.
        if Product.objects.exists():
            self.stdout.write("There are products already. Nothing was added.")
            return

        for category_name, products in PRODUCTS.items():
            category = Category.objects.create(name=category_name)
            for name, price, stock in products:
                Product.objects.create(
                    name=name, category=category, price=price, stock=stock
                )

        for username, items in ORDERS.items():
            user = User.objects.create_user(username, password=PASSWORD)
            order = Order.objects.create(user=user)
            for product_name, quantity in items:
                product = Product.objects.get(name=product_name)
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    price=product.price,
                )
                order.total += product.price * quantity
            order.save()

        # A superuser can open the admin page and use the staff endpoints.
        User.objects.create_superuser("admin", password=PASSWORD)

        self.stdout.write("Sample data added.")
        self.stdout.write(f"Users: {', '.join(ORDERS)}, admin")
        self.stdout.write(f"Password for all of them: {PASSWORD}")
