from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.name


class MachineryListing(models.Model):
    class Condition(models.TextChoices):
        EXCELLENT = "EXCELLENT", "Excellent"
        GOOD = "GOOD", "Good"
        FAIR = "FAIR", "Fair"
        REFURBISHED = "REFURBISHED", "Refurbished"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        PENDING = "PENDING", "Pending Review"
        SOLD = "SOLD", "Sold"
        INACTIVE = "INACTIVE", "Inactive"

    seller = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="machinery_listings",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="listings",
    )
    title = models.CharField(max_length=200)
    brand = models.CharField(max_length=100)
    model_name = models.CharField(max_length=100, blank=True)
    year_of_manufacture = models.PositiveIntegerField(
        validators=[MinValueValidator(1950), MaxValueValidator(2030)]
    )
    condition = models.CharField(
        max_length=15,
        choices=Condition.choices,
        default=Condition.GOOD,
    )
    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    location_city = models.CharField(max_length=100)
    location_state = models.CharField(max_length=100)
    specifications = models.TextField(help_text="Power, capacity, dimensions, and key specs.")
    description = models.TextField(blank=True)
    main_image = models.ImageField(upload_to="machinery/", blank=True, null=True)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.title} ({self.brand})"


class SavedListing(models.Model):
    """Shortlisted / bookmarked machinery listings saved by a user."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="saved_listings",
    )
    listing = models.ForeignKey(
        MachineryListing,
        on_delete=models.CASCADE,
        related_name="saved_by",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "listing"], name="unique_user_saved_listing")
        ]

    def __str__(self) -> str:
        return f"{self.user.username} saved {self.listing.title}"
