# E-commerce backend: Django + DRF + FastAPI

| Part | Port | Work |
| --- | --- | --- |
| Django | 8000 | Database tables and admin page |
| Django REST Framework (DRF) | 8000 | Register, login, products, cart, orders |
| FastAPI | 8001 | Search, compare, recommendations, analytics |

Both servers use the same Django models and the same database.

**Why two API frameworks?** Imagine a company that already has a working Django
and DRF shop. It wants a new recommendation service. It doesn't rewrite the shop.
It adds a small FastAPI service next to it. DRF could do this work too, so FastAPI
is a choice, not a must.

## Set it up (only once)

Open a terminal in this folder (the one with `manage.py`).

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
```

On Mac or Linux, use `source venv/bin/activate` for the second line.

`seed_data` adds products, orders and these users: `arun`, `priya`, `rahul`,
`meena`, `admin`. The password for all of them is `demo12345`. Use them only on
your own computer.

## Run it (two terminals)

Terminal 1, Django and DRF:

```bash
venv\Scripts\activate
python manage.py runserver
```

Terminal 2, FastAPI:

```bash
venv\Scripts\activate
fastapi dev fastapi_service/main.py --port 8001
```

## Try it

Some DRF pages (login, register, add to cart) first show `Method "GET" not allowed`.
That is normal: they only accept POST. Use the form at the bottom of the page.

1. Open http://127.0.0.1:8000/api/products/ to see the products from DRF.
2. Open http://127.0.0.1:8000/api/login/ and log in as `arun`. Copy the `token`
   and note the `user_id`.
3. Open http://127.0.0.1:8001/docs, press **Authorize** and paste the token.
   The token came from DRF, and FastAPI accepts it.
4. Run `/fastapi/recommendations/{customer_id}` with Arun's `user_id`. Arun bought
   a laptop, so he sees what other laptop buyers bought.
5. Run `/fastapi/analytics/products`. You get "Staff only", because Arun is a
   customer. Log in as `admin`, authorize with that token, and it works.
6. Go to http://127.0.0.1:8000/api/products/ and use **Log in** (top right) as
   `arun`. Then open `/api/cart/add/` to add a Wireless Mouse, and
   `/api/orders/` to POST an order.
7. Run the recommendations again. The mouse is gone, because Arun has it now.
   DRF saved the order, and FastAPI could see it at once.

## Files to read, in order

1. `shop/models.py`: the tables
2. `shop/serializers.py`, `shop/views.py`, `shop/urls.py`: the DRF API
3. `fastapi_service/django_setup.py`: starts Django inside FastAPI
4. `fastapi_service/schemas.py`, `fastapi_service/main.py`: the FastAPI endpoints
5. `fastapi_service/services.py`: the recommendation and analytics logic
6. `fastapi_service/auth.py`: one login for both APIs

## All endpoints

DRF, port 8000:

| Method | URL | Who | Work |
| --- | --- | --- | --- |
| POST | `/api/register/` | Everyone | Create an account |
| POST | `/api/login/` | Everyone | Get a token |
| GET | `/api/products/` | Everyone | All products |
| POST | `/api/products/` | Staff | Add a product |
| GET | `/api/products/{id}/` | Everyone | One product |
| PATCH | `/api/products/{id}/` | Staff | Change a product |
| POST | `/api/cart/add/` | Logged in | Add to cart |
| GET | `/api/cart/` | Logged in | See my cart |
| POST | `/api/orders/` | Logged in | Buy everything in my cart |
| GET | `/api/orders/` | Logged in | See my orders |

FastAPI, port 8001:

| Method | URL | Who | Work |
| --- | --- | --- | --- |
| GET | `/fastapi/search?q=keyboard` | Everyone | Search and filter |
| GET | `/fastapi/products/compare?ids=4,5` | Everyone | Compare products |
| GET | `/fastapi/recommendations/{customer_id}` | That customer, or staff | Suggestions |
| GET | `/fastapi/analytics/products` | Staff | Sales report |

In Postman, send the token in this header: `Authorization: Bearer <token>`
