from django import forms
from .models import Product, Investor

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'company', 'purchase_price', 'sale_price', 'quantity']

class InvestorForm(forms.ModelForm):
    class Meta:
        model = Investor
        fields = ['name', 'investment', 'profit_percent', 'status']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Investor ismini kiriting'
            }),
            'investment': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Sarmoya summasi'
            }),
            'profit_percent': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Foyda foizi (%)'
            }),
            'status': forms.Select(attrs={
                'class': 'form-select'
            }),
        }
