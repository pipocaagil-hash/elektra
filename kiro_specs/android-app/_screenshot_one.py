"""Capture checkin-history-mockup-en.png."""
import os
import time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

BASE_DIR   = Path(__file__).parent
MOCKUP_DIR = BASE_DIR / "mockups"
OUT_DIR    = BASE_DIR / "mockups-png"

opts = Options()
opts.add_argument("--headless=new")
opts.add_argument("--no-sandbox")
opts.add_argument("--disable-dev-shm-usage")
opts.add_argument("--disable-gpu")
opts.add_argument("--window-size=390,844")
opts.add_argument("--force-device-scale-factor=2")
opts.add_argument("--hide-scrollbars")
chrome_bin = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
if os.path.exists(chrome_bin):
    opts.binary_location = chrome_bin

driver = webdriver.Chrome(options=opts)
try:
    html_path = MOCKUP_DIR / "checkin-history-mockup.html"
    driver.get(html_path.as_uri())
    time.sleep(1.5)
    total_height = driver.execute_script("return document.body.scrollHeight")
    driver.set_window_size(390, max(total_height, 844))
    time.sleep(0.3)
    out = OUT_DIR / "checkin-history-mockup-en.png"
    driver.save_screenshot(str(out))
    print(f"OK: {out}")
finally:
    driver.quit()
