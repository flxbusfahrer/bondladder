from django.http import JsonResponse
from django.shortcuts import render

APP_ID = "zinstreppe"


def home(request):
    return render(request, "core/home.html")


def healthz(request):
    """Lets run.py recognise an already running instance of this app."""
    return JsonResponse({"app": APP_ID, "status": "ok"})


def styleguide(request):
    """Design preset reference: colours, type, buttons, cards, forms, ad slot."""
    return render(request, "core/styleguide.html")
