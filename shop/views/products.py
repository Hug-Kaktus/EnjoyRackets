from django.shortcuts import render, get_object_or_404
from shop.models import Category, Product


# HTML pages
def category(request):
    context = {
        'category': get_object_or_404(Category),
    }
    return render(request, 'products/category.html', context=context)


def product(request):
    context = {
        'product': get_object_or_404(Product),
    }
    return render(request, 'products/product.html', context=context)
