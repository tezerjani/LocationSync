const ext = globalThis.browser ?? globalThis.chrome;
const API_URL = "http://127.0.0.1:47891/location";
const ALARM_NAME = "locationsync-poll";

async function ensureDefaults() {
  const data = await ext.storage.local.get(["enabled"]);
  if (typeof data.enabled !== "boolean") {
    await ext.storage.local.set({ enabled: true });
  }
}

async function fetchLocation() {
  try {
    const response = await fetch(API_URL, { cache: "no-store" });
    if (!response.ok) {
      await ext.storage.local.set({
        connected: false,
        lastError: `HTTP ${response.status}`,
      });
      return;
    }
    const data = await response.json();
    if (!data.ready || typeof data.latitude !== "number" || typeof data.longitude !== "number") {
      await ext.storage.local.set({
        connected: false,
        lastError: "Waiting for first IP lookup",
      });
      return;
    }
    await ext.storage.local.set({
      location: {
        ip: data.ip,
        country: data.country,
        city: data.city,
        latitude: data.latitude,
        longitude: data.longitude,
        timezone: data.timezone,
        updated_at: data.updated_at,
      },
      connected: true,
      lastError: "",
    });
  } catch (err) {
    await ext.storage.local.set({
      connected: false,
      lastError: "Python service offline",
    });
  }
}

function setupAlarm() {
  ext.alarms.create(ALARM_NAME, { periodInMinutes: 0.5 });
}

ext.runtime.onInstalled.addListener(async () => {
  await ensureDefaults();
  setupAlarm();
  await fetchLocation();
});

ext.runtime.onStartup.addListener(async () => {
  await ensureDefaults();
  setupAlarm();
  await fetchLocation();
});

ext.alarms.onAlarm.addListener((alarm) => {
  if (alarm.name === ALARM_NAME) {
    fetchLocation();
  }
});

ext.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (msg && msg.type === "refresh") {
    fetchLocation().then(() => sendResponse({ ok: true }));
    return true;
  }
});

ensureDefaults().then(fetchLocation);
