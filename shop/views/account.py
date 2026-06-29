from django.shortcuts import render
from shop.models import Order, Review, Product


# HTML pages
def account(request):
    context = {
        'client': request.user.client,
    }
    return render(request, "account/account.html", context=context)


def orders(request):
    context = {
        'orders': list(Order.objects.filter(client = request.user.client.id))
    }
    return render(request, "account/orders.html", context=context)


def reviews(request):
    context = {
        'reviews': list(Review.objects.filter(client=request.user.client.id))
    }
    return render(request, "account/reviews.html", context=context)


def watchlist(request):
    watchlist_products = Product.objects.filter(id__in=request.user.client.watchlist)
    context = {
        'watchlist': watchlist_products,
    }
    return render(request, "account/watchlist.html", context=context)


