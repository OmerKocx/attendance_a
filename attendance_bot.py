"""
Adobe Connect Attendance Bot
============================
This bot monitors the Adobe Connect chat box and automatically sends "here"
on your behalf when at least 6 different people have typed it.

Required Libraries (install via pip):
    pip install pyautogui pytesseract opencv-python numpy keyboard

Tesseract OCR Download:
    https://github.com/UB-Mannheim/tesseract/wiki
    Default install path: C:/Program Files/Tesseract-OCR/tesseract.exe
"""

import pyautogui
import pytesseract
import cv2
import numpy as np
import keyboard
import time
import re
import sys

# =============================================================================
# TESSERACT OCR PATH (Windows)
# =============================================================================
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


# =============================================================================
# SETTINGS - Edit these values to match your screen
# =============================================================================

# Chat box region on screen: (left_x, top_y, width, height)
# Adjust these to match your screen layout!
# Tip: Run pyautogui.position() in a separate terminal and hover over the
#      chat box corners to find the correct coordinates.
CHAT_BOX_REGION = (1200, 300, 700, 600)  # Example values - update for your screen!

# Coordinates of the message input field: (x, y)
# This is where the bot will click before typing the response.
INPUT_BOX_COORD = (1550, 930)  # Example value - update for your screen!

# Target word to look for (case-insensitive)
TARGET_WORD = "here"

# How many people need to type the target word before the bot responds
REQUIRED_COUNT = 6

# The message the bot will send
MY_MESSAGE = "here"

# How often the screen is checked (in seconds)
CHECK_INTERVAL = 3  # seconds

# How long to wait after sending a message to prevent spam (in seconds)
COOLDOWN_AFTER_SEND = 300  # 5 minutes = 300 seconds

# Save a debug screenshot of what the bot sees (True = save, False = skip)
# Set to True to verify the bot is capturing the correct screen area.
SAVE_DEBUG_IMAGE = False
DEBUG_IMAGE_PATH = "bot_ne_goruyor.png"


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def screenshot_to_gray(region):
    """
    Captures a screenshot of the given screen region, converts it to
    grayscale using OpenCV, and returns it as a numpy array.
    Grayscale conversion improves OCR accuracy.
    """
    # Take a screenshot of the specified region
    screenshot = pyautogui.screenshot(region=region)

    # Convert PIL image to numpy array (required by OpenCV)
    img_np = np.array(screenshot)

    # Convert RGB to BGR (OpenCV's default color format)
    img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)

    # Convert to grayscale for better OCR results
    img_gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

    return img_gray


def preprocess_image(img_gray):
    """
    Applies additional processing to the grayscale image to improve OCR accuracy:
    - Thresholding: Separates text from the background
    - Otsu's method: Automatically selects the optimal threshold value
    """
    # Apply Otsu's thresholding for adaptive binarization
    _, img_thresh = cv2.threshold(
        img_gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    return img_thresh


def extract_text_from_image(img_processed):
    """
    Uses Tesseract OCR to extract text from the processed image.
    PSM 6 assumes a single uniform block of text (suitable for chat boxes).
    """
    custom_config = r'--oem 3 --psm 6'
    text = pytesseract.image_to_string(img_processed, config=custom_config)
    return text


def count_here_occurrences(text, target_word):
    """
    Counts how many lines in the extracted text contain the target word.
    Matching is case-insensitive. Each matching line is assumed to represent
    one person's message, so line-based counting approximates unique responses.
    Returns: (count, list_of_matching_lines)
    """
    lines = text.split('\n')
    matching_lines = []

    for line in lines:
        line_clean = line.strip().lower()
        if not line_clean:
            continue

        # Use word boundary regex to avoid partial matches (e.g. "there", "nowhere")
        pattern = r'\b' + re.escape(target_word.lower()) + r'\b'
        if re.search(pattern, line_clean):
            matching_lines.append(line.strip())

    return len(matching_lines), matching_lines


def send_message(input_coord, message):
    """
    Clicks on the message input field at the given coordinates,
    types the message, and presses Enter to send it.
    Handles PyAutoGUI FailSafe (mouse moved to corner) gracefully.
    """
    try:
        # Click the message input box
        pyautogui.click(input_coord[0], input_coord[1])
        time.sleep(0.5)  # Wait for the click to register

        # Type the message character by character
        pyautogui.typewrite(message, interval=0.05)
        time.sleep(0.2)

        # Press Enter to send the message
        pyautogui.press('enter')

        print(f"[OK] Message sent: '{message}'")

    except pyautogui.FailSafeException:
        print("[!] PyAutoGUI FailSafe triggered: mouse moved to screen corner!")
        print("[!] Bot stopped for safety.")
        sys.exit(0)


def save_debug_image(img_processed, path):
    """
    Saves the processed image to disk for debugging purposes.
    Open the saved file to verify the bot is capturing the correct area.
    """
    cv2.imwrite(path, img_processed)
    print(f"[DEBUG] Debug image saved: {path}")


# =============================================================================
# MAIN BOT LOOP
# =============================================================================

def main():
    print("=" * 60)
    print("  Adobe Connect Attendance Bot Started")
    print("=" * 60)
    print(f"  Target word    : '{TARGET_WORD}'")
    print(f"  Required count : {REQUIRED_COUNT} people")
    print(f"  Check interval : every {CHECK_INTERVAL} seconds")
    print(f"  Cooldown       : {COOLDOWN_AFTER_SEND} sec after sending")
    print(f"  Stop anytime   : press 'q'")
    print("=" * 60)
    print()

    # PyAutoGUI FailSafe: moving the mouse to the top-left corner of the
    # screen will raise an exception and stop the bot safely.
    pyautogui.FAILSAFE = True

    # Short startup delay so you can switch to the Adobe Connect window
    print("[*] Bot starting in 3 seconds... (make sure Adobe Connect is open)")
    time.sleep(3)

    while True:
        # Exit the loop if the user presses 'q'
        if keyboard.is_pressed('q'):
            print("\n[*] 'q' key pressed. Shutting down bot...")
            break

        print(f"[*] Checking screen... ({time.strftime('%H:%M:%S')})")

        try:
            # Step 1: Capture screenshot of the chat box and convert to grayscale
            img_gray = screenshot_to_gray(CHAT_BOX_REGION)

            # Step 2: Preprocess the image to improve OCR accuracy
            img_processed = preprocess_image(img_gray)

            # Step 3 (OPTIONAL): Save debug screenshot to verify the captured region
            if SAVE_DEBUG_IMAGE:
                save_debug_image(img_processed, DEBUG_IMAGE_PATH)

            # Step 4: Extract text from the image using OCR
            detected_text = extract_text_from_image(img_processed)

            # Step 5: Count how many lines contain the target word
            count, matched_lines = count_here_occurrences(detected_text, TARGET_WORD)

            if count > 0:
                print(f"  -> Detected '{TARGET_WORD}' count: {count}")
                # Show a preview of matched lines (up to 5)
                for line in matched_lines[:5]:
                    print(f"     * {line}")
                if len(matched_lines) > 5:
                    print(f"     ... and {len(matched_lines) - 5} more")
            else:
                print(f"  -> No '{TARGET_WORD}' messages detected yet.")

            # Step 6: Check if the threshold has been reached
            if count >= REQUIRED_COUNT:
                print(f"\n[!] {count} people typed '{TARGET_WORD}'! Sending automated response...")

                # Send the message on behalf of the user
                send_message(INPUT_BOX_COORD, MY_MESSAGE)

                # Cooldown period to prevent spamming
                print(f"[*] Cooldown active: waiting {COOLDOWN_AFTER_SEND} seconds...")
                print(f"    ({COOLDOWN_AFTER_SEND // 60} min {COOLDOWN_AFTER_SEND % 60} sec)")

                # Check for 'q' every second during cooldown
                for _ in range(COOLDOWN_AFTER_SEND):
                    if keyboard.is_pressed('q'):
                        print("\n[*] 'q' key pressed during cooldown. Shutting down...")
                        sys.exit(0)
                    time.sleep(1)

                print("[*] Cooldown finished. Resuming checks...\n")

        except Exception as e:
            # Log unexpected errors without stopping the bot
            print(f"[ERROR] Unexpected error: {e}")
            print("        Bot will continue running...")

        # Wait before the next check
        time.sleep(CHECK_INTERVAL)

    print("\n[*] Bot shut down successfully. Good luck with your class!")


# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    main()
