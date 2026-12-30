from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("how-it-works/", views.how_it_works, name="how_it_works"),
    path("seller-info/", views.seller_info, name="seller_info"),
    path("contact/", views.contact, name="contact"),
]
