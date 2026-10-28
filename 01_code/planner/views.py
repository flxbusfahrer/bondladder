from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def goals(request):
    return render(request, "planner/goals.html")
