from django.urls import path

from . import views

app_name = "sellers"

urlpatterns = [
    path("", views.seller_list, name="list"),
    path("dashboard/", views.seller_dashboard, name="dashboard"),
    path("profile/edit/", views.seller_profile_edit, name="profile_edit"),
    path("<int:pk>/", views.seller_detail, name="detail"),
]
