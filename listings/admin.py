from django.contrib import admin

from .models import Category, MachineryListing, SavedListing


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(MachineryListing)
class MachineryListingAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "brand", "price", "condition", "status", "seller", "location_city")
    list_filter = ("status", "condition", "category", "location_state")
    search_fields = ("title", "brand", "model_name", "location_city", "seller__username")


@admin.register(SavedListing)
class SavedListingAdmin(admin.ModelAdmin):
    list_display = ("user", "listing", "created_at")
    search_fields = ("user__username", "listing__title")
