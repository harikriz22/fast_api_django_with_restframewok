# FASTAPI SERVICE: search, compare, recommendations, analytics
#
# This runs on its own server, port 8001. DRF runs on port 8000.
# Both use the same models and the same database:
#
#   Browser / App
#      |--> Django + DRF (8000): users, products, cart, orders --|
#      |                                                         |--> Database
#      |--> FastAPI (8001): search, recommendations, analytics --|
#
# We use "def", not "async def", because our Django ORM calls are synchronous.

# This import must be first. It starts Django.
from fastapi_service import django_setup  # noqa: F401, I001

from decimal import Decimal
from typing import Literal

from django.contrib.auth.models import User
from fastapi import Depends, FastAPI, HTTPException

from fastapi_service import services
from fastapi_service.auth import get_current_user, get_staff_user
from fastapi_service.schemas import (
    AnalyticsOut,
    CompareOut,
    ProductOut,
    RecommendationsOut,
)
from shop.models import Product

app = FastAPI(title="Product Intelligence Service")


@app.get("/")
def home():
    return {"message": "FastAPI service is running. Open /docs to test it."}


# ---------------------------------------------------------------
# 1. Search (no login needed)
# ---------------------------------------------------------------
# These arguments are not in the URL path, so FastAPI reads them as
# QUERY PARAMETERS, the part after "?":
#   /fastapi/search?q=keyboard&max_price=1000&sort=price
#
# All of them have a default value, so all of them are optional.


@app.get("/fastapi/search", response_model=list[ProductOut])
def search_products(
    q: str = "",
    category: str | None = None,
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
    in_stock: bool = False,
    # Literal = only these values are allowed. Anything else gives a 422 error.
    sort: Literal["name", "price", "-price"] = "name",
):
    # Start with all products, then add one filter at a time.
    # Django doesn't run the query yet. It waits until we need the data.
    products = Product.objects.select_related("category")

    if q:
        # icontains = contains this text; capital or small letters both match
        products = products.filter(name__icontains=q)
    if category:
        # category__name = go to the Category table and check its name
        # iexact = the same text; capital or small letters both match
        products = products.filter(category__name__iexact=category)
    if min_price is not None:
        products = products.filter(price__gte=min_price)  # gte is >=
    if max_price is not None:
        products = products.filter(price__lte=max_price)  # lte is <=
    if in_stock:
        products = products.filter(stock__gt=0)  # gt is >

    # "price" = low to high, "-price" = high to low
    return products.order_by(sort)


# ---------------------------------------------------------------
# 2. Compare products (no login needed)
# ---------------------------------------------------------------


@app.get("/fastapi/products/compare", response_model=CompareOut)
def compare_products(ids: str):
    # "ids" has no default value, so it is required. Example: ?ids=1,2,3
    # It arrives as the text "1,2,3". We turn it into the list [1, 2, 3].
    try:
        id_list = [int(value) for value in ids.split(",")]
    except ValueError:
        raise HTTPException(status_code=400, detail="Use numbers, like ids=1,2,3")

    products = list(
        Product.objects.select_related("category")
        .filter(id__in=id_list)
        .order_by("price")
    )

    # set() removes repeated ids. If we found fewer products than the user
    # asked for, some of the ids don't exist.
    if len(products) != len(set(id_list)):
        raise HTTPException(status_code=404, detail="Some products were not found")

    # The list is sorted by price, so the first one is the cheapest.
    return {"products": products, "cheapest": products[0].name}


# ---------------------------------------------------------------
# 3. Recommendations (login needed)
# ---------------------------------------------------------------


@app.get(
    "/fastapi/recommendations/{customer_id}", response_model=RecommendationsOut
)
def recommend_products(
    customer_id: int,
    user: User = Depends(get_current_user),  # checks the token first
):
    # Buying history is private: customers can see only their own page.
    if user.id != customer_id and not user.is_staff:
        raise HTTPException(status_code=403, detail="This is not your account")

    if not User.objects.filter(id=customer_id).exists():
        raise HTTPException(status_code=404, detail="Customer not found")

    return {
        "customer_id": customer_id,
        "recommendations": services.get_recommendations(customer_id),
    }


# ---------------------------------------------------------------
# 4. Analytics (staff only)
# ---------------------------------------------------------------
# We only need the staff check here, not the user object. So we put Depends
# in the decorator instead of in the function.


@app.get(
    "/fastapi/analytics/products",
    response_model=AnalyticsOut,
    dependencies=[Depends(get_staff_user)],
)
def product_analytics():
    return services.get_analytics()
