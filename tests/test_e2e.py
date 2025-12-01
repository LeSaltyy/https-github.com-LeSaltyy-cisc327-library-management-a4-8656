import uuid
import pytest
from playwright.sync_api import sync_playwright

BASE_URL = "http://localhost:5000"


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        yield browser
        browser.close()


@pytest.fixture
def page(browser):
    page = browser.new_page()
    yield page
    page.close()


def test_add_book_appears_in_catalog(page):
    unique_suffix = str(uuid.uuid4())[:8]
    title = f"E2E Test Book {unique_suffix}"
    author = "Test Author"
    isbn = f"9780000000{unique_suffix[:3]}"
    copies = "3"

    page.goto(f"{BASE_URL}/add_book")

    page.fill("input[name='title']", title)
    page.fill("input[name='author']", author)
    page.fill("input[name='isbn']", isbn)
    page.fill("input[name='total_copies']", copies)

    page.click("button[type='submit']")
    page.wait_for_load_state("networkidle")

    page.goto(f"{BASE_URL}/catalog")
    page.wait_for_timeout(300)

    html = page.content()

    assert title in html
    assert author in html
    assert isbn in html


def test_borrow_book_flow(page):
    unique_suffix = str(uuid.uuid4())[:8]
    title = f"E2E Borrow Book {unique_suffix}"
    author = "Borrow Author"
    isbn = f"9780000000{unique_suffix[:3]}"
    copies = "1"
    patron_id = "123456" 

    page.goto(f"{BASE_URL}/add_book")
    page.fill("input[name='title']", title)
    page.fill("input[name='author']", author)
    page.fill("input[name='isbn']", isbn)
    page.fill("input[name='total_copies']", copies)
    page.click("button[type='submit']")
    page.wait_for_load_state("networkidle")

    page.goto(f"{BASE_URL}/catalog")
    page.wait_for_selector(f"text={title}")

    page.fill(f"tr:has-text('{title}') input[name='patron_id']", patron_id)
    page.click(f"tr:has-text('{title}') button[type='submit']")
    page.wait_for_load_state("networkidle")

    html = page.content()

    assert title in html

    assert ("borrow" in html.lower()) or ("success" in html.lower())
