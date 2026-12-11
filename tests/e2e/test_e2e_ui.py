"""
Browser tests of the demo UI: the happy path (buyer, then an invoice within the
limit) and an over-limit invoice showing the server's error to the user.
"""
import pytest

pytestmark = pytest.mark.e2e


def test_create_buyer_then_invoice_happy_path(live_server, page):
    page.goto(live_server + "/")

    # The form is pre-filled with Acme K.K. / 100000.
    page.click("#buyer-submit")
    page.wait_for_selector("#buyer-result.ok")
    assert "created" in page.text_content("#buyer-result")

    # The UI fills the new buyer id into the invoice form. 60,000 is within the limit.
    page.fill("#invoice-amount", "60000")
    page.click("#invoice-submit")

    page.wait_for_selector("#invoice-result.ok")
    result = page.text_content("#invoice-result")
    assert "ISSUED" in result
    assert "60000" in result


def test_invoice_over_limit_shows_error(live_server, page):
    page.goto(live_server + "/")

    page.fill("#buyer-limit", "10000")
    page.click("#buyer-submit")
    page.wait_for_selector("#buyer-result.ok")

    page.fill("#invoice-amount", "50000")
    page.click("#invoice-submit")

    page.wait_for_selector("#invoice-result.error")
    assert "Credit limit exceeded" in page.text_content("#invoice-result")
