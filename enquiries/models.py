from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from listings.models import MachineryListing


class BuyerEnquiry(models.Model):
    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        CONTACTED = "CONTACTED", "Contacted"
        NEGOTIATING = "NEGOTIATING", "Negotiating"
        CLOSED = "CLOSED", "Closed"

    listing = models.ForeignKey(
        MachineryListing,
        on_delete=models.CASCADE,
        related_name="enquiries",
    )
    buyer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_enquiries",
    )
    contact_phone = models.CharField(max_length=20)
    offered_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(0.01)],
    )
    message = models.TextField()
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.OPEN,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Buyer Enquiries"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Enquiry by {self.buyer.username} on {self.listing.title}"
