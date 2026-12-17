from decimal import Decimal

from django import forms

from .models import PriceAlert


class PriceAlertForm(forms.ModelForm):
    class Meta:
        model = PriceAlert
        fields = ["target_price", "email_me"]
        widgets = {"target_price": forms.NumberInput(
            attrs={"class": "form-input", "min": "1", "step": "1", "placeholder": "e.g. 24999"})}

    def __init__(self, *args, product=None, **kwargs):
        self.product = product
        super().__init__(*args, **kwargs)

    def clean_target_price(self):
        target = self.cleaned_data["target_price"]
        if target <= 0:
            raise forms.ValidationError("Target price must be greater than zero.")
        if self.product and target > self.product.mrp:
            raise forms.ValidationError(
                f"Target should be below the MRP of ₹{self.product.mrp:,.0f}.")
        if self.product and target < Decimal("1"):
            raise forms.ValidationError("Please enter a realistic target price.")
        return target
