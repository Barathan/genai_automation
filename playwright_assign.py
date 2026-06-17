import os
import json
import random
import traceback
from datetime import datetime

import pandas as pd

from playwright.sync_api import sync_playwright


# -----------------------------
# CONFIG
# -----------------------------
WHATSAPP_URL = "https://web.whatsapp.com"
CONTACT_FILE = "D:\\GenAI Program\\whatsapp_automation\\contacts.xlsx"

PROFILE_DIR = "whatsapp_profile"
SCREENSHOT_DIR = "screenshots"

os.makedirs(SCREENSHOT_DIR, exist_ok=True)


# -----------------------------
# HELPERS
# -----------------------------
def human_delay(page, minimum=2000, maximum=5000):
    delay = random.randint(minimum, maximum)
    page.wait_for_timeout(delay)


def build_message(template, name):
    if pd.isna(template):
        template = "Hello {name}"

    return str(template).replace("{name}", str(name))


def save_reports(results):
    today = datetime.now().strftime("%Y-%m-%d")

    json_file = f"whatsapp_report_{today}.json"
    excel_file = f"whatsapp_report_{today}.xlsx"

    # JSON report
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4, ensure_ascii=False)

    # Excel summary
    summary = []

    for item in results:
        summary.append({
            "Name": item.get("name"),
            "Phone": item.get("phone"),
            "Status": item.get("status"),
            "Timestamp": item.get("timestamp"),
            "Screenshot": item.get("screenshot")
        })

    pd.DataFrame(summary).to_excel(excel_file, index=False)

    print(f"\nSaved JSON : {json_file}")
    print(f"Saved Excel: {excel_file}")


# -----------------------------
# LOGIN
# -----------------------------
def wait_for_login(page):
    page.goto(WHATSAPP_URL, wait_until="domcontentloaded")

    print("Waiting for WhatsApp Web...")

    try:
        page.wait_for_selector(
            'div[contenteditable="true"]',
            timeout=60000
        )
        print("Logged in successfully.")
        return

    except:
        print("\nScan QR Code using your phone.")
        print("Waiting up to 1 minutes...\n")

        page.wait_for_selector(
            'div[contenteditable="true"]',
            timeout=180000
        )

        print("Login successful.")


# -----------------------------
# OPEN CHAT
# -----------------------------
def open_chat(page, phone):
    """
    Opens a chat directly using wa.me URL.
    More reliable than searching.
    """

    phone = str(phone).replace("+", "").strip()

    url = (
        f"https://web.whatsapp.com/send"
        f"?phone={phone}"
        f"&text&app_absent=0"
    )

    page.goto(url, wait_until="domcontentloaded")

    page.wait_for_load_state("networkidle")

    human_delay(page)

    try:
        page.wait_for_selector(
            'div[contenteditable="true"][data-tab]',
            timeout=15000
        )
        return True

    except:
        return False


# -----------------------------
# SEND MESSAGE
# -----------------------------
def send_message(page, message):
    try:
        input_box = page.locator(
            'div[contenteditable="true"][data-tab]'
        ).last

        input_box.click()

        human_delay(page)

        input_box.fill(message)

        human_delay(page)

        page.keyboard.press("Enter")

        human_delay(page)

        return True

    except:
        return False


# -----------------------------
# SCREENSHOT
# -----------------------------
def take_message_screenshot(page, name):
    timestamp = datetime.now().strftime("%H%M%S")

    filename = (
        f"{SCREENSHOT_DIR}/"
        f"{name}_{timestamp}.png"
    )

    page.screenshot(path=filename)

    return filename


# -----------------------------
# EXTRACT LAST 3 CONTACT MSGS
# -----------------------------
def extract_last_3_messages(page):
    """
    Attempts to extract incoming messages.

    WhatsApp DOM changes frequently,
    so selectors may need adjustments.
    """

    extracted = []

    try:
        message_blocks = page.locator(
            "div.message-in"
        )

        count = message_blocks.count()

        start = max(0, count - 3)

        for i in range(start, count):
            text = message_blocks.nth(i).inner_text()
            extracted.append(text)

    except:
        pass

    return extracted


# -----------------------------
# PROCESS CONTACT
# -----------------------------
def process_contact(page, row):
    name = str(row["Name"]).strip()
    phone = str(row["Phone"]).strip()

    template = row.get("Message", "")
    message = build_message(template, name)

    result = {
        "name": name,
        "phone": phone,
        "message_sent": message,
        "status": "FAILED",
        "timestamp": str(datetime.now()),
        "last_3_messages": [],
        "screenshot": ""
    }

    try:
        print(f"\nProcessing: {name} ({phone})")

        success = open_chat(page, phone)

        if not success:
            result["status"] = "CONTACT_NOT_FOUND"
            return result

        human_delay(page)

        sent = send_message(page, message)

        if not sent:
            result["status"] = "SEND_FAILED"
            return result

        screenshot = take_message_screenshot(page, name)

        result["screenshot"] = screenshot

        human_delay(page)

        result["last_3_messages"] = (
            extract_last_3_messages(page)
        )

        result["status"] = "SENT"

    except Exception as e:
        result["status"] = f"ERROR: {str(e)}"

        traceback.print_exc()

    return result


# -----------------------------
# MAIN
# -----------------------------
def main():

    if not os.path.exists(CONTACT_FILE):
        print(
            f"{CONTACT_FILE} not found."
        )
        return

    contacts = pd.read_excel(CONTACT_FILE)

    all_results = []

    with sync_playwright() as p:

        browser = p.chromium.launch_persistent_context(
            PROFILE_DIR,
            headless=False
        )

        page = browser.new_page()

    #    wait_for_login(page)

        open_chat(page, "9171888471")  # Dummy number to ensure page is loaded

        for _, row in contacts.iterrows():

            result = process_contact(
                page,
                row
            )

            all_results.append(result)

            # Human-like delay
            human_delay(
                page,
                minimum=3000,
                maximum=6000
            )

        save_reports(all_results)
        
        page.screenshot(path="whatsapp_debug.png", full_page=True)

        print("\nCompleted.")

        browser.close()


if __name__ == "__main__":
    main()