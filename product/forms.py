from django import forms
from .models import Product, ProductImage


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = (
            "name",
            "category",
            "price",
            "discount",
            "description",
            "quantity",
            "is_active",
        )


class ProductImageForm(forms.ModelForm):
    is_main = forms.BooleanField(
        required=False,
        initial=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input main-image-checkbox'}),
        label="Main image"
    )
    
    class Meta:
        model = ProductImage
        fields = ("image", "is_main")
        widgets = {
            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control form-control-sm',
                'accept': 'image/*'
            }),
        }


ProductImageFormSet = forms.inlineformset_factory(
    Product,
    ProductImage,
    form=ProductImageForm,
    fields=("image", "is_main"),
    extra=5,
    can_delete=True,
    max_num=5,
)



class SearchForm(forms.Form):
    q = forms.CharField(
        required=False,
        max_length=100,
        label='',
    )


