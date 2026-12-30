# PYDANTIC SCHEMAS: the shape of the JSON that FastAPI sends back.
#
# This service only READS data, so we only need response schemas.

from pydantic import BaseModel


class ProductOut(BaseModel):
    id: int
    name: str
    category_name: str
    price: float
    stock: int

    # Lets Pydantic read Django objects (product.name, product.price, ...).
    model_config = {"from_attributes": True}


class CompareOut(BaseModel):
    products: list[ProductOut]
    cheapest: str  # name of the cheapest product


class Recommendation(BaseModel):
    product_id: int
    product: str
    price: float
    reason: str


class RecommendationsOut(BaseModel):
    customer_id: int
    recommendations: list[Recommendation]  # a list of the schema above


class TopProduct(BaseModel):
    name: str
    units_sold: int

    model_config = {"from_attributes": True}


class AnalyticsOut(BaseModel):
    total_products: int
    total_orders: int
    top_selling_products: list[TopProduct]
