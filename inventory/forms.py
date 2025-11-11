from django import forms
from django.forms import inlineformset_factory
from .models import Product, PurchaseOrder, PurchaseItem, SaleOrder, SaleItem

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name","sku","category","supplier","unit_price","stock","reorder_level","is_active"]

PurchaseItemFormSet = inlineformset_factory(
    parent_model=PurchaseOrder, model=PurchaseItem,
    fields=["product","quantity","unit_cost"], extra=1, can_delete=True
)
SaleItemFormSet = inlineformset_factory(
    parent_model=SaleOrder, model=SaleItem,
    fields=["product","quantity","unit_price"], extra=1, can_delete=True
)