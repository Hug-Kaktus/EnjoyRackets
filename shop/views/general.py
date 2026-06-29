from django.shortcuts import render
from shop.models import Category


# HTML pages
def index(request):
    context = {
        'categories': list(Category.objects.filter(parent=None))
    }
    return render(request, 'index.html', context=context)
