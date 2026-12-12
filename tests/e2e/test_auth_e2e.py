import os
import uuid
from playwright.sync_api import Page, expect

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000")


def generate_user():
    uid = uuid.uuid4().hex[:8]
    return {
        "username": f"user_{uid}",
        "email": f"user_{uid}@example.com",
        "first_name": "Venkata",
        "last_name": "Tester",
        "password": "SecurePass123!",
    }


def test_positive_registration_and_login(page: Page):
    user = generate_user()

    # 1. Positive Registration
    page.goto(f"{BASE_URL}/register")
    page.fill("#username", user["username"])
    page.fill("#email", user["email"])
    page.fill("#first_name", user["first_name"])
    page.fill("#last_name", user["last_name"])
    page.fill("#password", user["password"])
    page.fill("#confirm_password", user["password"])

    with page.expect_response(lambda res: "/auth/register" in res.url) as reg_res:
        page.click('button[type="submit"]')

    assert reg_res.value.status == 201
    expect(page.locator("#successAlert")).to_be_visible()
    expect(page.locator("#successMessage")).to_contain_text("Registration successful")

    # Wait for automatic redirect to /login (2s timer in register.html)
    page.wait_for_url(f"{BASE_URL}/login", timeout=5000)

    # 2. Positive Login
    page.fill("#username", user["username"])
    page.fill("#password", user["password"])

    with page.expect_response(lambda res: "/auth/login" in res.url) as login_res:
        page.click('button[type="submit"]')

    assert login_res.value.status == 200
    expect(page.locator("#successAlert")).to_be_visible()
    expect(page.locator("#successMessage")).to_contain_text("Login successful")

    # Verify JWT tokens stored in localStorage before/after redirect to /dashboard
    page.wait_for_url(f"{BASE_URL}/dashboard", timeout=5000)
    access_token = page.evaluate("localStorage.getItem('access_token')")
    stored_username = page.evaluate("localStorage.getItem('username')")
    assert access_token is not None and len(access_token) > 20
    assert stored_username == user["username"]


def test_negative_register_short_password(page: Page):
    user = generate_user()

    page.goto(f"{BASE_URL}/register")
    page.fill("#username", user["username"])
    page.fill("#email", user["email"])
    page.fill("#first_name", user["first_name"])
    page.fill("#last_name", user["last_name"])
    page.fill("#password", "Short1!")
    page.fill("#confirm_password", "Short1!")
    page.click('button[type="submit"]')

    expect(page.locator("#errorAlert")).to_be_visible()
    expect(page.locator("#errorMessage")).to_contain_text("at least 8 characters")


def test_negative_login_wrong_password(page: Page):
    user = generate_user()

    # Register valid user via API so this test is isolated from UI registration
    api_res = page.request.post(
        f"{BASE_URL}/auth/register",
        data={
            "username": user["username"],
            "email": user["email"],
            "first_name": user["first_name"],
            "last_name": user["last_name"],
            "password": user["password"],
            "confirm_password": user["password"],
        },
    )
    assert api_res.status == 201

    # Attempt UI login with wrong password (8+ chars to pass UserLogin schema check)
    page.goto(f"{BASE_URL}/login")
    page.fill("#username", user["username"])
    page.fill("#password", "WrongPass123!")

    with page.expect_response(lambda res: "/auth/login" in res.url) as login_res:
        page.click('button[type="submit"]')

    assert login_res.value.status == 401
    expect(page.locator("#errorAlert")).to_be_visible()
    expect(page.locator("#errorMessage")).to_contain_text("Invalid username or password")