"""Check the illustrated overview offline, or pass the deployed overview URL."""
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright


def check(browser, url, width):
    page = browser.new_page(viewport={"width": width, "height": 900},
                            color_scheme="dark" if width == 375 else "light",
                            reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(url)
    assert page.locator("#walk").is_visible(), errors
    assert page.evaluate("Array.from(document.images).every(i => i.naturalWidth > 0)")
    assert page.evaluate("""Array.from(document.querySelectorAll('a[href^="#"]'))
        .every(a => document.getElementById(a.hash.slice(1)))""")
    for edit, answer, recomputed in [("8", 8, 2), ("13", 10, 1)]:
        if edit == "13":
            page.select_option("#edit", edit)
        else:
            for _ in range(3):
                page.click("#forward")
        assert page.locator("#edges path").count() == 6
        for _ in range(2):
            page.click("#forward")
        assert page.locator("#edges .marked").count() == 2
        for _ in range(3):
            page.click("#forward")
        assert page.locator("#nodes g").first.text_content() == f"Fastest{answer} s"
        assert page.locator("#nodes .done").count() == recomputed
        assert page.locator("#edges .marked").count() == 0
    page.click("#start")
    page.click("#play")
    page.click("#play")
    assert page.inner_text("#play") == "Play"
    assert page.evaluate("document.body.scrollWidth") <= width
    assert not errors, errors
    page.close()


if __name__ == "__main__":
    home = sys.argv[1]
    url = home if home.startswith("https://") else (Path(home).resolve() / "overview/index.html").as_uri()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (1280, 375, 320, 768):
            check(browser, url, width)
        browser.close()
    print("Checked overview trace and layouts")
