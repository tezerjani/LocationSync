const ext = globalThis.browser ?? globalThis.chrome;

const statusEl = document.getElementById("status");
const ipEl = document.getElementById("ip");
const cityEl = document.getElementById("city");
const countryEl = document.getElementById("country");
const coordsEl = document.getElementById("coords");
const tzEl = document.getElementById("timezone");
const enabledEl = document.getElementById("enabled");
const refreshBtn = document.getElementById("refresh");

function render(data) {
  enabledEl.checked = data.enabled !== false;

  if (data.connected) {
    statusEl.textContent = "Connected to Python service";
    statusEl.className = "status ok";
  } else {
    statusEl.textContent = data.lastError || "Service offline";
    statusEl.className = "status err";
  }

  const loc = data.location;
  if (loc) {
    ipEl.textContent = loc.ip || "—";
    cityEl.textContent = loc.city || "—";
    countryEl.textContent = loc.country || "—";
    coordsEl.textContent =
      typeof loc.latitude === "number" && typeof loc.longitude === "number"
        ? `${loc.latitude.toFixed(4)}, ${loc.longitude.toFixed(4)}`
        : "—";
    tzEl.textContent = loc.timezone || "—";
  }
}

function load() {
  ext.storage.local.get(["enabled", "connected", "lastError", "location"]).then(render);
}

enabledEl.addEventListener("change", () => {
  ext.storage.local.set({ enabled: enabledEl.checked });
});

refreshBtn.addEventListener("click", () => {
  ext.runtime.sendMessage({ type: "refresh" }).then(load).catch(load);
});

ext.storage.onChanged.addListener(load);
load();
ext.runtime.sendMessage({ type: "refresh" }).catch(() => {});
