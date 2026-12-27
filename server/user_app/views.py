from django.contrib.auth import authenticate
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status as s
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from .cookies import clear_auth_cookies, set_auth_cookies, tokens_for
from .models import AppUser, Block
from .serializers import AppUserSerializer, BlockSerializer, PublicProfileSerializer




""""
Step 5: user_app/views.py
These views handle everything about people: signing up, logging in and out, keeping the session alive, your account, finding friends, and pausing or blocking.
"""



class AuthenticatedView(APIView):
    """Base class, every view that inherits it needs a logged-in user."""

    permission_classes = [IsAuthenticated]


class PublicView(APIView):
    """For register, login and refresh: no login needed, and stale cookies are ignored."""

    authentication_classes = []
    permission_classes = [AllowAny]


# ---------------------------------------------------------------------------
# Auth: register, log in, refresh, log out
# ---------------------------------------------------------------------------

class Register(PublicView):
    def post(self, request):
        ser = AppUserSerializer(data=request.data)
        ser.is_valid(raise_exception=True)  # 400 with field errors if anything is wrong
        user = ser.save()
        access, refresh = tokens_for(user)
        response = Response({"user": AppUserSerializer(user).data}, status=s.HTTP_201_CREATED)
        return set_auth_cookies(response, access, refresh)


class LogIn(PublicView):
    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")
        if not email or not password:
            return Response(
                {"detail": "Email and password are both required."},
                status=s.HTTP_400_BAD_REQUEST,
            )
        user = authenticate(request, email=email, password=password)
        if not user:
            return Response(
                {"detail": "No user matches that email and password."},
                status=s.HTTP_401_UNAUTHORIZED,
            )
        access, refresh = tokens_for(user)
        response = Response({"user": AppUserSerializer(user).data}, status=s.HTTP_200_OK)
        return set_auth_cookies(response, access, refresh)


class Refresh(PublicView):
    """Trades the refresh cookie for a new access cookie (and a new refresh cookie)."""

    def post(self, request):
        raw_refresh = request.COOKIES.get("refresh")
        if not raw_refresh:
            return Response({"detail": "No refresh token."}, status=s.HTTP_401_UNAUTHORIZED)
        ser = TokenRefreshSerializer(data={"refresh": raw_refresh})
        try:
            ser.is_valid(raise_exception=True)
        except TokenError:
            return clear_auth_cookies(
                Response({"detail": "Session expired. Please log in again."}, status=s.HTTP_401_UNAUTHORIZED)
            )
        jwt = ser.validated_data  # {"access": "...", "refresh": "..."} because rotation is on
        response = Response(status=s.HTTP_204_NO_CONTENT)
        return set_auth_cookies(response, jwt["access"], jwt["refresh"])



class DemoLogIn(PublicView):
    """
    Day 5: POST /api/v1/auth/demo/  ->  the "Try the demo" button.
    Logs the visitor in as the shared demo account, with no password to share.
    """

    def post(self, request):
        from debt_app.demo import DEMO_TAG, reset_demo  # imported here: debt_app needs user_app first

        user = AppUser.objects.filter(tag=DEMO_TAG, is_demo=True).first() or reset_demo()
        access, refresh = tokens_for(user)
        response = Response({"user": AppUserSerializer(user).data}, status=s.HTTP_200_OK)
        return set_auth_cookies(response, access, refresh)


class LogOut(AuthenticatedView):
    def post(self, request):
        raw_refresh = request.COOKIES.get("refresh")
        if raw_refresh:
            try:
                RefreshToken(raw_refresh).blacklist()  # this refresh token can never be used again
            except TokenError:
                pass  # already expired or blacklisted: the user ends up logged out either way
        return clear_auth_cookies(Response(status=s.HTTP_204_NO_CONTENT))


# ---------------------------------------------------------------------------
# Your account, and finding other people
# ---------------------------------------------------------------------------

class Me(AuthenticatedView):
    def get(self, request):
        return Response(AppUserSerializer(request.user).data, status=s.HTTP_200_OK)

    def patch(self, request):
        # Day 5: everyone shares the demo account, so nobody may lock the others out of it.
        changes_login = "password" in request.data or request.data.get("email", request.user.email) != request.user.email
        if request.user.is_demo and changes_login:
            return Response(
                {"detail": "The demo account's email and password can't be changed. Sign up for your own account."},
                status=s.HTTP_400_BAD_REQUEST,
            )
        ser = AppUserSerializer(request.user, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data, status=s.HTTP_200_OK)


class SearchUsers(AuthenticatedView):
    """GET /api/v1/users/?tag=sa  ->  people whose @tag starts with "sa"."""

    def get(self, request):
        tag = request.query_params.get("tag", "").strip().lstrip("@").lower()
        if len(tag) < 2:
            return Response(
                {"tag": ["Type at least 2 characters of the @tag."]},
                status=s.HTTP_400_BAD_REQUEST,
            )
        people = (
            # AppUser.objects.filter(tag__startswith=tag, is_active=True)
            # .exclude(id=request.user.id)
            # Day 5: demo users only find demo users, real users only find real users.
            AppUser.objects.filter(tag__startswith=tag, is_active=True, is_demo=request.user.is_demo)
            # Hide anyone who BLOCKED me (pause does not hide them).
            .exclude(Q(blocks_made__blocked=request.user) & Q(blocks_made__level=Block.Level.BLOCK))
            .order_by("tag")[:10]
        )
        return Response(PublicProfileSerializer(people, many=True).data, status=s.HTTP_200_OK)


# ---------------------------------------------------------------------------
# Pause / Block: full CRUD, always scoped to request.user
# ---------------------------------------------------------------------------

class AllBlocks(AuthenticatedView):
    def get(self, request):
        blocks = request.user.blocks_made.select_related("blocked").order_by("-created_at")
        return Response(BlockSerializer(blocks, many=True).data, status=s.HTTP_200_OK)

    def post(self, request):
        ser = BlockSerializer(data=request.data, context={"request": request})
        ser.is_valid(raise_exception=True)
        ser.save(blocker=request.user)
        return Response(ser.data, status=s.HTTP_201_CREATED)


class ABlock(AuthenticatedView):
    def get_block(self, request, id):
        # Only YOUR blocks: anyone else's id is a 404, as if it didn't exist.
        return get_object_or_404(request.user.blocks_made.all(), id=id)

    def get(self, request, id):
        return Response(BlockSerializer(self.get_block(request, id)).data, status=s.HTTP_200_OK)

    def patch(self, request, id):
        block = self.get_block(request, id)
        data = {k: v for k, v in request.data.items() if k in ("level", "reason")}
        ser = BlockSerializer(block, data=data, partial=True, context={"request": request})
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data, status=s.HTTP_200_OK)

    def delete(self, request, id):
        self.get_block(request, id).delete()
        return Response(status=s.HTTP_204_NO_CONTENT)