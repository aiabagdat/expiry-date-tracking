from django import forms

from catalogue.models import Product

QUANTITY = {"max_digits": 10, "decimal_places": 3}


class BatchForm(forms.Form):
    product = forms.ModelChoiceField(
        Product.objects.all(),
        widget=forms.HiddenInput,
        error_messages={"required": "Сначала выберите товар."},
    )
    expiry_date = forms.DateField(
        label="Годен до",
        widget=forms.DateInput(attrs={"type": "date", "class": "form-control"}, format="%Y-%m-%d"),
        error_messages={"required": "Укажите срок годности."},
    )
    quantity = forms.DecimalField(
        label="Количество",
        **QUANTITY,
        widget=forms.NumberInput(attrs={"class": "form-control", "inputmode": "decimal"}),
        error_messages={"required": "Укажите количество."},
    )


class ActionForm(forms.Form):
    action = forms.CharField()
    quantity = forms.DecimalField(required=False, **QUANTITY)
