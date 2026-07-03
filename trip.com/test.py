from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    page.goto("https://in.trip.com/")

    page.wait_for_load_state("networkidle")
    #
    # # Open Flights if needed
    # page.get_by_text("Flights").click()

    # Destination input
    destination = page.locator("#destinationInput")

    destination.click()
    destination.fill("Ahmedabad")

    # Press Enter
    destination.press("Enter")

    page.wait_for_timeout(10000)

    page.get_by_role("button", name="Search").click()