from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "role", "company_name", "city", "is_staff", "is_active")
    list_filter = ("role", "is_staff", "is_active", "state")
    search_fields = ("username", "email", "company_name", "phone", "city")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Marketplace Profile", {"fields": ("role", "phone", "company_name", "city", "state")}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("Marketplace Profile", {"fields": ("email", "role", "phone", "company_name", "city", "state")}),
    )
