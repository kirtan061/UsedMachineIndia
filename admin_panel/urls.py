from django.urls import path

from . import views

app_name = "admin_panel"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("sellers/<int:pk>/toggle-verify/", views.toggle_seller_verification, name="toggle_seller_verify"),
    path("listings/<int:pk>/status/", views.update_listing_status, name="update_listing_status"),
]
