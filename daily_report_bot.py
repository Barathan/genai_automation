import pyautogui
import pyperclip
import time
import subprocess
from datetime import datetime
import os

# -----------------------------
# Configuration
# -----------------------------

SAVE_FOLDER = os.getcwd()

TODAY_DATE = datetime.now().strftime("%Y-%m-%d")
CURRENT_TIME = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

EXCEL_FILENAME = f"daily_report_{TODAY_DATE}.xlsx"
SCREENSHOT_FILENAME = f"daily_report_{TODAY_DATE}.png"

EXCEL_PATH = os.path.join(SAVE_FOLDER, EXCEL_FILENAME)
SCREENSHOT_PATH = os.path.join(SAVE_FOLDER, SCREENSHOT_FILENAME)

WEBSITE_URL = "https://wttr.in"

pyautogui.PAUSE = 1
pyautogui.FAILSAFE = True

# -----------------------------
# Step 1: Open Chrome
# -----------------------------

print("Opening Chrome...")

subprocess.Popen("start chrome", shell=True)

time.sleep(5)

# Focus address bar
pyautogui.hotkey("ctrl", "l")
pyautogui.write(WEBSITE_URL, interval=0.05)
pyautogui.press("enter")

print("Waiting for website to load...")
time.sleep(6)

# -----------------------------
# Step 2: Copy weather data
# -----------------------------

print("Copying weather information...")

# Select all text on page
pyautogui.hotkey("ctrl", "a")
time.sleep(1)

pyautogui.hotkey("ctrl", "c")
time.sleep(2)

page_text = pyperclip.paste()

weather_info = "Weather data unavailable"

if page_text.strip():
    first_line = page_text.splitlines()[0].strip()

    if first_line:
        weather_info = first_line

print("Captured Data:", weather_info)

# Generate comment
comment = "Good for outdoor activities"

if "rain" in weather_info.lower():
    comment = "Carry an umbrella"

elif "storm" in weather_info.lower():
    comment = "Weather caution advised"

# -----------------------------
# Step 3: Open Excel
# -----------------------------

print("Opening Excel...")

subprocess.Popen("start et", shell=True)

time.sleep(10)

# -----------------------------
# Step 4: Enter data
# -----------------------------

print("Creating report...")

# Headers
pyautogui.write("Date & Time")
pyautogui.press("tab")

pyautogui.write("Fetched Data")
pyautogui.press("tab")

pyautogui.write("Comment")

# Move to next row
pyautogui.press("enter")

# Data row
pyautogui.write(CURRENT_TIME)
pyautogui.press("tab")

pyautogui.write(weather_info)
pyautogui.press("tab")

pyautogui.write(comment)

time.sleep(2)

# -----------------------------
# Step 5: Save workbook
# -----------------------------

print("Saving workbook...")

pyautogui.hotkey("ctrl", "s")

time.sleep(3)

pyautogui.write(EXCEL_PATH)
time.sleep(1)

pyautogui.press("enter")

time.sleep(5)

# -----------------------------
# Step 6: Screenshot
# -----------------------------

print("Taking screenshot...")

screenshot = pyautogui.screenshot()
screenshot.save(SCREENSHOT_PATH)

print("Done!")
print("Excel File :", EXCEL_PATH)
print("Screenshot :", SCREENSHOT_PATH)