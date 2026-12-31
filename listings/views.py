from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from decimal import Decimal, InvalidOperation

from accounts.decorators import seller_required
from enquiries.forms import BuyerEnquiryForm

from .forms import MachineryListingForm
from .models import Category, MachineryListing, SavedListing

SORT_OPTIONS = {
    "newest": ("-created_at", "Newest First"),
    "price_asc": ("price", "Price: Low to High"),
    "price_desc": ("-price", "Price: High to Low"),
    "year_desc": ("-year_of_manufacture", "Year: Newest"),
}


def _parse_decimal(raw_value):
    if not raw_value:
        return None
    try:
        val = Decimal(raw_value.strip())
        return val if val >= 0 else None
    except (InvalidOperation, ValueError):
        return None


def listing_list(request):
    qs = MachineryListing.objects.filter(status=MachineryListing.Status.ACTIVE).select_related("category")
    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "").strip()
    condition = request.GET.get("condition", "").strip()
    city = request.GET.get("city", "").strip()
    min_price_raw = request.GET.get("min_price", "").strip()
    max_price_raw = request.GET.get("max_price", "").strip()
    min_price = _parse_decimal(min_price_raw)
    max_price = _parse_decimal(max_price_raw)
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
    if min_price is not None:
        qs = qs.filter(price__gte=min_price)
    if max_price is not None:
        qs = qs.filter(price__lte=max_price)

    qs = qs.order_by(SORT_OPTIONS[sort_key][0], "-id")

    paginator = Paginator(qs, 9)
    page_obj = paginator.get_page(request.GET.get("page"))

    query_params = request.GET.copy()
    query_params.pop("page", None)

    saved_ids = set()
    if request.user.is_authenticated:
        saved_ids = set(
            SavedListing.objects.filter(user=request.user).values_list("listing_id", flat=True)
        )

    categories = Category.objects.all()
    has_filters = any([query, category_slug, condition, city, min_price_raw, max_price_raw, sort_key != "newest"])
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
            "saved_ids": saved_ids,
            "filters": {
                "q": query,
                "category": category_slug,
                "condition": condition,
                "city": city,
                "min_price": min_price_raw,
                "max_price": max_price_raw,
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

    is_saved = False
    saved_ids = set()
    if request.user.is_authenticated:
        saved_ids = set(
            SavedListing.objects.filter(user=request.user).values_list("listing_id", flat=True)
        )
        is_saved = listing.pk in saved_ids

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
            "is_saved": is_saved,
            "saved_ids": saved_ids,
            "enquiry_form": enquiry_form,
            "related_listings": related_listings,
        },
    )


@login_required
def toggle_saved_listing(request, pk):
    if request.method != "POST":
        return redirect("listings:detail", pk=pk)
    listing = get_object_or_404(MachineryListing, pk=pk, status=MachineryListing.Status.ACTIVE)
    saved, created = SavedListing.objects.get_or_create(user=request.user, listing=listing)
    if created:
        messages.success(request, f"Saved '{listing.title}' to your shortlist.")
    else:
        saved.delete()
        messages.info(request, f"Removed '{listing.title}' from your shortlist.")

    next_url = request.POST.get("next", "")
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect("listings:detail", pk=pk)


@login_required
def saved_listings(request):
    items = (
        SavedListing.objects.filter(user=request.user, listing__status=MachineryListing.Status.ACTIVE)
        .select_related("listing", "listing__category")
    )
    listings = [entry.listing for entry in items]
    compare_ids = ",".join(str(item.pk) for item in listings[:3])
    return render(
        request,
        "listings/saved_listings.html",
        {
            "listings": listings,
            "saved_ids": {item.pk for item in listings},
            "compare_ids": compare_ids,
        },
    )


def compare_listings(request):
    raw_ids = request.GET.get("ids", "")
    parsed_ids = []
    for token in raw_ids.split(","):
        token = token.strip()
        if token.isdigit():
            val = int(token)
            if val not in parsed_ids:
                parsed_ids.append(val)
        if len(parsed_ids) >= 3:
            break

    selected = []
    if parsed_ids:
        by_id = {
            item.pk: item
            for item in MachineryListing.objects.filter(
                pk__in=parsed_ids,
                status=MachineryListing.Status.ACTIVE,
            ).select_related("category", "seller")
        }
        selected = [by_id[i] for i in parsed_ids if i in by_id]

    available_listings = (
        MachineryListing.objects.filter(status=MachineryListing.Status.ACTIVE)
        .select_related("category")
        .order_by("-created_at")[:30]
    )
    return render(
        request,
        "listings/compare.html",
        {
            "selected": selected,
            "selected_ids": [item.pk for item in selected],
            "available_listings": available_listings,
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
