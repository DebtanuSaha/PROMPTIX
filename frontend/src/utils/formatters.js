/** Format seconds as M:SS or H:MM:SS. */
export function formatDuration(totalSeconds) {
  if (totalSeconds == null || Number.isNaN(totalSeconds)) return "--:--";
  const total = Math.round(totalSeconds);
  const hours = Math.floor(total / 3600);
  const minutes = Math.floor((total % 3600) / 60);
  const seconds = total % 60;

  if (hours > 0) {
    return `${hours}:${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;
  }
  return `${minutes}:${String(seconds).padStart(2, "0")}`;
}

/** Format bytes as a human-readable size string. */
export function formatFileSize(bytes) {
  if (bytes == null) return "";
  const units = ["B", "KB", "MB", "GB"];
  let size = bytes;
  let unitIndex = 0;
  while (size >= 1024 && unitIndex < units.length - 1) {
    size /= 1024;
    unitIndex += 1;
  }
  return `${size.toFixed(unitIndex === 0 ? 0 : 1)} ${units[unitIndex]}`;
}

/** Format an ISO timestamp as a short readable date/time. */
export function formatDate(isoString) {
  if (!isoString) return "";
  const date = new Date(isoString);
  return date.toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });
}

/** Turn a backend-relative URL into a full URL. */
export function resolveMediaUrl(baseUrl, relativeUrl) {
  if (!relativeUrl) return null;
  if (relativeUrl.startsWith("http")) return relativeUrl;
  return `${baseUrl}${relativeUrl}`;
}

/**
 * Group a list of items with a `created_at` ISO string into labeled
 * buckets - "Today", "Yesterday", "This week", "This month", "Older" -
 * each rendered as one collapsible dropdown group in the sidebar.
 *
 * Returns an array (not an object) so group ORDER is guaranteed and
 * empty groups are omitted automatically.
 */
export function groupByDate(items, dateField = "created_at") {
  const now = new Date();
  const startOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const startOfYesterday = new Date(startOfToday);
  startOfYesterday.setDate(startOfYesterday.getDate() - 1);
  const startOfWeek = new Date(startOfToday);
  startOfWeek.setDate(startOfWeek.getDate() - 7);
  const startOfMonth = new Date(startOfToday);
  startOfMonth.setDate(startOfMonth.getDate() - 30);

  const buckets = {
    Today: [],
    Yesterday: [],
    "This week": [],
    "This month": [],
    Older: [],
  };

  for (const item of items) {
    const itemDate = new Date(item[dateField]);
    if (itemDate >= startOfToday) {
      buckets.Today.push(item);
    } else if (itemDate >= startOfYesterday) {
      buckets.Yesterday.push(item);
    } else if (itemDate >= startOfWeek) {
      buckets["This week"].push(item);
    } else if (itemDate >= startOfMonth) {
      buckets["This month"].push(item);
    } else {
      buckets.Older.push(item);
    }
  }

  return Object.entries(buckets)
    .filter(([, groupItems]) => groupItems.length > 0)
    .map(([label, groupItems]) => ({ label, items: groupItems }));
}
