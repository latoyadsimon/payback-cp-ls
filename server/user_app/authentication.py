from rest_framework_simplejwt.authentication import JWTAuthentication


class CookieAuthentication(JWTAuthentication):
    """
    Simple JWT normally reads the token from the "Authorization: Bearer ..." header.
    Payback keeps the token in an HttpOnly cookie named "access" instead, so
    JavaScript (and any malicious script) can never read it.
    """

    def authenticate(self, request):
        raw_token = request.COOKIES.get("access")
        if not raw_token:
            return None  # no cookie: not logged in (DRF answers 401)
        validated_token = self.get_validated_token(raw_token)  # 401 if expired or fake
        return self.get_user(validated_token), validated_token