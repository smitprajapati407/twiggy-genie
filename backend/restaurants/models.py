from django.db import models

class Restaurant(models.Model):
    id = models.CharField(max_length=10, primary_key=True)
    name = models.CharField(max_length=100)
    city = models.CharField(max_length=50, db_index=True)
    cuisine = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    lat = models.FloatField()
    lng = models.FloatField()
    open_hours = models.CharField(max_length=100)
    is_open = models.BooleanField(default=True)
    price_band = models.PositiveSmallIntegerField()
    rating = models.FloatField()
    

    def __str__(self):
        return f"{self.id} ({self.name})"

class Dish(models.Model):
    class VegType(models.TextChoices):
        VEG = 'veg', 'VEG'
        NON_VEG = 'nonveg', 'Non-Veg'
        EGG = 'egg', 'Egg'
    id = models.CharField(max_length=10, primary_key=True)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='dishes')
    name = models.CharField(max_length=150)
    jain_friendly = models.BooleanField(default=False)
    spice_level = models.PositiveSmallIntegerField()
    allergens = models.JSONField(default=list, blank=True)
    price = models.PositiveIntegerField()
    prep_minutes = models.PositiveSmallIntegerField()
    rating = models.FloatField()
    is_available = models.BooleanField(default=True)
    veg_type = models.CharField(max_length=20, choices=VegType.choices)

    def __str__(self):
        return f"{self.id} ({self.name})"

# Create your models here.
