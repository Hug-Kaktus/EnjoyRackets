from django.contrib import admin
from django.utils.html import format_html
from django.forms.models import ModelChoiceIterator
from django import forms
from django.db import transaction
from parler.admin import TranslatableAdmin

from django.forms.models import BaseInlineFormSet
# from django.core.exceptions import ValidationError
from .models import (Manufacturer, Category, Product, Property,
                     PropertyValue, ProductImage, ProductProperty,
                     Option, OptionValue, ProductOption)
from .formsets import ProductImageInlineFormSet, ProductPropertyFormSet, DummyOptionFormSet
from .forms import ProductImageInlineForm


@admin.register(Manufacturer)
class ManufacturerAdmin(admin.ModelAdmin):
    pass


@admin.register(Category)
class CategoryAdmin(TranslatableAdmin):
    readonly_fields = ("image_preview",)

    def get_fields(self, request, obj=None):
        fields = list(super().get_fields(request, obj))
        if "image_preview" in fields:
            fields.remove("image_preview")
        image_index = fields.index("image")
        fields.insert(image_index, "image_preview")
        return fields

    @admin.display(description="Preview")
    def image_preview(self, obj):
        if obj and obj.image:
            return format_html(
                '<img src="{}" style="max-height: 200px;">',
                obj.image.url,
            )
        return "-"

    class Media:
        js = (
            "admin/js/urlify.js",
            "shop/admin/autoslug.js",
        )


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    form = ProductImageInlineForm
    formset = ProductImageInlineFormSet
    template = "admin/shop/product/product_images_inline.html"
    extra = 0


class ProductPropertyInline(admin.TabularInline):
    model = ProductProperty
    extra = 1
    formset = ProductPropertyFormSet
    template = "admin/shop/product/product_properties_inline.html"


class GroupedModelChoiceIterator(ModelChoiceIterator):
    def __iter__(self):
        groups = {}

        for obj in self.queryset.select_related("option"):
            group = obj.option.safe_translation_getter("name", any_language=True)

            groups.setdefault(group, []).append(
                (self.field.prepare_value(obj), self.field.label_from_instance(obj))
            )

        for group_name, choices in groups.items():
            yield (group_name, choices)


class GroupedOptionValueChoiceField(forms.ModelChoiceField):
    iterator = GroupedModelChoiceIterator


class ProductOptionForm(forms.ModelForm):
    value = GroupedOptionValueChoiceField(
        queryset=OptionValue.objects.all()
    )

    class Meta:
        model = ProductOption
        fields = "__all__"


class ProductOptionInline(admin.TabularInline):
    model = ProductOption
    extra = 0
    max_num = 0
    formset = DummyOptionFormSet
    template = "admin/shop/product/product_options_inline.html"

    def get_option_groups(self, product):
        selected_values = set(
            ProductOption.objects
            .filter(product=product)
            .values_list("value_id", flat=True)
        )

        groups = {}

        values = (
            OptionValue.objects
            .select_related("option")
            .all()
        )

        for value in values:
            option = value.option

            option_name = option.safe_translation_getter(
                "name",
                any_language=True,
            )

            group = groups.setdefault(
                option.pk,
                {
                    "id": option.pk,
                    "name": option_name,
                    "values": [],
                },
            )

            group["values"].append({
                "id": value.pk,
                "name": value.safe_translation_getter(
                    "name",
                    any_language=True,
                ),
                "color": value.color,
                "selected": value.pk in selected_values,
            })

        return groups.values()

    def get_formset(self, request, obj=None, **kwargs):
        FormSet = super().get_formset(request, obj, **kwargs)
        FormSet.option_groups = self.get_option_groups(product=obj)

        FormSet.clean = lambda self_formset: None

        return FormSet


@admin.register(Product)
class ProductAdmin(TranslatableAdmin):
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)

    inlines = [
        ProductImageInline,
        ProductPropertyInline,
        ProductOptionInline,
    ]

    class Media:
        css = {
            "all": (
                "shop/admin/product_options.css",
            )
        }
        js = (
            "admin/js/urlify.js",
            "shop/admin/autoslug.js",
            "shop/admin/product_options.js",
            "shop/admin/image_order.js",
        )

    @transaction.atomic
    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)

        product = form.instance

        selected_ids = {
            int(pk)
            for pk in request.POST.getlist("product_option")
        }

        ProductOption.objects.filter(
            product=product
        ).exclude(
            value_id__in=selected_ids
        ).delete()

        existing = set(
            ProductOption.objects.filter(
                product=product,
                value_id__in=selected_ids,
            ).values_list(
                "value_id",
                flat=True,
            )
        )

        ProductOption.objects.bulk_create(
            [
                ProductOption(
                    product=product,
                    value_id=value_id,
                )
                for value_id in selected_ids - existing
            ]
        )


@admin.register(Property)
class PropertyAdmin(TranslatableAdmin):
    pass


@admin.register(PropertyValue)
class PropertyValueAdmin(TranslatableAdmin):
    pass


@admin.register(ProductImage)
class ProdcutImageAdmin(admin.ModelAdmin):
    readonly_fields = ("image_preview",)

    def get_fields(self, request, obj=None):
        fields = list(super().get_fields(request, obj))
        if "image_preview" in fields:
            fields.remove("image_preview")
        image_index = fields.index("image")
        fields.insert(image_index, "image_preview")
        return fields

    @admin.display(description="Preview")
    def image_preview(self, obj):
        if obj and obj.image:
            return format_html(
                '<img src="{}" style="max-height: 200px;">',
                obj.image.url,
            )
        return "-"


@admin.register(Option)
class OptionAdmin(TranslatableAdmin):
    pass


@admin.register(OptionValue)
class OptionValueAdmin(TranslatableAdmin):
    pass

