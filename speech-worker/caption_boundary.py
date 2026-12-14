"""Detect pauses in the input stream without interrupting Gemini audio."""
import numpy as np


class CaptionBoundary:
    PAUSE_SAMPLES = 16_000 * 12 // 10  # 1.2 seconds at 16 kHz
    QUIET_RMS = 0.008

    def __init__(self):
        self.activity = 0
        self.quiet_samples = 0
        self.pending = False
        self.open_line = False

    def observe(self, audio):
        samples = np.frombuffer(audio, dtype='<f4')
        if np.mean(samples * samples) < self.QUIET_RMS ** 2:
            self.quiet_samples += samples.size
            return
        self.activity += 1
        if self.quiet_samples >= self.PAUSE_SAMPLES and self.open_line:
            self.pending = True
        self.quiet_samples = 0

    def split_before(self, caption):
        split = self.pending and bool(caption['text'].strip())
        if split or caption['finished']:
            self.pending = False
        self.open_line = not caption['finished'] and (
            self.open_line or bool(caption['text'].strip())
        )
        return split
