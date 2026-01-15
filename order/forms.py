from django import forms
from .models import Order

class OrderCreateForm(forms.ModelForm):
    PAYMENT_CHOICES = [
        ('card', 'Банковская карта'),
        ('cash', 'Наличные при получении'),
        ('online', 'Онлайн оплата'),
        ('bank_transfer', 'Банковский перевод'),
    ]
    
    payment_method = forms.ChoiceField(
        choices=PAYMENT_CHOICES,
        widget=forms.RadioSelect(),
        initial='card',
        label='Способ оплаты'
    )
    
    class Meta:
        model = Order
        fields = [
            'shipping_address',
            'billing_address', 
            'phone',
            'email',
            'payment_method'
        ]
        widgets = {
            'shipping_address': forms.Textarea(attrs={
                'rows': 3,
                'class': 'form-control',
                'placeholder': 'Введите полный адрес доставки'
            }),
            'billing_address': forms.Textarea(attrs={
                'rows': 3,
                'class': 'form-control',
                'placeholder': 'Если отличается от адреса доставки'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+7 (999) 123-45-67'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'your@email.com'
            }),
        }

class OrderUpdateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['status', 'payment_status']