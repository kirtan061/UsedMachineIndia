from django import forms

from .models import BuyerEnquiry


class BuyerEnquiryForm(forms.ModelForm):
    class Meta:
        model = BuyerEnquiry
        fields = ("contact_phone", "offered_price", "message")
        widgets = {
            "contact_phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "+91 98765 43210"}),
            "offered_price": forms.NumberInput(
                attrs={"class": "form-control", "step": "0.01", "min": "0.01", "placeholder": "Optional offer (INR)"}
            ),
            "message": forms.Textarea(
                attrs={"class": "form-control", "rows": 3, "placeholder": "Share your requirements, inspection date, or delivery city."}
            ),
        }

    def clean_offered_price(self):
        offer = self.cleaned_data.get("offered_price")
        if offer is not None and offer <= 0:
            raise forms.ValidationError("Offered price must be greater than zero.")
        return offer


class EnquiryStatusForm(forms.ModelForm):
    class Meta:
        model = BuyerEnquiry
        fields = ("status",)
        widgets = {
            "status": forms.Select(attrs={"class": "form-select form-select-sm"}),
        }
