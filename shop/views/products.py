from collections import defaultdict
from django.shortcuts import render, get_object_or_404
from shop.models import Category, Product
from django.conf import settings


# HTML pages
def category(request, category_path):
    slug = category_path.split('/')[-1]
    cat = get_object_or_404(Category, slug=slug)
    parent_categories = [cat]
    current_category = cat
    while current_category.parent:
        parent_categories.append(cat.parent)
        current_category = current_category.parent

    products = []
    for prod in cat.items.all():
        actual_price = round(prod.price * (1-(prod.discount / 100)))
        price_before_discount = round(actual_price / (1-(prod.fake_discount / 100)))
        option_groups = defaultdict(list)

        for option in prod.options.all():
            option_data = {
                'name': option.value.name,
                'id': option.value.name.replace('/', '_').replace(' ', '_'),
                'is_color': "color" in option.value.option.safe_translation_getter("name", language_code="en").lower(),
                'color_code': settings.COLOR_TABLE.get(
                    option.value.safe_translation_getter("name", language_code="en").lower()
                ),
            }

            option_groups[option.value.option].append(option_data)

        products.append({
            'product': prod,
            'is_discounted': actual_price != price_before_discount,
            'actual_price': actual_price,
            'price_before_discount': price_before_discount,
            'options': [
                {
                    'name': option.name,
                    'values': values,
                }
                for option, values in option_groups.items()
            ],
        })

    context = {
        'category': cat,
        'subcategories': cat.child_categories.all(),
        'products': products,
        'parent_categories': parent_categories[::-1]
    }
    return render(request, 'products/category.html', context=context)


def product(request, category_path, slug):
    prod = get_object_or_404(Product, slug=slug)
    cat = prod.category
    breadcrumb_items = [prod, cat]
    current_category = cat
    while current_category.parent:
        breadcrumb_items.append(cat.parent)
        current_category = current_category.parent

    actual_price = prod.price * (1-(prod.discount / 100))
    price_before_discount = actual_price / (1-(prod.fake_discount / 100))
    option_groups = defaultdict(list)

    for option in prod.options.all():
        option_data = {
            'name': option.value.name,
            'id': option.value.name.replace('/', '_').replace(' ', '_'),
            'is_color': "color" in option.value.option.safe_translation_getter("name", language_code="en").lower(),
            'color_code': settings.COLOR_TABLE.get(
                option.value.safe_translation_getter("name", language_code="en").lower()
            ),
        }

        option_groups[option.value.option].append(option_data)

    context = {
        'product': prod,
        'options': [{'name': option.name, 'values': values}
                    for option, values in option_groups.items()],
        'product_images': list(prod.images.all()),
        'reviews_number': prod.reviews.count(),
        'price_before_discount': price_before_discount,
        'actual_price': actual_price,
        'is_shoes': prod.category.name == "shoes",
        'parent_categories': breadcrumb_items[::-1]
    }
    return render(request, 'products/product.html', context=context)
