from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import redirect, render

from listings.models import Category, MachineryListing, SavedListing
from sellers.models import SellerProfile

from .forms import ContactMessageForm


def home(request):
    featured_listings = (
        MachineryListing.objects.filter(status=MachineryListing.Status.ACTIVE)
        .select_related("category")
        .only(
            "id", "title", "brand", "year_of_manufacture", "condition",
            "price", "location_city", "main_image", "category__id", "category__name", "category__slug",
        )[:6]
    )
    categories = list(
        Category.objects.annotate(
            active_count=Count("listings", filter=Q(listings__status=MachineryListing.Status.ACTIVE))
        ).order_by("name")
    )
    stats = {
        "listings": sum(c.active_count for c in categories),
        "categories": len(categories),
        "sellers": SellerProfile.objects.count(),
    }
    saved_ids = set()
    if request.user.is_authenticated:
        saved_ids = set(
            SavedListing.objects.filter(user=request.user).values_list("listing_id", flat=True)
        )
    return render(
        request,
        "core/home.html",
        {
            "featured_listings": featured_listings,
            "categories": categories[:8],
            "stats": stats,
            "saved_ids": saved_ids,
        },
    )


def about(request):
    stats = {
        "listings": MachineryListing.objects.filter(status=MachineryListing.Status.ACTIVE).count(),
        "categories": Category.objects.count(),
        "sellers": SellerProfile.objects.count(),
    }
    return render(request, "core/about.html", {"stats": stats})


def how_it_works(request):
    return render(request, "core/how_it_works.html")


def seller_info(request):
    stats = {
        "active_listings": MachineryListing.objects.filter(status=MachineryListing.Status.ACTIVE).count(),
        "verified_sellers": SellerProfile.objects.filter(is_verified=True).count(),
        "categories": Category.objects.count(),
    }
    categories = Category.objects.order_by("name")[:8]
    return render(
        request,
        "core/seller_info.html",
        {"stats": stats, "categories": categories},
    )


def contact(request):
    if request.method == "POST":
        form = ContactMessageForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you for contacting UsedMachineIndia. We will get back to you soon.")
            return redirect("core:contact")
    else:
        form = ContactMessageForm()
    return render(request, "core/contact.html", {"form": form})
