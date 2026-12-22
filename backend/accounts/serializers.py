from django.contrib.auth import password_validation
from rest_framework import serializers
from .models import User

ALLERGENS = ["dairy", "gluten", "soy", "peanut", "tree_nut", "egg", "shellfish"]

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["username", "diet", "allergens", "address", "city", "budget"]
        read_only_fields = ["username"]


    def validate_allergens(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("Must be a list.")
        cleaned = [str(a).strip().lower().replace(" ", "_").replace("-", "_") for a in value]
        bad = [a for a in cleaned if a not in ALLERGENS]
        if bad:
            raise serializers.ValidationError(
                f"Unknown allergens {bad}. Allowed: {sorted(ALLERGENS)}"
            )
        return sorted(set(cleaned))


class SignupSerializer(ProfileSerializer):
    password = serializers.CharField(write_only=True)

    class Meta(ProfileSerializer.Meta):
        fields = ProfileSerializer.Meta.fields + ["password"]
        read_only_fields = []          

    def validate_password(self, value):
        password_validation.validate_password(value)
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)