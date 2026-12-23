from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    class Diet(models.TextChoices):
        VEG = "veg", "Vegetarian"
        JAIN = "jain", "Jain"
        EGGETARIAN = "eggetarian", "Eggetarian"
        NONVEG = "nonveg", "Non-vegetarian"

    diet = models.CharField(max_length=20, choices=Diet.choices, default=Diet.VEG)
    allergens = models.JSONField(default=list, blank=True)  # dairy, peanut, gluten, soy, shellfish, tree_nut, egg
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    budget = models.PositiveIntegerField(default=500)  # rupees

# Create your models here.
