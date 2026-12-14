/** A saved preference is a hint; the current server capability is authoritative. */
export function selectAvailableLanguage(languages, preferred) {
  return languages.find(item => item.id === preferred && item.available)
    || languages.find(item => item.available)
    || null;
}
