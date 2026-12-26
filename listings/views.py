from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import seller_required
from enquiries.forms import BuyerEnquiryForm

from .forms import MachineryListingForm
from .models import Category, MachineryListing

SORT_OPTIONS = {
    "newest": ("-created_at", "Newest First"),
    "price_asc": ("price", "Price: Low to High"),
    "price_desc": ("-price", "Price: High to Low"),
    "year_desc": ("-year_of_manufacture", "Year: Newest"),
}


def listing_list(request):
    qs = MachineryListing.objects.filter(status=MachineryListing.Status.ACTIVE).select_related("category")
    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "").strip()
    condition = request.GET.get("condition", "").strip()
    city = request.GET.get("city", "").strip()
    sort_key = request.GET.get("sort", "newest").strip()
    if sort_key not in SORT_OPTIONS:
        sort_key = "newest"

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

    qs = qs.order_by(SORT_OPTIONS[sort_key][0], "-id")

    paginator = Paginator(qs, 9)
    page_obj = paginator.get_page(request.GET.get("page"))

    query_params = request.GET.copy()
    query_params.pop("page", None)

    categories = Category.objects.all()
    has_filters = any([query, category_slug, condition, city, sort_key != "newest"])
    return render(
        request,
        "listings/listing_list.html",
        {
            "page_obj": page_obj,
            "listings": page_obj.object_list,
            "total_results": paginator.count,
            "categories": categories,
            "conditions": MachineryListing.Condition.choices,
            "sort_options": [(k, v[1]) for k, v in SORT_OPTIONS.items()],
            "filters": {
                "q": query,
                "category": category_slug,
                "condition": condition,
                "city": city,
                "sort": sort_key,
            },
            "has_filters": has_filters,
            "filter_querystring": query_params.urlencode(),
        },
    )


def listing_detail(request, pk):
    listing = get_object_or_404(MachineryListing.objects.select_related("category", "seller"), pk=pk)
    if listing.status != MachineryListing.Status.ACTIVE:
        user = request.user
        if not (user.is_authenticated and (user == listing.seller or user.is_admin_user)):
            raise PermissionDenied("This listing is not currently available.")

    related_listings = (
        MachineryListing.objects.filter(
            category=listing.category,
            status=MachineryListing.Status.ACTIVE,
        )
        .exclude(pk=listing.pk)
        .select_related("category")[:3]
    )
    if len(related_listings) < 3:
        extra_ids = [listing.pk] + [item.pk for item in related_listings]
        extras = list(
            MachineryListing.objects.filter(status=MachineryListing.Status.ACTIVE)
            .exclude(pk__in=extra_ids)
            .select_related("category")[: 3 - len(related_listings)]
        )
        related_listings = list(related_listings) + extras

    enquiry_form = BuyerEnquiryForm()
    return render(
        request,
        "listings/listing_detail.html",
        {
            "listing": listing,
            "enquiry_form": enquiry_form,
            "related_listings": related_listings,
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
