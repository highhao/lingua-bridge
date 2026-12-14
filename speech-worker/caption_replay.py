"""Bounded replay filter. One instance per transcript channel."""
import re


class CaptionReplay:
    def __init__(self):
        self.previous = ''
        self.partial = ''
        self.held = ''
        self.marker = None

    def accept(self, event, marker):
        output = []
        text = self.held + event['text']
        self.held = ''
        for part in re.split(r'(?<=[。！？!?\n])|(?<=\.)(?=\s|$)', text):
            if not part:
                continue
            candidate = part.strip()
            if self.marker == marker and self.previous and not self.partial and candidate:
                if candidate == self.previous:
                    continue
                if self.previous.startswith(candidate) and not event['finished']:
                    self.held = part
                    continue
            output.append(part)
            self.partial = (self.partial + part).strip()[-512:]
            if self.partial.endswith(('。', '！', '？', '.', '!', '?')):
                self.finish(marker)
        if event['finished'] and self.partial:
            self.finish(marker)
        if not output and not event['finished']:
            return None
        return {**event, 'text': ''.join(output)}

    def finish(self, marker):
        self.previous = self.partial if len(self.partial) >= 5 else ''
        self.marker = marker
        self.partial = ''
