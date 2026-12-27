from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.validators import RegexValidator
from django.db import models
from django.db.models import F, Q


class UserManager(BaseUserManager):
    """Tells Django how to create normal users and superusers for our model."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)  # stores a hash, never the real password
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(email, password, **extra_fields)


class AppUser(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    tag = models.CharField(
        max_length=20,
        unique=True,
        validators=[
            RegexValidator(
                regex=r"^[a-z0-9_]{3,20}$",
                message="Tags are 3-20 characters: lowercase letters, numbers and underscores.",
            )
        ],
    )
    display_name = models.CharField(max_length=50)
    home_currency = models.CharField(max_length=3, default="USD")
    reminders_enabled = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(auto_now_add=True)
    
    # Day 5: the shared demo account and its made-up friends. Demo users can only see
    # and deal with each other, never get emails, and are reset every night.
    is_demo = models.BooleanField(default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["tag", "display_name"]

    objects = UserManager()

    def __str__(self):
        return f"@{self.tag}"


class Block(models.Model):
    """
    One user pausing or blocking another.
    PAUSE: the other person can't send you NEW debt requests.
    BLOCK: same as pause, and you're also hidden from their search.
    Existing debts and history are always kept.
    """

    class Level(models.TextChoices):
        PAUSE = "pause", "Paused"
        BLOCK = "block", "Blocked"

    blocker = models.ForeignKey(AppUser, on_delete=models.CASCADE, related_name="blocks_made")
    blocked = models.ForeignKey(AppUser, on_delete=models.CASCADE, related_name="blocks_received")
    level = models.CharField(max_length=5, choices=Level.choices, default=Level.PAUSE)
    reason = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        
        """"
        Q builds a condition, ~ means NOT, and F("blocked") means “the value in this row's blocked column.” Together: you can;t block yourself.
        """
        constraints = [
            models.UniqueConstraint(fields=["blocker", "blocked"], name="unique_block_pair"),
            models.CheckConstraint(condition=~Q(blocker=F("blocked")), name="no_self_block"),
        ]

    def __str__(self):
        return f"{self.blocker} {self.get_level_display().lower()} {self.blocked}"