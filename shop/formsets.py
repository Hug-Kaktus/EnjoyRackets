from django.forms import BaseInlineFormSet
from django.forms import ValidationError

from .models import ProductImage


class DummyOptionFormSet(BaseInlineFormSet):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Force the formset data dictionary to consider itself valid and empty
        if self.is_bound:
            self.data = self.data.copy()
            prefix = self.prefix
            self.data[f"{prefix}-TOTAL_FORMS"] = "0"
            self.data[f"{prefix}-INITIAL_FORMS"] = "0"
            self.data[f"{prefix}-MIN_NUM_FORMS"] = "0"
            self.data[f"{prefix}-MAX_NUM_FORMS"] = "0"

    def clean(self):
        # Prevent any internal child-form validation loops
        return


class ProductPropertyFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        properties = set()
        for form in self.forms:
            if not hasattr(form, "cleaned_data"):
                continue
            if not form.cleaned_data:
                continue
            if form.cleaned_data.get("DELETE"):
                continue

            value = form.cleaned_data.get("value")
            if not value:
                continue
            property_id = value.property_id
            if property_id in properties:
                raise ValidationError(
                    "A product can have only one value for each property."
                )

            properties.add(property_id)


class ProductImageInlineFormSet(BaseInlineFormSet):
    def save(self, commit=True):
        # First save any normal inline forms.
        instances = super().save(commit=commit)

        # The multiple-image input is NOT part of self.forms.
        # It is a single <input type="file" multiple>.
        upload_field_name = f"{self.prefix}-multiple_images"

        uploaded_images = self.files.getlist(upload_field_name)

        if not uploaded_images:
            return instances

        # Find the next order value.
        max_order = (
            ProductImage.objects
            .filter(product=self.instance)
            .order_by("-order")
            .values_list("order", flat=True)
            .first()
        )

        next_order = 0 if max_order is None else max_order + 1

        # Create one ProductImage for every uploaded file.
        for image in uploaded_images:

            ProductImage.objects.create(
                product=self.instance,
                image=image,
                order=next_order,
            )

            next_order += 1

        return instances

    def _get_next_order(self):

        if not hasattr(self, "_next_order"):

            max_order = (
                ProductImage.objects
                .filter(product=self.instance)
                .order_by("-order")
                .values_list("order", flat=True)
                .first()
            )

            self._next_order = (
                0 if max_order is None else max_order + 1
            )

        order = self._next_order
        self._next_order += 1

        return order
