from django.contrib import admin
from .models import Manufacturer, Category, Product, Property, PropertyValue, ProductImage


@admin.register(Manufacturer)
class ManufacturerAdmin(admin.ModelAdmin):
    pass


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    pass


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    pass


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    pass


@admin.register(PropertyValue)
class PropertyValueAdmin(admin.ModelAdmin):
    pass


@admin.register(ProductImage)
class ProdcutImageAdmin(admin.ModelAdmin):
    pass


