import os
import time
from playwright.async_api import Page


class ScreenshotMonitor:
    """Monitors for screen-sharing and captures periodic screenshots."""

    def __init__(self, output_dir: str, interval_seconds: int = 30):
        self.output_dir = output_dir
        self.interval = interval_seconds
        self.screenshots: list[dict] = []
        self._start_time: float = 0

    async def start(self, page: Page):
        """Begin monitoring. Call capture_if_needed() periodically."""
        os.makedirs(self.output_dir, exist_ok=True)
        self._start_time = time.time()

    async def capture_if_needed(self, page: Page) -> dict | None:
        """Capture a screenshot if the interval has passed."""
        elapsed = time.time() - self._start_time
        expected_count = int(elapsed / self.interval) + 1

        if len(self.screenshots) >= expected_count:
            return None

        return await self._capture(page, elapsed)

    async def capture_now(self, page: Page) -> dict:
        """Force a screenshot capture."""
        elapsed = time.time() - self._start_time
        return await self._capture(page, elapsed)

    async def _capture(self, page: Page, timestamp: float) -> dict:
        index = len(self.screenshots)
        path = os.path.join(self.output_dir, f"screenshot_{index:04d}.png")

        # Try to find a screen-share element first
        try:
            screen_share = page.locator('[data-self-name="screen share"]').first
            if await screen_share.is_visible():
                await screen_share.screenshot(path=path)
                print(f"[screenshot] Captured screen share at {timestamp:.0f}s")
            else:
                await page.screenshot(path=path)
                print(f"[screenshot] Captured full page at {timestamp:.0f}s")
        except Exception:
            await page.screenshot(path=path)
            print(f"[screenshot] Captured full page at {timestamp:.0f}s")

        entry = {"timestamp_sec": round(timestamp, 1), "file_path": path}
        self.screenshots.append(entry)
        return entry
