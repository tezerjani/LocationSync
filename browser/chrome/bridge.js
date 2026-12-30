const ext = globalThis.browser ?? globalThis.chrome;
const EVENT_NAME = "location-sync-update";

function pushToPage(data) {
  const payload = {
    enabled: data.enabled !== false,
    location: data.location || null,
  };
  const serialized = JSON.stringify(payload);
  if (document.documentElement) {
    document.documentElement.dataset.locationSync = serialized;
  }
  window.dispatchEvent(new CustomEvent(EVENT_NAME, { detail: serialized }));
}

ext.storage.local.get(["enabled", "location"]).then(pushToPage).catch(() => {});

ext.storage.onChanged.addListener((changes, area) => {
  if (area !== "local") return;
  if (changes.enabled || changes.location) {
    ext.storage.local.get(["enabled", "location"]).then(pushToPage).catch(() => {});
  }
});
