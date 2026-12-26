from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import admin_required
from accounts.models import User
from core.models import ContactMessage
from enquiries.models import BuyerEnquiry
from listings.models import MachineryListing
from sellers.models import SellerProfile


@admin_required
def dashboard(request):
    stats = {
        "total_users": User.objects.count(),
        "buyers": User.objects.filter(role=User.Role.BUYER).count(),
        "sellers": User.objects.filter(role=User.Role.SELLER).count(),
        "verified_sellers": SellerProfile.objects.filter(is_verified=True).count(),
        "total_listings": MachineryListing.objects.count(),
        "active_listings": MachineryListing.objects.filter(status=MachineryListing.Status.ACTIVE).count(),
        "total_enquiries": BuyerEnquiry.objects.count(),
        "open_enquiries": BuyerEnquiry.objects.filter(status=BuyerEnquiry.Status.OPEN).count(),
        "contact_messages": ContactMessage.objects.count(),
    }
    seller_profiles = SellerProfile.objects.select_related("user")[:10]
    recent_listings = MachineryListing.objects.select_related("seller", "category")[:10]
    recent_enquiries = BuyerEnquiry.objects.select_related("listing", "buyer")[:10]
    recent_messages = ContactMessage.objects.all()[:5]
    return render(
        request,
        "admin_panel/dashboard.html",
        {
            "stats": stats,
            "seller_profiles": seller_profiles,
            "recent_listings": recent_listings,
            "listing_status_choices": MachineryListing.Status.choices,
            "recent_enquiries": recent_enquiries,
            "recent_messages": recent_messages,
        },
    )


@admin_required
def toggle_seller_verification(request, pk):
    seller_profile = get_object_or_404(SellerProfile, pk=pk)
    if request.method == "POST":
        seller_profile.is_verified = not seller_profile.is_verified
        seller_profile.save(update_fields=["is_verified"])
        state_label = "verified" if seller_profile.is_verified else "unverified"
        messages.success(request, f"Seller '{seller_profile.business_name}' marked as {state_label}.")
    return redirect("admin_panel:dashboard")


@admin_required
def update_listing_status(request, pk):
    listing = get_object_or_404(MachineryListing, pk=pk)
    if request.method == "POST":
        new_status = request.POST.get("status", "")
        valid_statuses = {choice[0] for choice in MachineryListing.Status.choices}
        if new_status in valid_statuses:
            listing.status = new_status
            listing.save(update_fields=["status"])
            messages.success(request, f"Listing '{listing.title}' status set to {listing.get_status_display()}.")
        else:
            messages.error(request, "Invalid listing status.")
    return redirect("admin_panel:dashboard")
