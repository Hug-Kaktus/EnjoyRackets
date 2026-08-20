from django.urls import path
from . import views

urlpatterns = [
    path('', views.general.index, name='index'),

    path('sign-in/', views.authentication.sign_in, name='sign_in'),
    path('sign-up/', views.authentication.sign_up, name='sign_up'),

    path('account/<int:client_id>/', views.account.account, name='account'),
    path('account/orders/<int:client_id>/', views.account.orders, name='account_orders'),
    path('account/reviews/<int:client_id>/', views.account.reviews, name='account_reviews'),
    path('account/watchlist/<int:client_id>/', views.account.watchlist, name='account_watchlist'),

    path('information/payment-shipment/', views.information.payment_shipment, name='payment_shipment'),
    path('information/partnership/', views.information.partnership, name='partnership'),

    path(
        "<path:category_path>/product/<slug:slug>/",
        views.products.product,
        name="product",
    ),
    path(
        "<path:category_path>/",
        views.products.category,
        name="category",
    ),
]
