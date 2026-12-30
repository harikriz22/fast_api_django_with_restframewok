# SERVICES: the "thinking" part of this API.
#
# main.py handles URLs. This file handles the logic.
# Keeping them apart makes both files easier to read.

from django.db.models import Count, Sum

from shop.models import Order, OrderItem, Product


def get_top_selling(limit: int = 5):
    """Products with the most units sold."""
    return (
        Product.objects
        # annotate adds a new value to every product.
        # Sum("orderitem__quantity") = add up the quantity of all its orders.
        .annotate(units_sold=Sum("orderitem__quantity"))
        .filter(units_sold__gt=0)  # skip products that were never sold
        .order_by("-units_sold", "name")[:limit]  # "-" = biggest first
    )


def get_analytics() -> dict:
    return {
        "total_products": Product.objects.count(),
        "total_orders": Order.objects.count(),
        "top_selling_products": get_top_selling(),
    }


def get_recommendations(customer_id: int, limit: int = 5) -> list[dict]:
    """
    Suggest products, using simple rules (no machine learning).

    Example: Arun bought a Laptop. Priya also bought a Laptop, and a Mouse.
    So we suggest the Mouse to Arun.
    """
    # Step 1: which products did this customer buy?
    # values_list(..., flat=True) gives only the ids: [1, 4, 7]
    my_product_ids = list(
        OrderItem.objects.filter(order__user_id=customer_id).values_list(
            "product_id", flat=True
        )
    )

    # Step 2: which OTHER customers bought any of those products?
    similar_customer_ids = list(
        Order.objects.filter(items__product_id__in=my_product_ids)
        .exclude(user_id=customer_id)
        .values_list("user_id", flat=True)
        .distinct()  # each customer only once
    )

    # Step 3: what else did those customers buy?
    products = (
        Product.objects.filter(
            orderitem__order__user_id__in=similar_customer_ids,
            stock__gt=0,  # don't suggest something we can't sell
        )
        .exclude(id__in=my_product_ids)  # don't suggest what they already have
        # Count how many different similar customers bought each product.
        .annotate(buyers=Count("orderitem__order__user", distinct=True))
        .order_by("-buyers", "name")[:limit]
    )
    result = [
        {
            "product_id": product.id,
            "product": product.name,
            "price": product.price,
            "reason": f"Bought by {product.buyers} customer(s) with similar purchases",
        }
        for product in products
    ]

    # Step 4: a new customer has no orders, so the list is empty.
    # In that case, suggest the popular products.
    if not result:
        result = [
            {
                "product_id": product.id,
                "product": product.name,
                "price": product.price,
                "reason": "Popular in our shop",
            }
            for product in get_top_selling()
            if product.stock > 0 and product.id not in my_product_ids
        ]

    return result
