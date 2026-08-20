from django.shortcuts import render


# HTML pages
def payment_shipment(request):
    return render(request, 'information/payment_shipment.html')


def partnership(request):
    return render(request, 'information/partnership.html')

