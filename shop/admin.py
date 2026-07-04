from django.contrib import admin
from .models import Manufacturer, Category, Product, Property, PropertyValue, ProductImage
from parler.admin import TranslatableAdmin


@admin.register(Manufacturer)
class ManufacturerAdmin(admin.ModelAdmin):
    pass


@admin.register(Category)
class CategoryAdmin(TranslatableAdmin):
    list_display = ("name", "slug")

    class Media:
        js = (
            "admin/js/urlify.js",
            "shop/admin/autoslug.js",
        )


@admin.register(Product)
class ProductAdmin(TranslatableAdmin):
    pass


@admin.register(Property)
class PropertyAdmin(TranslatableAdmin):
    pass


@admin.register(PropertyValue)
class PropertyValueAdmin(TranslatableAdmin):
    pass


@admin.register(ProductImage)
class ProdcutImageAdmin(admin.ModelAdmin):
    pass
