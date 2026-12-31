from django.urls import path

from . import views

app_name = "listings"

urlpatterns = [
    path("", views.listing_list, name="list"),
    path("saved/", views.saved_listings, name="saved"),
    path("compare/", views.compare_listings, name="compare"),
    path("create/", views.listing_create, name="create"),
    path("<int:pk>/", views.listing_detail, name="detail"),
    path("<int:pk>/save/", views.toggle_saved_listing, name="toggle_save"),
    path("<int:pk>/edit/", views.listing_edit, name="edit"),
    path("<int:pk>/delete/", views.listing_delete, name="delete"),
]
