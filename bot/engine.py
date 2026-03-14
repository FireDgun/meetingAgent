"""
Meeting Bot Engine - Playwright-based bot that joins Google Meet/Zoom meetings,
records audio via PulseAudio+FFmpeg, and captures screenshots.
"""

import asyncio
import os
import sys
import time

from playwright.async_api import async_playwright

from audio_capture import AudioCapture
from screenshot_monitor import ScreenshotMonitor
from callback import report_status


MEETING_URL = os.environ.get("MEETING_URL", "")
SESSION_ID = os.environ.get("SESSION_ID", "")
PLATFORM = os.environ.get("PLATFORM", "google_meet")
OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "/app/output")
MAX_DURATION = int(os.environ.get("MAX_DURATION", "7200"))  # 2 hours default


async def join_google_meet(page, url: str):
    """Navigate to Google Meet and attempt to join."""
    await page.goto(url)
    await page.wait_for_load_state("networkidle")

    # Dismiss "Got it" dialog if present
    try:
        got_it = page.locator("text=Got it")
        if await got_it.is_visible(timeout=3000):
            await got_it.click()
    except Exception:
        pass

    # Turn off mic and camera
    try:
        # Mic button
        mic_btn = page.locator('[data-is-muted="false"][aria-label*="microphone"]').first
        if await mic_btn.is_visible(timeout=3000):
            await mic_btn.click()
    except Exception:
        pass

    try:
        # Camera button
        cam_btn = page.locator('[data-is-muted="false"][aria-label*="camera"]').first
        if await cam_btn.is_visible(timeout=3000):
            await cam_btn.click()
    except Exception:
        pass

    # Set bot name
    try:
        name_input = page.locator('input[placeholder="Your name"]').first
        if await name_input.is_visible(timeout=3000):
            await name_input.fill("Meeting Bot 🤖")
    except Exception:
        pass

    # Click "Ask to join" or "Join now"
    try:
        join_btn = page.locator("text=/Join now|Ask to join|הצטרפות/").first
        await join_btn.click(timeout=5000)
        print("[engine] Clicked join button")
    except Exception:
        print("[engine] Could not find join button")


async def join_zoom(page, url: str):
    """Navigate to Zoom web client and attempt to join."""
    # Zoom web client join
    await page.goto(url)
    await page.wait_for_load_state("networkidle")

    try:
        # Click "Join from Your Browser"
        browser_join = page.locator("text=/Join from Your Browser|Launch Meeting/").first
        await browser_join.click(timeout=10000)
    except Exception:
        pass

    try:
        name_input = page.locator('#inputname, input[placeholder*="name"]').first
        if await name_input.is_visible(timeout=5000):
            await name_input.fill("Meeting Bot 🤖")
    except Exception:
        pass

    try:
        join_btn = page.locator("text=/Join|הצטרפות/").first
        await join_btn.click(timeout=5000)
    except Exception:
        pass


async def detect_meeting_end(page) -> bool:
    """Check if the meeting has ended or we've been removed."""
    try:
        # Google Meet: "You've been removed" or "The meeting has ended"
        end_indicators = [
            "text=/meeting has ended|You've been removed|הפגישה הסתיימה/",
            "text=/Return to home screen|חזרה למסך הבית/",
        ]
        for selector in end_indicators:
            elem = page.locator(selector).first
            if await elem.is_visible(timeout=500):
                return True
    except Exception:
        pass

    # Check participant count (if only us, meeting may be over)
    try:
        # This is a heuristic — specific selectors may vary
        participant_count = page.locator('[data-participant-id]')
        count = await participant_count.count()
        if count <= 1:
            return True
    except Exception:
        pass

    return False


async def run_bot():
    if not MEETING_URL:
        print("[engine] ERROR: MEETING_URL not set")
        sys.exit(1)

    print(f"[engine] Starting bot for {PLATFORM}: {MEETING_URL}")

    audio = AudioCapture(os.path.join(OUTPUT_DIR, "recording.mp3"))
    screenshots = ScreenshotMonitor(os.path.join(OUTPUT_DIR, "screenshots"), interval_seconds=30)

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--use-fake-ui-for-media-stream",  # Auto-allow mic/camera
                "--use-fake-device-for-media-stream",
                "--autoplay-policy=no-user-gesture-required",
                "--disable-gpu",
                f"--window-size=1920,1080",
            ],
        )

        context = await browser.new_context(
            viewport={"width": 1920, "height": 1080},
            permissions=["microphone", "camera"],
            ignore_https_errors=True,
        )

        page = await context.new_page()

        # Report joining status
        if SESSION_ID:
            await report_status(SESSION_ID, "joining")

        # Join the meeting
        if PLATFORM == "zoom":
            await join_zoom(page, MEETING_URL)
        else:
            await join_google_meet(page, MEETING_URL)

        # Wait a moment for join to complete
        await asyncio.sleep(5)

        # Start recording
        audio.start()
        await screenshots.start(page)

        if SESSION_ID:
            await report_status(SESSION_ID, "active")

        print("[engine] Bot is active. Recording...")

        # Main loop
        start_time = time.time()
        while True:
            elapsed = time.time() - start_time

            # Check duration limit
            if elapsed >= MAX_DURATION:
                print(f"[engine] Max duration ({MAX_DURATION}s) reached. Exiting.")
                break

            # Check if meeting ended
            if await detect_meeting_end(page):
                print("[engine] Meeting ended. Exiting.")
                break

            # Capture screenshots periodically
            await screenshots.capture_if_needed(page)

            await asyncio.sleep(5)

        # Stop recording
        audio.stop()

        # Final screenshot
        await screenshots.capture_now(page)

        if SESSION_ID:
            await report_status(SESSION_ID, "leaving")

        await browser.close()

    print(f"[engine] Bot finished. Output: {OUTPUT_DIR}")
    print(f"[engine] Screenshots: {len(screenshots.screenshots)}")

    if SESSION_ID:
        await report_status(SESSION_ID, "processing")


if __name__ == "__main__":
    asyncio.run(run_bot())
