# LOGIN CHECK FOR FASTAPI
#
# The user logs in with DRF (/api/login/) and gets a token.
# DRF saves that token in the database. FastAPI uses the same database,
# so it can check the same token. No second login is needed.
#
# These functions are "dependencies". When an endpoint says
#   user: User = Depends(get_current_user)
# FastAPI runs get_current_user first and gives the result to the endpoint.

from django.contrib.auth.models import User
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from rest_framework.authtoken.models import Token

# Reads the header "Authorization: Bearer <token>".
# It also adds the "Authorize" button to the /docs page.
bearer = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
) -> User:
    """Find the user who owns this token."""
    token = (
        Token.objects.select_related("user")
        .filter(key=credentials.credentials, user__is_active=True)
        .first()
    )
    if token is None:
        # 401 = we don't know who you are
        raise HTTPException(status_code=401, detail="Invalid token")
    return token.user


def get_staff_user(user: User = Depends(get_current_user)) -> User:
    """Same as above, but the user must also be staff."""
    # One dependency can use another one. The token is already checked here.
    if not user.is_staff:
        # 403 = we know who you are, but you are not allowed
        raise HTTPException(status_code=403, detail="Staff only")
    return user
