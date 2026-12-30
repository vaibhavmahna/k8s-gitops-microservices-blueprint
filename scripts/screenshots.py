"""Screenshot the Argo CD UI of the throwaway demo cluster."""
import os
import sys

from playwright.sync_api import sync_playwright

BASE = "https://localhost:8443"
APP = "microservices-app-prod"

out = sys.argv[1]
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(ignore_https_errors=True, viewport={"width": 1600, "height": 900})
    page.goto(f"{BASE}/login")
    page.fill("input[name=username]", "admin")
    page.fill("input[name=password]", os.environ["ARGOCD_PASSWORD"])
    page.click("button[type=submit]")
    page.wait_for_url("**/applications**")

    page.goto(f"{BASE}/applications/argocd/{APP}?view=tree&resource=")
    page.get_by_text("Synced").first.wait_for()
    page.wait_for_timeout(5000)
    page.screenshot(path=f"{out}/argocd-sync.png")

    page.goto(f"{BASE}/applications/argocd/{APP}?view=pods&resource=")
    page.wait_for_timeout(5000)
    page.screenshot(path=f"{out}/argocd-pods.png")
    browser.close()
