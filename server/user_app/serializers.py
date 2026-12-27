from rest_framework import serializers

from debt_app.honesty import honesty_for

from .models import AppUser, Block


class AppUserSerializer(serializers.ModelSerializer):
    """Your own account: used by register, login, and GET/PATCH users/me/."""

    class Meta:
        model = AppUser
        fields = ["id", "email", "password", "tag", "display_name", "home_currency", "reminders_enabled", "is_demo"]
        extra_kwargs = {"password": {"write_only": True}}
        read_only_fields = ["is_demo"]

    def validate_tag(self, value):
        # Day 5: "demo..." tags belong to the demo account and its made-up friends.
        if value.startswith("demo"):
            raise serializers.ValidationError("Tags starting with \"demo\" are reserved.")
        return value

    def validate_home_currency(self, value):
        value = value.upper()
        if len(value) != 3 or not value.isalpha():
            raise serializers.ValidationError("Use a 3-letter currency code like USD or EUR.")
        return value

    def create(self, validated_data):
        email = validated_data.pop("email")
        password = validated_data.pop("password")
        return AppUser.objects.create_user(email, password, **validated_data)

    def update(self, user, validated_data):
        new_password = validated_data.pop("password", None)
        if new_password:
            user.set_password(new_password)  # hash it, never store it raw
        return super().update(user, validated_data)


class PublicProfileSerializer(serializers.ModelSerializer):
    """
    What other people may see about you: no email, no settings.
    The honesty rating is included because this serializer is only used when
    someone is deciding whether to lend to you (search, debt requests).
    """

    honesty = serializers.SerializerMethodField()

    class Meta:
        model = AppUser
        fields = ["tag", "display_name", "honesty"]

    def get_honesty(self, user):
        return honesty_for(user)


class BlockSerializer(serializers.ModelSerializer):
    # Write the person's @tag; read back their public name too.
    blocked_tag = serializers.SlugRelatedField(
        source="blocked", slug_field="tag", queryset=AppUser.objects.all()
    )
    blocked_name = serializers.CharField(source="blocked.display_name", read_only=True)

    class Meta:
        model = Block
        fields = ["id", "blocked_tag", "blocked_name", "level", "reason", "created_at"]
        read_only_fields = ["created_at"]

    def validate_blocked_tag(self, blocked):
        me = self.context["request"].user
        if blocked == me:
            raise serializers.ValidationError("You can't block yourself.")
        if blocked.is_demo != me.is_demo:  # Day 5: the demo and real users never meet
            raise serializers.ValidationError(f"No one has the tag @{blocked.tag}.")
        if self.instance is None and Block.objects.filter(blocker=me, blocked=blocked).exists():
            raise serializers.ValidationError("You already paused or blocked this person. Change that entry instead.")
        return blocked