from django.contrib.auth import login
from django.contrib.auth.decorators import login_not_required
from django.shortcuts import render,redirect
from .forms import RegisterForm
# Create your views here.
@login_not_required
def register(response):
    if response.method == "POST":
        form = RegisterForm(response.POST)
        if form.is_valid():
            user = form.save()
            login(response, user)
            return redirect("home")

    else:
        form = RegisterForm()

    return render(response, "register/register.html", {"form":form})