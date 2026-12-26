from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import seller_required
from listings.models import MachineryListing

from .forms import BuyerEnquiryForm, EnquiryStatusForm
from .models import BuyerEnquiry


@login_required
def submit_enquiry(request, listing_pk):
    listing = get_object_or_404(MachineryListing, pk=listing_pk, status=MachineryListing.Status.ACTIVE)
    if request.user == listing.seller:
        messages.warning(request, "You cannot submit an enquiry on your own listing.")
        return redirect("listings:detail", pk=listing.pk)
    if request.method == "POST":
        form = BuyerEnquiryForm(request.POST)
        if form.is_valid():
            enquiry = form.save(commit=False)
            enquiry.listing = listing
            enquiry.buyer = request.user
            enquiry.save()
            messages.success(request, "Your enquiry has been sent to the seller.")
            return redirect("enquiries:my_enquiries")
        return render(
            request,
            "listings/listing_detail.html",
            {"listing": listing, "enquiry_form": form},
            status=400,
        )
    return redirect("listings:detail", pk=listing.pk)


@login_required
def my_enquiries(request):
    enquiries = (
        BuyerEnquiry.objects.filter(buyer=request.user)
        .select_related("listing", "listing__seller")
    )
    return render(request, "enquiries/my_enquiries.html", {"enquiries": enquiries})


@seller_required
def seller_enquiries(request):
    enquiries = (
        BuyerEnquiry.objects.filter(listing__seller=request.user)
        .select_related("listing", "buyer")
    )
    return render(
        request,
        "enquiries/seller_enquiries.html",
        {"enquiries": enquiries, "status_choices": BuyerEnquiry.Status.choices},
    )


@seller_required
def update_enquiry_status(request, pk):
    enquiry = get_object_or_404(BuyerEnquiry.objects.select_related("listing"), pk=pk)
    if enquiry.listing.seller != request.user and not request.user.is_admin_user:
        raise PermissionDenied("You can only manage enquiries for your own listings.")
    if request.method == "POST":
        form = EnquiryStatusForm(request.POST, instance=enquiry)
        if form.is_valid():
            form.save()
            messages.success(request, "Enquiry status updated.")
        else:
            messages.error(request, "Invalid status selected.")
    return redirect("enquiries:seller_enquiries")


@login_required
def cancel_enquiry(request, pk):
    enquiry = get_object_or_404(BuyerEnquiry, pk=pk)
    if enquiry.buyer != request.user and not request.user.is_admin_user:
        raise PermissionDenied("You can only cancel your own enquiries.")
    if request.method == "POST":
        if enquiry.status != BuyerEnquiry.Status.OPEN:
            messages.warning(request, "Only open enquiries can be cancelled.")
        else:
            enquiry.delete()
            messages.success(request, "Enquiry cancelled successfully.")
    return redirect("enquiries:my_enquiries")
