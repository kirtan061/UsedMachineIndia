from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import seller_required
from enquiries.models import BuyerEnquiry
from listings.models import MachineryListing

from .forms import SellerProfileForm
from .models import SellerProfile


def seller_list(request):
    query = request.GET.get("q", "").strip()
    city = request.GET.get("city", "").strip()
    verified_only = request.GET.get("verified", "").strip() == "1"

    sellers = SellerProfile.objects.select_related("user").annotate(
        listing_count=Count(
            "user__machinery_listings",
            filter=Q(user__machinery_listings__status=MachineryListing.Status.ACTIVE),
        )
    )
    if query:
        sellers = sellers.filter(
            Q(business_name__icontains=query) | Q(description__icontains=query)
        )
    if city:
        sellers = sellers.filter(city__icontains=city)
    if verified_only:
        sellers = sellers.filter(is_verified=True)

    return render(
        request,
        "sellers/seller_list.html",
        {
            "sellers": sellers,
            "filters": {"q": query, "city": city, "verified": verified_only},
            "has_filters": bool(query or city or verified_only),
        },
    )


def seller_detail(request, pk):
    profile = get_object_or_404(SellerProfile.objects.select_related("user"), pk=pk)
    listings = MachineryListing.objects.filter(
        seller=profile.user,
        status=MachineryListing.Status.ACTIVE,
    ).select_related("category")
    return render(
        request,
        "sellers/seller_detail.html",
        {"seller_profile": profile, "listings": listings},
    )


@seller_required
def seller_dashboard(request):
    profile, _ = SellerProfile.objects.get_or_create(
        user=request.user,
        defaults={
            "business_name": request.user.company_name or f"{request.user.username} Enterprises",
            "city": request.user.city,
            "state": request.user.state,
        },
    )
    my_listings = MachineryListing.objects.filter(seller=request.user).select_related("category")
    recent_enquiries = (
        BuyerEnquiry.objects.filter(listing__seller=request.user)
        .select_related("listing", "buyer")[:5]
    )
    return render(
        request,
        "sellers/dashboard.html",
        {
            "seller_profile": profile,
            "my_listings": my_listings,
            "recent_enquiries": recent_enquiries,
            "open_enquiries_count": BuyerEnquiry.objects.filter(
                listing__seller=request.user, status=BuyerEnquiry.Status.OPEN
            ).count(),
        },
    )


@seller_required
def seller_profile_edit(request):
    profile, _ = SellerProfile.objects.get_or_create(
        user=request.user,
        defaults={"business_name": request.user.company_name or f"{request.user.username} Enterprises"},
    )
    if request.method == "POST":
        form = SellerProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Seller profile saved successfully.")
            return redirect("sellers:dashboard")
    else:
        form = SellerProfileForm(instance=profile)
    return render(request, "sellers/profile_edit.html", {"form": form})
