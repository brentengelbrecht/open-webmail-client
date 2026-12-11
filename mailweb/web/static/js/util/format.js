export const senderName = (a) => (a ? a.name || a.email : '(unknown sender)');
export const addressLabel = (a) => (a.name ? `${a.name} <${a.email}>` : a.email);

export function listDate(iso) {
  const d = new Date(iso);
  const now = new Date();
  if (d.toDateString() === now.toDateString()) {
    return d.toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit' });
  }
  if (d.getFullYear() === now.getFullYear()) {
    return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
  }
  return d.toLocaleDateString();
}

export const fullDate = (iso) => new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' });

export function fileSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1048576) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1048576).toFixed(1)} MB`;
}

// Folder counts as "unread (total)", e.g. "12 (340)". With nothing unread only the total is shown, "(340)".
// Nothing at all for an empty folder.
export function folderCounts(unseen, total, locale) {
  if (!unseen && !total) return null;
  const n = (value) => Number(value).toLocaleString(locale);
  return { unread: unseen ? n(unseen) : '', total: `(${n(total)})`, label: `${n(unseen || 0)} unread of ${n(total)} messages` };
}
