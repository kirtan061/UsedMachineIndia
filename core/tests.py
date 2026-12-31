import shutil
import tempfile
from decimal import Decimal
from io import BytesIO

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from accounts.models import User
from core.models import ContactMessage
from enquiries.models import BuyerEnquiry
from listings.models import Category, MachineryListing
from sellers.models import SellerProfile


def make_test_image(name="machine.png"):
    buf = BytesIO()
    img = Image.new("RGB", (64, 64), color=(20, 33, 61))
    img.save(buf, format="PNG")
    buf.seek(0)
    return SimpleUploadedFile(name, buf.read(), content_type="image/png")


class MarketplaceWeek1Tests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.temp_media = tempfile.mkdtemp()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.temp_media, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.category = Category.objects.create(name="CNC & Lathe Machines", description="Precision turning units")
        self.buyer = User.objects.create_user(
            username="buyer1",
            email="buyer1@example.com",
            password="StrongPassword!123",
            role=User.Role.BUYER,
            city="Surat",
            state="Gujarat",
        )
        self.seller = User.objects.create_user(
            username="seller1",
            email="seller1@example.com",
            password="StrongPassword!123",
            role=User.Role.SELLER,
            company_name="Patel Industrial Works",
            city="Ahmedabad",
            state="Gujarat",
        )
        self.seller_profile = SellerProfile.objects.create(
            user=self.seller,
            business_name="Patel Industrial Works",
            city="Ahmedabad",
            state="Gujarat",
        )
        self.other_seller = User.objects.create_user(
            username="seller2",
            email="seller2@example.com",
            password="StrongPassword!123",
            role=User.Role.SELLER,
        )
        self.admin = User.objects.create_user(
            username="admin1",
            email="admin1@example.com",
            password="StrongPassword!123",
            role=User.Role.ADMIN,
            is_staff=True,
        )
        self.listing = MachineryListing.objects.create(
            seller=self.seller,
            category=self.category,
            title="CNC Lathe LMW LL20T",
            brand="LMW",
            model_name="LL20T",
            year_of_manufacture=2021,
            condition=MachineryListing.Condition.GOOD,
            price=Decimal("850000.00"),
            location_city="Ahmedabad",
            location_state="Gujarat",
            specifications="Max turning dia 320mm, 15kW spindle",
            status=MachineryListing.Status.ACTIVE,
        )

    def test_all_six_apps_registered_and_public_pages_ok(self):
        for app in ("core", "accounts", "listings", "enquiries", "sellers", "dashboard"):
            self.assertTrue(any(entry.startswith(app) for entry in settings.INSTALLED_APPS), f"Missing {app}")

        for url_name in ("core:home", "core:about", "core:contact", "listings:list", "sellers:list", "accounts:login", "accounts:register"):
            resp = self.client.get(reverse(url_name))
            self.assertEqual(resp.status_code, 200, f"{url_name} returned {resp.status_code}")

    def test_contact_form_valid_and_invalid(self):
        bad = self.client.post(
            reverse("core:contact"),
            {"name": "A", "email": "not-an-email", "subject": "Hi", "message": "Test"},
        )
        self.assertEqual(bad.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)

        good = self.client.post(
            reverse("core:contact"),
            {"name": "Ravi", "email": "ravi@example.com", "subject": "Bulk Enquiry", "message": "Looking for CNC."},
        )
        self.assertRedirects(good, reverse("core:contact"))
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_seller_registration_creates_seller_profile_and_rejects_duplicate_email(self):
        resp = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newseller",
                "first_name": "Kiran",
                "last_name": "Shah",
                "email": "newseller@example.com",
                "role": User.Role.SELLER,
                "phone": "9876543210",
                "company_name": "Shah Machines",
                "city": "Rajkot",
                "state": "Gujarat",
                "password1": "ValidPass!2026",
                "password2": "ValidPass!2026",
            },
        )
        self.assertRedirects(resp, reverse("sellers:dashboard"))
        user = User.objects.get(username="newseller")
        self.assertTrue(SellerProfile.objects.filter(user=user).exists())

        self.client.logout()
        dup = self.client.post(
            reverse("accounts:register"),
            {
                "username": "dupbuyer",
                "email": "buyer1@example.com",
                "role": User.Role.BUYER,
                "password1": "ValidPass!2026",
                "password2": "ValidPass!2026",
            },
        )
        self.assertEqual(dup.status_code, 200)
        self.assertFalse(User.objects.filter(username="dupbuyer").exists())

    def test_permission_boundaries(self):
        # Unauthenticated redirected to login
        self.assertRedirects(
            self.client.get(reverse("listings:create")),
            f"{reverse('accounts:login')}?next={reverse('listings:create')}",
        )
        self.assertRedirects(
            self.client.get(reverse("dashboard:dashboard")),
            f"{reverse('accounts:login')}?next={reverse('dashboard:dashboard')}",
        )

        # Buyer blocked from seller & admin routes
        self.client.force_login(self.buyer)
        self.assertEqual(self.client.get(reverse("listings:create")).status_code, 403)
        self.assertEqual(self.client.get(reverse("sellers:dashboard")).status_code, 403)
        self.assertEqual(self.client.get(reverse("dashboard:dashboard")).status_code, 403)

        # Other seller cannot edit or delete seller1's listing
        self.client.force_login(self.other_seller)
        self.assertEqual(self.client.get(reverse("listings:edit", args=[self.listing.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse("listings:delete", args=[self.listing.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse("dashboard:dashboard")).status_code, 403)

    def test_listing_create_with_image_and_invalid_price(self):
        with self.settings(MEDIA_ROOT=self.temp_media):
            self.client.force_login(self.seller)
            bad = self.client.post(
                reverse("listings:create"),
                {
                    "title": "Bad Price Machine",
                    "category": self.category.pk,
                    "brand": "Ace",
                    "year_of_manufacture": 2020,
                    "condition": MachineryListing.Condition.GOOD,
                    "price": "-500.00",
                    "location_city": "Rajkot",
                    "location_state": "Gujarat",
                    "specifications": "Test specs",
                    "status": MachineryListing.Status.ACTIVE,
                },
            )
            self.assertEqual(bad.status_code, 200)
            self.assertFalse(MachineryListing.objects.filter(title="Bad Price Machine").exists())

            good = self.client.post(
                reverse("listings:create"),
                {
                    "title": "Hydraulic Press 100T",
                    "category": self.category.pk,
                    "brand": "HMT",
                    "model_name": "HP-100",
                    "year_of_manufacture": 2019,
                    "condition": MachineryListing.Condition.REFURBISHED,
                    "price": "425000.00",
                    "location_city": "Rajkot",
                    "location_state": "Gujarat",
                    "specifications": "100 Ton capacity, 3-phase motor",
                    "status": MachineryListing.Status.ACTIVE,
                    "main_image": make_test_image("press.png"),
                },
            )
            created = MachineryListing.objects.get(title="Hydraulic Press 100T")
            self.assertRedirects(good, reverse("listings:detail", args=[created.pk]))
            self.assertTrue(bool(created.main_image))

    def test_buyer_enquiry_and_seller_status_update(self):
        self.client.force_login(self.buyer)
        bad = self.client.post(
            reverse("enquiries:submit", args=[self.listing.pk]),
            {"contact_phone": "9998887776", "offered_price": "-10", "message": "Interested"},
        )
        self.assertEqual(bad.status_code, 400)
        self.assertEqual(BuyerEnquiry.objects.count(), 0)

        ok = self.client.post(
            reverse("enquiries:submit", args=[self.listing.pk]),
            {"contact_phone": "9998887776", "offered_price": "800000", "message": "Can inspect Friday."},
        )
        self.assertRedirects(ok, reverse("enquiries:my_enquiries"))
        enq = BuyerEnquiry.objects.get()
        self.assertEqual(enq.status, BuyerEnquiry.Status.OPEN)

        # Seller updates status
        self.client.force_login(self.seller)
        upd = self.client.post(
            reverse("enquiries:update_status", args=[enq.pk]),
            {"status": BuyerEnquiry.Status.CONTACTED},
        )
        self.assertRedirects(upd, reverse("enquiries:seller_enquiries"))
        enq.refresh_from_db()
        self.assertEqual(enq.status, BuyerEnquiry.Status.CONTACTED)

    def test_dashboard_and_seller_verification(self):
        self.client.force_login(self.admin)
        resp = self.client.get(reverse("dashboard:dashboard"))
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(self.seller_profile.is_verified)

        toggle = self.client.post(reverse("dashboard:toggle_seller_verify", args=[self.seller_profile.pk]))
        self.assertRedirects(toggle, reverse("dashboard:dashboard"))
        self.seller_profile.refresh_from_db()
        self.assertTrue(self.seller_profile.is_verified)

    def test_listing_filters(self):
        resp = self.client.get(reverse("listings:list"), {"q": "LMW", "city": "Ahmedabad"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "CNC Lathe LMW LL20T")
        self.assertContains(resp, "₹8,50,000")

        empty = self.client.get(reverse("listings:list"), {"q": "NonExistentMachine"})
        self.assertEqual(empty.status_code, 200)
        self.assertNotContains(empty, "CNC Lathe LMW LL20T")

    def test_inr_currency_filter(self):
        from listings.templatetags.marketplace_tags import inr

        self.assertEqual(inr(850000), "8,50,000")
        self.assertEqual(inr(12500000), "1,25,00,000")
        self.assertEqual(inr(950), "950")
        self.assertEqual(inr(None), "0")

    def test_listing_sorting_and_related_listings(self):
        cheap = MachineryListing.objects.create(
            seller=self.seller,
            category=self.category,
            title="Mini Lathe Compact",
            brand="ACE",
            year_of_manufacture=2017,
            condition=MachineryListing.Condition.FAIR,
            price=Decimal("200000.00"),
            location_city="Rajkot",
            location_state="Gujarat",
            specifications="Compact benchtop lathe",
            status=MachineryListing.Status.ACTIVE,
        )
        expensive = MachineryListing.objects.create(
            seller=self.seller,
            category=self.category,
            title="Heavy CNC Turning Mill",
            brand="BFW",
            year_of_manufacture=2024,
            condition=MachineryListing.Condition.EXCELLENT,
            price=Decimal("1800000.00"),
            location_city="Pune",
            location_state="Maharashtra",
            specifications="Heavy duty CNC mill",
            status=MachineryListing.Status.ACTIVE,
        )

        asc = self.client.get(reverse("listings:list"), {"sort": "price_asc"})
        self.assertEqual(list(asc.context["listings"])[0].pk, cheap.pk)

        desc = self.client.get(reverse("listings:list"), {"sort": "price_desc"})
        self.assertEqual(list(desc.context["listings"])[0].pk, expensive.pk)

        year_desc = self.client.get(reverse("listings:list"), {"sort": "year_desc"})
        self.assertEqual(list(year_desc.context["listings"])[0].pk, expensive.pk)

        detail = self.client.get(reverse("listings:detail", args=[self.listing.pk]))
        self.assertEqual(detail.status_code, 200)
        related_pks = {item.pk for item in detail.context["related_listings"]}
        self.assertIn(cheap.pk, related_pks)
        self.assertIn(expensive.pk, related_pks)
        self.assertNotIn(self.listing.pk, related_pks)

    def test_admin_listing_status_moderation(self):
        self.client.force_login(self.admin)
        resp = self.client.post(
            reverse("dashboard:update_listing_status", args=[self.listing.pk]),
            {"status": MachineryListing.Status.SOLD},
        )
        self.assertRedirects(resp, reverse("dashboard:dashboard"))
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.status, MachineryListing.Status.SOLD)

        dash = self.client.get(reverse("dashboard:dashboard"))
        self.assertContains(dash, "Listings Moderation")
        self.assertContains(dash, "Recent Buyer Enquiries")
        self.assertContains(dash, "Contact Messages")

    def test_seller_directory_search_and_verified_filter(self):
        unverified_user = User.objects.create_user(
            username="unv_seller",
            email="unv@example.com",
            password="StrongPassword!123",
            role=User.Role.SELLER,
        )
        SellerProfile.objects.create(
            user=unverified_user,
            business_name="Unverified Works",
            city="Surat",
            state="Gujarat",
            is_verified=False,
        )
        self.seller_profile.is_verified = True
        self.seller_profile.save(update_fields=["is_verified"])

        verified_resp = self.client.get(reverse("sellers:list"), {"verified": "1"})
        self.assertContains(verified_resp, "Patel Industrial Works")
        self.assertNotContains(verified_resp, "Unverified Works")

        city_resp = self.client.get(reverse("sellers:list"), {"city": "Surat"})
        self.assertContains(city_resp, "Unverified Works")
        self.assertNotContains(city_resp, "Patel Industrial Works")

    def test_buyer_cancel_enquiry_and_password_change_page(self):
        enq = BuyerEnquiry.objects.create(
            listing=self.listing,
            buyer=self.buyer,
            contact_phone="9998887776",
            message="Checking availability",
            status=BuyerEnquiry.Status.OPEN,
        )
        # Other user cannot cancel buyer's enquiry
        self.client.force_login(self.other_seller)
        self.assertEqual(self.client.post(reverse("enquiries:cancel", args=[enq.pk])).status_code, 403)
        self.assertTrue(BuyerEnquiry.objects.filter(pk=enq.pk).exists())

        # Buyer cancels own open enquiry and can open password change page
        self.client.force_login(self.buyer)
        resp = self.client.post(reverse("enquiries:cancel", args=[enq.pk]))
        self.assertRedirects(resp, reverse("enquiries:my_enquiries"))
        self.assertFalse(BuyerEnquiry.objects.filter(pk=enq.pk).exists())
        self.assertEqual(self.client.get(reverse("accounts:password_change")).status_code, 200)

    def test_week2_public_pages_and_navigation_links(self):
        for url_name in ("core:home", "core:about", "core:how_it_works", "core:seller_info", "core:contact"):
            resp = self.client.get(reverse(url_name))
            self.assertEqual(resp.status_code, 200, f"{url_name} failed")
            # Shared layout links reach catalogue, how-it-works, seller-info, and registration
            self.assertContains(resp, reverse("listings:list"))
            self.assertContains(resp, reverse("core:how_it_works"))
            self.assertContains(resp, reverse("core:seller_info"))
            self.assertContains(resp, reverse("accounts:register"))

        how = self.client.get(reverse("core:how_it_works"))
        self.assertContains(how, "Buying Used Machinery")
        self.assertContains(how, "Selling Used Machinery")

        seller_page = self.client.get(reverse("core:seller_info"))
        self.assertContains(seller_page, "Why List on UsedMachineIndia?")
        self.assertContains(seller_page, "CNC &amp; Lathe Machines")

    def test_role_preselection_on_registration(self):
        seller_reg = self.client.get(reverse("accounts:register") + "?role=SELLER")
        self.assertEqual(seller_reg.status_code, 200)
        self.assertEqual(seller_reg.context["form"].initial.get("role"), User.Role.SELLER)
        self.assertContains(seller_reg, "Pre-selected role:")

        buyer_reg = self.client.get(reverse("accounts:register") + "?role=BUYER")
        self.assertEqual(buyer_reg.status_code, 200)
        self.assertEqual(buyer_reg.context["form"].initial.get("role"), User.Role.BUYER)

        # Invalid or privileged role query parameters must not be preselected
        admin_reg = self.client.get(reverse("accounts:register") + "?role=ADMIN")
        self.assertEqual(admin_reg.status_code, 200)
        self.assertEqual(admin_reg.context["preselected_role"], "")

        # POSTing role=ADMIN must be rejected by registration form
        bad_post = self.client.post(
            reverse("accounts:register"),
            {
                "username": "badadmin",
                "email": "badadmin@example.com",
                "role": User.Role.ADMIN,
                "password1": "ValidPass!2026",
                "password2": "ValidPass!2026",
            },
        )
        self.assertEqual(bad_post.status_code, 200)
        self.assertFalse(User.objects.filter(username="badadmin").exists())

    def test_week2_home_seller_info_and_status_filtering(self):
        inactive_listing = MachineryListing.objects.create(
            seller=self.seller,
            category=self.category,
            title="Hidden Inactive Machine",
            brand="HMT",
            year_of_manufacture=2018,
            condition=MachineryListing.Condition.GOOD,
            price=Decimal("300000.00"),
            location_city="Ahmedabad",
            location_state="Gujarat",
            specifications="Inactive specs",
            status=MachineryListing.Status.INACTIVE,
        )

        home = self.client.get(reverse("core:home"))
        self.assertEqual(home.status_code, 200)
        self.assertContains(home, "CNC Lathe LMW LL20T")
        self.assertNotContains(home, "Hidden Inactive Machine")
        self.assertEqual(home.context["stats"]["listings"], 1)
        self.assertEqual(home.context["stats"]["sellers"], 1)
        self.assertContains(home, "Registered Sellers")

        # Non-active listing detail blocked for anonymous & other buyers, allowed for owner
        self.assertEqual(self.client.get(reverse("listings:detail", args=[inactive_listing.pk])).status_code, 403)
        self.client.force_login(self.buyer)
        self.assertEqual(self.client.get(reverse("listings:detail", args=[inactive_listing.pk])).status_code, 403)
        self.client.force_login(self.seller)
        self.assertEqual(self.client.get(reverse("listings:detail", args=[inactive_listing.pk])).status_code, 200)

        # Seller detail hides inactive listings and renders listing card
        seller_detail = self.client.get(reverse("sellers:detail", args=[self.seller_profile.pk]))
        self.assertEqual(seller_detail.status_code, 200)
        self.assertContains(seller_detail, "CNC Lathe LMW LL20T")
        self.assertNotContains(seller_detail, "Hidden Inactive Machine")

        # Authenticated seller sees Post a Machine CTA on seller_info
        seller_info = self.client.get(reverse("core:seller_info"))
        self.assertEqual(seller_info.status_code, 200)
        self.assertContains(seller_info, reverse("listings:create"))
        self.assertContains(seller_info, reverse("sellers:dashboard"))

        # Authenticated user visiting register is redirected to profile
        self.assertRedirects(self.client.get(reverse("accounts:register")), reverse("accounts:profile"))

    def test_saved_shortlist_compare_and_price_filters(self):
        from listings.models import SavedListing

        second = MachineryListing.objects.create(
            seller=self.seller,
            category=self.category,
            title="Budget Lathe 500",
            brand="ACE",
            year_of_manufacture=2020,
            condition=MachineryListing.Condition.GOOD,
            price=Decimal("250000.00"),
            location_city="Rajkot",
            location_state="Gujarat",
            specifications="Budget industrial lathe",
            status=MachineryListing.Status.ACTIVE,
        )

        # Unauthenticated users redirected when accessing shortlist/save
        self.assertRedirects(
            self.client.get(reverse("listings:saved")),
            f"{reverse('accounts:login')}?next={reverse('listings:saved')}",
        )

        # Save and unsave toggle for buyer
        self.client.force_login(self.buyer)
        save_resp = self.client.post(reverse("listings:toggle_save", args=[self.listing.pk]))
        self.assertRedirects(save_resp, reverse("listings:detail", args=[self.listing.pk]))
        self.assertTrue(SavedListing.objects.filter(user=self.buyer, listing=self.listing).exists())

        saved_page = self.client.get(reverse("listings:saved"))
        self.assertContains(saved_page, self.listing.title)

        unsave_resp = self.client.post(reverse("listings:toggle_save", args=[self.listing.pk]))
        self.assertRedirects(unsave_resp, reverse("listings:detail", args=[self.listing.pk]))
        self.assertFalse(SavedListing.objects.filter(user=self.buyer, listing=self.listing).exists())

        # Price range filtering
        mid = self.client.get(reverse("listings:list"), {"min_price": "500000", "max_price": "900000"})
        self.assertContains(mid, self.listing.title)
        self.assertNotContains(mid, second.title)

        low = self.client.get(reverse("listings:list"), {"max_price": "300000"})
        self.assertContains(low, second.title)
        self.assertNotContains(low, self.listing.title)

        # Side-by-side compare view
        cmp_resp = self.client.get(reverse("listings:compare"), {"ids": f"{self.listing.pk},{second.pk}"})
        self.assertEqual(cmp_resp.status_code, 200)
        self.assertContains(cmp_resp, self.listing.title)
        self.assertContains(cmp_resp, second.title)
        self.assertContains(cmp_resp, "₹8,50,000")
        self.assertContains(cmp_resp, "₹2,50,000")

        # Detail page includes EMI calculator, Copy Link & Print Spec Sheet controls
        detail = self.client.get(reverse("listings:detail", args=[self.listing.pk]))
        self.assertContains(detail, "emiCalculator")
        self.assertContains(detail, "copyShareLink")
        self.assertContains(detail, "printSpecSheet")

    def test_contact_whitespace_validation_and_error_message_tag(self):
        from django.contrib.messages import constants as message_constants

        self.assertEqual(settings.MESSAGE_TAGS.get(message_constants.ERROR), "danger")

        whitespace = self.client.post(
            reverse("core:contact"),
            {"name": "   ", "email": "valid@example.com", "subject": "   ", "message": "   "},
        )
        self.assertEqual(whitespace.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)


class Week1SetupSmokeTests(TestCase):
    """Step 2 smoke checks: server/app registration, URL routing, static/media config, and responsive layout."""

    def test_apps_and_static_media_configuration(self):
        for app in ("core", "accounts", "listings", "enquiries", "sellers", "dashboard"):
            self.assertTrue(any(entry.startswith(app) for entry in settings.INSTALLED_APPS))
        self.assertTrue(settings.BASE_DIR.joinpath("templates").is_dir())
        self.assertTrue(settings.BASE_DIR.joinpath("static").is_dir())
        self.assertTrue(settings.BASE_DIR.joinpath("media").is_dir())
        self.assertEqual(settings.STATIC_URL, "/static/")
        self.assertEqual(settings.MEDIA_URL, "/media/")

    def test_url_routing_and_responsive_base_layout(self):
        for url_name in ("core:home", "core:about", "core:how_it_works", "core:seller_info", "core:contact", "listings:list", "sellers:list"):
            resp = self.client.get(reverse(url_name))
            self.assertEqual(resp.status_code, 200)
            self.assertContains(resp, 'name="viewport"')
            self.assertContains(resp, "navbar-toggler")
            self.assertContains(resp, "css/style.css")
