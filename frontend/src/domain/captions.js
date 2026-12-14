const MAX_CHARS = 4000;

export function appendCaption(history, { text = '', finished }) {
  const next = history + text;
  const separator = finished && next.trim() && !next.endsWith('\n') ? '\n' : '';
  return (next + separator).slice(-MAX_CHARS);
}

export function formatCaption(text) {
  return text.replace(/([。！？!?]+|\.(?=\s|$|\p{Script=Han}|[A-Z]))\s*/gu, '$1\n')
    .replace(/\n\s*/g, '\n').trim();
}

// Late translations replace their own preview without changing speaker or order.
export function updateLocalCaption(rows, { id, text }) {
  if (rows.length && id < rows[0].id) return rows;
  return [...rows.filter(row => row.id !== id), { id, text }]
    .sort((a, b) => a.id - b.id).slice(-40);
}

export function callCaptions(send, receive, original) {
  return [
    { label: '對方', hint: receive.hint, text: original ? receive.originalDisplay : receive.translatedDisplay },
    { label: '我', hint: send.hint, text: original ? send.originalDisplay : send.localDisplay },
  ];
}
