import uuid

from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import User
from .serializers import ProfileSerializer, SignupSerializer


def token_for(user):
    token, _ = Token.objects.get_or_create(user=user)
    return token.key


@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})


@api_view(["POST"])
def signup(request):
    serializer = SignupSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    return Response(
        {"token": token_for(user), "profile": ProfileSerializer(user).data},
        status=201,
    )


@api_view(["POST"])
def login(request):
    user = authenticate(
        username=request.data.get("username"),
        password=request.data.get("password"),
    )
    if user is None:
        return Response({"error": "Wrong username or password."}, status=400)
    return Response({"token": token_for(user)})


@api_view(["GET", "PATCH"])
@permission_classes([IsAuthenticated])
def me(request):
    if request.method == "PATCH":
        serializer = ProfileSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
    return Response(ProfileSerializer(request.user).data)


@api_view(["POST"])
def eval_token(request):
    serializer = ProfileSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = dict(serializer.validated_data)
    if not data.get("address"):
        data["address"] = f"Eval test address, {data.get('city') or 'India'}"
    user = User.objects.create_user(username=f"eval_{uuid.uuid4().hex[:12]}", **data)
    return Response({"token": token_for(user)})