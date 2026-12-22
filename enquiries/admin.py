from django.contrib import admin

from .models import BuyerEnquiry


@admin.register(BuyerEnquiry)
class BuyerEnquiryAdmin(admin.ModelAdmin):
    list_display = ("listing", "buyer", "contact_phone", "offered_price", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("listing__title", "buyer__username", "contact_phone", "message")
