import subprocess
import os
import signal
import time


class AudioCapture:
    """Captures audio from PulseAudio virtual sink using FFmpeg."""

    def __init__(self, output_path: str):
        self.output_path = output_path
        self.process: subprocess.Popen | None = None

    def start(self):
        """Start recording audio from the virtual speaker monitor."""
        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)

        self.process = subprocess.Popen(
            [
                "ffmpeg",
                "-f", "pulse",
                "-i", "virtual_speaker.monitor",
                "-ac", "1",
                "-ar", "16000",
                "-acodec", "libmp3lame",
                "-q:a", "2",
                "-y",
                self.output_path,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        print(f"[audio] Recording started → {self.output_path}")

    def stop(self) -> str:
        """Stop recording and return the output path."""
        if self.process:
            self.process.send_signal(signal.SIGINT)
            self.process.wait(timeout=10)
            print(f"[audio] Recording stopped. File: {self.output_path}")

        # Verify file exists and has content
        if os.path.exists(self.output_path):
            size = os.path.getsize(self.output_path)
            print(f"[audio] File size: {size} bytes")
            if size == 0:
                print("[audio] WARNING: Audio file is empty!")
        else:
            print("[audio] WARNING: Audio file not found!")

        return self.output_path
