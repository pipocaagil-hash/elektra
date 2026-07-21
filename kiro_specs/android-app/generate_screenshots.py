"""
Generate PNG screenshots from all HTML mockups using Selenium + headless Chrome.
Output: mockups-png/{screen}-pt-BR.png  and  mockups-png/{screen}-en.png
"""

import os
import time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ── paths ──────────────────────────────────────────────────────────────────────
BASE_DIR   = Path(__file__).parent
MOCKUP_DIR = BASE_DIR / "mockups"
OUT_DIR    = BASE_DIR / "mockups-png"
OUT_DIR.mkdir(exist_ok=True)

# ── mockup files ───────────────────────────────────────────────────────────────
MOCKUPS = [
    ("login-mockup.html",           "login-mockup"),
    ("map-mockup.html",             "map-mockup"),
    ("filter-mockup.html",          "filter-mockup"),
    ("detail-mockup.html",          "detail-mockup"),
    ("feedback-mockup.html",        "feedback-mockup"),
    ("checkin-mockup.html",         "checkin-mockup"),
    ("checkin-history-mockup.html", "checkin-history-mockup"),
    ("reports-mockup.html",         "reports-mockup"),
    ("settings-mockup.html",        "settings-mockup"),
    ("index.html",                  "index"),
]

PTBR_VARIANTS = [
    ("login-mockup-pt-BR.html", "login-mockup-pt-BR"),
    ("map-mockup-pt-BR.html",   "map-mockup-pt-BR"),
]

PT_SELECTORS = [
    "button[onclick*='pt']",
    "button[data-lang='pt']",
    ".lang-btn[data-lang='pt']",
    "#lang-pt",
    "button.pt",
    "[id*='pt']",
]

# ── Chrome setup ───────────────────────────────────────────────────────────────
def make_driver(width=390, height=844):
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    opts.add_argument(f"--window-size={width},{height}")
    opts.add_argument("--force-device-scale-factor=2")
    opts.add_argument("--hide-scrollbars")
    chrome_bin = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if os.path.exists(chrome_bin):
        opts.binary_location = chrome_bin
    return webdriver.Chrome(options=opts)


def screenshot(driver, html_path: Path, out_path: Path, lang_selector=None):
    url = html_path.as_uri()
    driver.get(url)
    time.sleep(1.5)

    if lang_selector:
        try:
            btn = WebDriverWait(driver, 2).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, lang_selector))
            )
            btn.click()
            time.sleep(0.8)
        except Exception:
            pass

    total_height = driver.execute_script("return document.body.scrollHeight")
    driver.set_window_size(390, max(total_height, 844))
    time.sleep(0.3)

    driver.save_screenshot(str(out_path))
    print(f"  OK  {out_path.name}")


def main():
    print(f"Output: {OUT_DIR}\n")
    driver = make_driver()

    try:
        print("=== English (default) ===")
        for html_name, stem in MOCKUPS:
            html_path = MOCKUP_DIR / html_name
            if not html_path.exists():
                print(f"  --  skipping {html_name} (not found)")
                continue
            screenshot(driver, html_path, OUT_DIR / f"{stem}-en.png")

        print("\n=== PT-BR (via language toggle) ===")
        for html_name, stem in MOCKUPS:
            html_path = MOCKUP_DIR / html_name
            if not html_path.exists():
                continue
            out = OUT_DIR / f"{stem}-pt-BR.png"
            toggled = False
            for sel in PT_SELECTORS:
                html_path2 = MOCKUP_DIR / html_name
                driver.get(html_path2.as_uri())
                time.sleep(1.2)
                try:
                    btn = WebDriverWait(driver, 1).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, sel))
                    )
                    btn.click()
                    time.sleep(0.8)
                    total_height = driver.execute_script("return document.body.scrollHeight")
                    driver.set_window_size(390, max(total_height, 844))
                    time.sleep(0.3)
                    driver.save_screenshot(str(out))
                    print(f"  OK  {out.name}  (toggled with {sel})")
                    toggled = True
                    break
                except Exception:
                    continue
            if not toggled:
                screenshot(driver, html_path, out)

        print("\n=== Dedicated PT-BR files ===")
        for html_name, stem in PTBR_VARIANTS:
            html_path = MOCKUP_DIR / html_name
            if not html_path.exists():
                print(f"  --  skipping {html_name} (not found)")
                continue
            screenshot(driver, html_path, OUT_DIR / f"{stem}.png")

    finally:
        driver.quit()

    print(f"\nDone. Files in {OUT_DIR}")


if __name__ == "__main__":
    main()
