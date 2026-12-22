from django.contrib import admin

from .models import SellerProfile


@admin.register(SellerProfile)
class SellerProfileAdmin(admin.ModelAdmin):
    list_display = ("business_name", "user", "city", "state", "is_verified", "created_at")
    list_filter = ("is_verified", "state")
    search_fields = ("business_name", "gst_number", "user__username", "city")
