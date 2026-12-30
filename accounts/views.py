from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy

from sellers.models import SellerProfile

from .forms import ProfileUpdateForm, StyledLoginForm, StyledPasswordChangeForm, UserRegistrationForm
from .models import User


class UserLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = StyledLoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        next_url = self.get_redirect_url()
        if next_url:
            return next_url
        user = self.request.user
        if user.is_admin_user:
            return "/admin-panel/"
        if user.is_seller:
            return "/sellers/dashboard/"
        return "/accounts/profile/"


def register(request):
    if request.user.is_authenticated:
        return redirect("accounts:profile")
    requested_role = request.GET.get("role", "").strip().upper()
    initial = {}
    if requested_role in (User.Role.BUYER, User.Role.SELLER):
        initial["role"] = requested_role
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            if user.role == User.Role.SELLER:
                SellerProfile.objects.get_or_create(
                    user=user,
                    defaults={
                        "business_name": user.company_name or f"{user.username} Enterprises",
                        "city": user.city,
                        "state": user.state,
                    },
                )
            login(request, user)
            messages.success(request, f"Welcome to UsedMachineIndia, {user.username}!")
            return redirect("sellers:dashboard" if user.is_seller else "accounts:profile")
    else:
        form = UserRegistrationForm(initial=initial)
    return render(request, "accounts/register.html", {"form": form, "preselected_role": initial.get("role", "")})


@login_required
def logout_view(request):
    if request.method == "POST":
        logout(request)
        messages.info(request, "You have been logged out.")
    return redirect("core:home")


@login_required
def profile(request):
    if request.method == "POST":
        form = ProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect("accounts:profile")
    else:
        form = ProfileUpdateForm(instance=request.user)
    return render(request, "accounts/profile.html", {"form": form})


class UserPasswordChangeView(PasswordChangeView):
    form_class = StyledPasswordChangeForm
    template_name = "accounts/password_change.html"
    success_url = reverse_lazy("accounts:profile")

    def form_valid(self, form):
        messages.success(self.request, "Your password has been updated successfully.")
        return super().form_valid(form)
