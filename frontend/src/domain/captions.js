const MAX_CHARS = 4000;

export function appendCaption(history, { text = '', finished }) {
  const next = history + text;
  const separator = finished && next.trim() && !next.endsWith('\n') ? '\n' : '';
  return (next + separator).slice(-MAX_CHARS);
}

export function formatCaption(text) {
  return text.replace(/([。！？!?]+|\.(?=\s|$))\s*/gu, '$1\n')
    .replace(/\n\s*/g, '\n').trim();
}

// The local user's primary language is Mandarin in both views.
export function callCaptions(send, receive, original) {
  return [
    { label: '對方', text: original ? receive.originalDisplay : receive.translatedDisplay },
    { label: '我', text: send.originalDisplay },
  ];
}
