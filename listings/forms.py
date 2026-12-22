from django import forms

from .models import MachineryListing


class MachineryListingForm(forms.ModelForm):
    class Meta:
        model = MachineryListing
        fields = (
            "title",
            "category",
            "brand",
            "model_name",
            "year_of_manufacture",
            "condition",
            "price",
            "location_city",
            "location_state",
            "specifications",
            "description",
            "main_image",
            "status",
        )
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. CNC Turning Center LMW LL20T"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "brand": forms.TextInput(attrs={"class": "form-control"}),
            "model_name": forms.TextInput(attrs={"class": "form-control"}),
            "year_of_manufacture": forms.NumberInput(attrs={"class": "form-control", "min": 1950, "max": 2030}),
            "condition": forms.Select(attrs={"class": "form-select"}),
            "price": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0.01"}),
            "location_city": forms.TextInput(attrs={"class": "form-control"}),
            "location_state": forms.TextInput(attrs={"class": "form-control"}),
            "specifications": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "main_image": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "status": forms.Select(attrs={"class": "form-select"}),
        }

    def clean_price(self):
        price = self.cleaned_data.get("price")
        if price is None or price <= 0:
            raise forms.ValidationError("Price must be greater than zero.")
        return price
