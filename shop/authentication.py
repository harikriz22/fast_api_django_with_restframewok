# DRF normally expects this header:   Authorization: Token abc123
# FastAPI normally expects this one:  Authorization: Bearer abc123
#
# We change DRF to "Bearer", so ONE token and ONE header work in both APIs.

from rest_framework.authentication import TokenAuthentication


class BearerTokenAuthentication(TokenAuthentication):
    keyword = "Bearer"
