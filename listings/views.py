from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import seller_required
from enquiries.forms import BuyerEnquiryForm

from .forms import MachineryListingForm
from .models import Category, MachineryListing


def listing_list(request):
    qs = MachineryListing.objects.filter(status=MachineryListing.Status.ACTIVE).select_related("category", "seller")
    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "").strip()
    condition = request.GET.get("condition", "").strip()
    city = request.GET.get("city", "").strip()

    if query:
        qs = qs.filter(
            Q(title__icontains=query)
            | Q(brand__icontains=query)
            | Q(model_name__icontains=query)
            | Q(specifications__icontains=query)
        )
    if category_slug:
        qs = qs.filter(category__slug=category_slug)
    if condition:
        qs = qs.filter(condition=condition)
    if city:
        qs = qs.filter(location_city__icontains=city)

    categories = Category.objects.all()
    return render(
        request,
        "listings/listing_list.html",
        {
            "listings": qs,
            "categories": categories,
            "conditions": MachineryListing.Condition.choices,
            "filters": {"q": query, "category": category_slug, "condition": condition, "city": city},
        },
    )


def listing_detail(request, pk):
    listing = get_object_or_404(MachineryListing.objects.select_related("category", "seller"), pk=pk)
    if listing.status != MachineryListing.Status.ACTIVE:
        user = request.user
        if not (user.is_authenticated and (user == listing.seller or user.is_admin_user)):
            raise PermissionDenied("This listing is not currently available.")
    enquiry_form = BuyerEnquiryForm()
    return render(
        request,
        "listings/listing_detail.html",
        {
            "listing": listing,
            "enquiry_form": enquiry_form,
        },
    )


@seller_required
def listing_create(request):
    if request.method == "POST":
        form = MachineryListingForm(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.seller = request.user
            listing.save()
            messages.success(request, f"Listing '{listing.title}' created successfully.")
            return redirect("listings:detail", pk=listing.pk)
    else:
        form = MachineryListingForm(
            initial={"location_city": request.user.city, "location_state": request.user.state}
        )
    return render(request, "listings/listing_form.html", {"form": form, "mode": "Create"})


@seller_required
def listing_edit(request, pk):
    listing = get_object_or_404(MachineryListing, pk=pk)
    if listing.seller != request.user and not request.user.is_admin_user:
        raise PermissionDenied("You can only edit your own machinery listings.")
    if request.method == "POST":
        form = MachineryListingForm(request.POST, request.FILES, instance=listing)
        if form.is_valid():
            form.save()
            messages.success(request, f"Listing '{listing.title}' updated successfully.")
            return redirect("listings:detail", pk=listing.pk)
    else:
        form = MachineryListingForm(instance=listing)
    return render(request, "listings/listing_form.html", {"form": form, "mode": "Edit", "listing": listing})


@seller_required
def listing_delete(request, pk):
    listing = get_object_or_404(MachineryListing, pk=pk)
    if listing.seller != request.user and not request.user.is_admin_user:
        raise PermissionDenied("You can only delete your own machinery listings.")
    if request.method == "POST":
        title = listing.title
        listing.delete()
        messages.success(request, f"Listing '{title}' deleted.")
        return redirect("sellers:dashboard")
    return render(request, "listings/listing_confirm_delete.html", {"listing": listing})
