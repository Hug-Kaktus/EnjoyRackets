from django import forms

from .models import (
    Product,
    Option,
    ProductOption,
    ProductImage
)


class ProductAdminForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for option in (Option.objects.prefetch_related("values")):
            field_name = f"option_{option.pk}"

            queryset = option.values.all()

            self.fields[field_name] = forms.ModelMultipleChoiceField(
                label=option.safe_translation_getter(
                    "name",
                    any_language=True,
                ),
                queryset=queryset,
                required=False,
                widget=forms.CheckboxSelectMultiple,
            )

            if self.instance.pk:
                selected = ProductOption.objects.filter(
                    product=self.instance,
                    value__option=option,
                ).values_list(
                    "value_id",
                    flat=True,
                )

                self.initial[field_name] = selected

    def save(self, commit=True):
        product = super().save(commit)
        if commit:
            for option in (Option.objects.prefetch_related("values")):
                field_name = f"option_{option.pk}"

                ProductOption.objects.filter(
                    product=product,
                    value__option=option,
                ).delete()

                values = self.cleaned_data[field_name]

                ProductOption.objects.bulk_create(
                    [
                        ProductOption(
                            product=product,
                            value=value,
                        )
                        for value in values
                    ]
                )

        return product


class ProductOptionInlineForm(forms.ModelForm):
    class Meta:
        model = ProductOption
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        product = self.instance.product

        if product.pk:
            self.fields["associated_image"].queryset = (
                ProductImage.objects.filter(product=product)
            )
        else:
            self.fields["associated_image"].queryset = ProductImage.objects.none()


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    widget = MultipleFileInput

    def clean(self, data, initial=None):
        if not data:
            return []

        if not isinstance(data, list):
            data = [data]

        return [
            super().clean(item, initial)
            for item in data
        ]


class ProductImageInlineForm(forms.ModelForm):
    class Meta:
        model = ProductImage
        fields = ("image", "order")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["order"].required = False
