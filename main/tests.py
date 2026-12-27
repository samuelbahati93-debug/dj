from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import ToDoList


class LoginRequiredTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="testuser", password="testpassword123"
        )
        self.todo = ToDoList.objects.create(name="My list")
        self.protected_urls = [
            reverse("root"),
            reverse("home"),
            reverse("create"),
            reverse("index", args=[self.todo.id]),
        ]

    def test_anonymous_users_are_redirected_to_login(self):
        for url in self.protected_urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertRedirects(response, f"{reverse('login')}?next={url}")

    def test_logged_in_users_can_access_content(self):
        self.client.force_login(self.user)
        for url in self.protected_urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_login_and_register_are_public(self):
        for name in ("login", "register"):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_login_returns_to_requested_page(self):
        url = reverse("index", args=[self.todo.id])
        response = self.client.post(
            f"{reverse('login')}?next={url}",
            {"username": "testuser", "password": "testpassword123"},
        )
        self.assertRedirects(response, url)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_logout_restricts_access_again(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)
        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("login"))
        self.assertRedirects(
            self.client.get(reverse("home")),
            f"{reverse('login')}?next={reverse('home')}",
        )

    def test_registration_logs_user_in_and_grants_access(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "newuser",
                "email": "new@example.com",
                "password1": "ComplexPass123!",
                "password2": "ComplexPass123!",
            },
        )
        self.assertRedirects(response, reverse("home"))
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)
