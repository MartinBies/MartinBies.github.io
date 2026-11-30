"""Exercise the production files with Playwright and the installed Google Chrome."""
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright


@contextmanager
def serve(directory):
    class QuietHandler(SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=directory)) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()


def check_menu(page, url):
    page.goto(url)
    button = page.get_by_role("button", name="Open navigation menu")
    menu = page.locator("#primary-menu")
    button.focus()
    page.keyboard.press("Enter")
    for link in menu.get_by_role("link").all():
        expect(link).to_be_focused()
        page.keyboard.press("Tab")
    email = page.get_by_role("link", name="Email", exact=True)
    expect(email).to_be_focused()
    expect(menu).to_be_hidden()
    # A focused link must also receive a pointer hit at its visible center.
    email.click(trial=True)
    assert email.evaluate("el => getComputedStyle(el).outlineStyle !== 'none'")

    button.click()
    page.keyboard.press("Escape")
    expect(button).to_be_focused()
    expect(menu).to_be_hidden()
    button.click()
    page.locator("footer").click()
    expect(menu).to_be_hidden()
    button.click()
    page.set_viewport_size({"width": 768, "height": 850})
    expect(menu).to_be_visible()
    page.set_viewport_size({"width": 340, "height": 800})
    expect(menu).to_be_hidden()
    button.click()
    page.keyboard.press("Enter")
    expect(page).to_have_url(url + "/software/")
    expect(menu).to_be_hidden()
    print("Menu: tab order, unobscured focus, Escape, outside click, breakpoint, activation OK")


def check_contacts(page, url):
    page.goto(url)
    contact = page.get_by_role("button", name="Contact")
    address = page.locator("address")
    expect(address).to_be_hidden()
    page.get_by_role("link", name="Academic CV").click(trial=True)
    page.get_by_role("link", name="Email", exact=True).click(trial=True)
    contact.click()
    expect(address).to_be_visible()
    page.keyboard.press("Tab")
    expect(address.locator("a").first).to_be_focused()
    page.keyboard.press("Escape")
    expect(contact).to_be_focused()
    expect(address).to_be_hidden()
    contact.click()
    page.locator("footer").click()
    expect(address).to_be_hidden()
    print("Contact: direct actions, keyboard entry, Escape and outside dismissal OK")


def check_layout(page, url):
    for width in [1440, 768, 390, 320]:
        page.set_viewport_size({"width": width, "height": 900})
        for route in ["/", "/software/", "/publications/", "/events/", "/teaching/", "/404.html"]:
            page.goto(url + route)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, route)
            assert page.evaluate("parseFloat(getComputedStyle(document.body).fontSize) >= 16")
            page.keyboard.press("Tab")
            expect(page.locator(".skip-link")).to_be_focused()
            page.keyboard.press("Enter")
            expect(page.get_by_role("main")).to_be_focused()
            page.keyboard.press("Tab")
            expect(page.locator("main a").first).to_be_focused()
            if route == "/teaching/":
                resources = page.locator("main ul.resources")
                assert resources.count() == 9
                for group in resources.all():
                    assert group.evaluate("el => el.scrollWidth <= el.clientWidth")
                expect(page.get_by_role("link", name="Assignment 1 · Theory (PDF)", exact=True)).to_be_visible()
        print(f"{width}px: six pages fit; skip then Tab reaches each page's first content link")


def check_without_js(browser, url):
    page = browser.new_page(java_script_enabled=False, viewport={"width": 320, "height": 780})
    page.goto(url)
    nav = page.get_by_role("navigation", name="Primary navigation")
    for link in nav.get_by_role("link").all():
        link.click(trial=True)
    assert nav.bounding_box()["y"] + nav.bounding_box()["height"] <= page.locator("aside").bounding_box()["y"]
    expect(page.locator("address")).to_be_visible()
    for link in page.locator("aside a").all():
        link.click(trial=True)
    assert page.locator("address").bounding_box()["width"] >= 250
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.close()
    print("320px without JavaScript: navigation precedes profile; contact details and links usable")


def main():
    site = Path(__file__).resolve().parents[1] / "_site"
    with serve(site) as url, sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 340, "height": 800}, reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.expose_function("reportPolicyViolation", lambda directive: errors.append(directive))
        page.add_init_script("document.addEventListener('securitypolicyviolation', e => reportPolicyViolation(e.effectiveDirective))")
        check_menu(page, url)
        check_contacts(page, url)
        check_layout(page, url)
        check_without_js(browser, url)
        assert not errors, errors
        print(f"Chrome {browser.version}: no console errors, page errors or CSP violations")
        browser.close()


if __name__ == "__main__":
    main()
