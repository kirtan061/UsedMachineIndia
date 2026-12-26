from django.urls import path

from . import views

app_name = "enquiries"

urlpatterns = [
    path("submit/<int:listing_pk>/", views.submit_enquiry, name="submit"),
    path("my/", views.my_enquiries, name="my_enquiries"),
    path("received/", views.seller_enquiries, name="seller_enquiries"),
    path("<int:pk>/status/", views.update_enquiry_status, name="update_status"),
    path("<int:pk>/cancel/", views.cancel_enquiry, name="cancel"),
]
