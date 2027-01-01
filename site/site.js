// Native details navigation remains usable when JavaScript is unavailable.
const menu = document.querySelector('.mobile-nav');
if (menu) {
  menu.addEventListener('click', (event) => {
    if (event.target.closest('a')) menu.open = false;
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && menu.open) {
      menu.open = false;
      menu.querySelector('summary').focus();
    }
  });
}

// Keep elapsed time current without requests to GitHub or the RPM repository.
function releaseAge(timestamp, now = Date.now()) {
  const elapsed = now - Date.parse(timestamp);
  if (!Number.isFinite(elapsed)) return null;
  if (elapsed < -60000) return null; // Preserve the absolute date if the clock is behind.
  const minutes = Math.max(0, Math.floor(elapsed / 60000));
  if (minutes === 0) return 'just now';
  const [value, unit] = minutes < 60 ? [minutes, 'minute']
    : minutes < 1440 ? [Math.floor(minutes / 60), 'hour']
    : minutes < 10080 ? [Math.floor(minutes / 1440), 'day']
    : [Math.floor(minutes / 10080), 'week'];
  return `${value} ${unit}${value === 1 ? '' : 's'} ago`;
}
function updateReleaseTimes() {
  document.querySelectorAll('time[data-relative-time]').forEach((time) => {
    const date = new Date(time.dateTime);
    if (!Number.isFinite(date.getTime())) return;
    const absolute = date.toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' });
    time.title = absolute;
    time.textContent = releaseAge(time.dateTime) || absolute;
    time.setAttribute('aria-label', `${time.textContent}; ${absolute}`);
  });
}
updateReleaseTimes();
if (document.querySelector('time[data-relative-time], [data-live-builds]')) setInterval(updateReleaseTimes, 60000);
