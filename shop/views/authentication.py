from django.shortcuts import render


# HTML pages
def sign_up(request):
    return render(request, 'authentication/sign_up.html')


def sign_in(request):
    return render(request, 'authentication/sign_in.html')


def login(request):
    return render(request, 'authentication/login.html')
