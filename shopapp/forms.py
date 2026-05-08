from django import forms
from .models import Product, Order


class CSVImportForm(forms.Form):
    csv_file = forms.FileField()

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name','price','description']

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields =['user','products']