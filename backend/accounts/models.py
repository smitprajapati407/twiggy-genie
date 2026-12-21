from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    class Diet(models.TextChoices):
        VEG = "Veg", "Vegetarian"
        JAIN = "jain","Jain"
        EGGETARIAN = "Eggetarian","eggetarian"
        NON_VEG = "nonveg", "Non-Vegetarian"

    diet = models.CharField(max_length=20, choices=Diet.choices, default=Diet.VEG)  
    allergens= models.JSONField(default=list, blank=True)  # diary, peanuts, gluten, soy, shellfish, fish, eggs
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    budget = models.PositiveIntegerField(default=500) #ruppes

# Create your models here.
