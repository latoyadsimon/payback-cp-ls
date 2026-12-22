from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken


def tokens_for(user):
    """Makes a brand-new token pair for a user who just registered or logged in."""
    refresh = RefreshToken.for_user(user)
    return str(refresh.access_token), str(refresh)


def set_auth_cookies(response, access, refresh):
    """Puts both tokens on the response as HttpOnly cookies (JavaScript can't read them)."""
    jwt = settings.SIMPLE_JWT
    for name, value, lifetime in [
        ("access", access, jwt["ACCESS_TOKEN_LIFETIME"]),
        ("refresh", refresh, jwt["REFRESH_TOKEN_LIFETIME"]),
    ]:
        response.set_cookie(
            name,
            value,
            max_age=int(lifetime.total_seconds()),
            httponly=True,  # invisible to JavaScript
            secure=settings.AUTH_COOKIE_SECURE,  # HTTPS-only in production
            samesite="Lax",  # not sent with forms posted from other websites
        )
    return response


def clear_auth_cookies(response):
    response.delete_cookie("access", samesite="Lax")
    response.delete_cookie("refresh", samesite="Lax")
    return response