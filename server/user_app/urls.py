from django.urls import path

from .views import ABlock, AllBlocks, LogIn, LogOut, Me, Refresh, Register, SearchUsers, DemoLogIn

urlpatterns = [
    path("auth/register/", Register.as_view(), name="register"),
    path("auth/login/", LogIn.as_view(), name="login"),
    path("auth/refresh/", Refresh.as_view(), name="refresh"),
    path("auth/logout/", LogOut.as_view(), name="logout"),
    path("auth/demo/", DemoLogIn.as_view(), name="demo_login"),  # Day 5
    path("users/me/", Me.as_view(), name="me"),
    path("users/", SearchUsers.as_view(), name="search_users"),
    path("blocks/", AllBlocks.as_view(), name="all_blocks"),
    path("blocks/<int:id>/", ABlock.as_view(), name="a_block"),
]