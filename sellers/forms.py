from django import forms

from .models import SellerProfile


class SellerProfileForm(forms.ModelForm):
    class Meta:
        model = SellerProfile
        fields = ("business_name", "gst_number", "address", "city", "state", "website", "description", "logo")
        widgets = {
            "business_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Patel Industrial Works"}),
            "gst_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "24AAAAA0000A1Z5"}),
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "city": forms.TextInput(attrs={"class": "form-control"}),
            "state": forms.TextInput(attrs={"class": "form-control"}),
            "website": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://example.com"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "logo": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }
