from django.shortcuts import render


# HTML pages
def payment(request):
    return render(request, 'information/payment.html')


def shipment(request):
    return render(request, 'information/shipment.html')
