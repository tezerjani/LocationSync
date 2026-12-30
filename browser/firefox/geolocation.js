(() => {
  const EVENT_NAME = "location-sync-update";
  const geo = navigator.geolocation;
  if (!geo) return;

  const origGetCurrentPosition = geo.getCurrentPosition.bind(geo);
  const origWatchPosition = geo.watchPosition.bind(geo);
  const origClearWatch = geo.clearWatch.bind(geo);

  let state = { enabled: false, location: null };
  let nextWatchId = -1;
  const watchTimers = new Map();

  function isValidLocation(loc) {
    return (
      loc &&
      typeof loc.latitude === "number" &&
      typeof loc.longitude === "number" &&
      loc.latitude >= -90 &&
      loc.latitude <= 90 &&
      loc.longitude >= -180 &&
      loc.longitude <= 180
    );
  }

  function applySerialized(serialized) {
    if (!serialized) return;
    try {
      const parsed = JSON.parse(serialized);
      state = {
        enabled: parsed.enabled !== false,
        location: isValidLocation(parsed.location) ? parsed.location : null,
      };
    } catch (_err) {
      // Ignore malformed payload
    }
  }

  if (document.documentElement && document.documentElement.dataset.locationSync) {
    applySerialized(document.documentElement.dataset.locationSync);
  }

  window.addEventListener(EVENT_NAME, (event) => {
    applySerialized(event.detail);
  });

  function buildPosition(loc) {
    return {
      coords: {
        latitude: loc.latitude,
        longitude: loc.longitude,
        altitude: null,
        accuracy: 25,
        altitudeAccuracy: null,
        heading: null,
        speed: null,
      },
      timestamp: Date.now(),
    };
  }

  geo.getCurrentPosition = function (successCallback, errorCallback, options) {
    if (state.enabled && isValidLocation(state.location)) {
      const pos = buildPosition(state.location);
      setTimeout(() => successCallback(pos), 0);
      return;
    }
    return origGetCurrentPosition(successCallback, errorCallback, options);
  };

  geo.watchPosition = function (successCallback, errorCallback, options) {
    if (state.enabled && isValidLocation(state.location)) {
      const id = nextWatchId--;
      const timer = setTimeout(() => {
        if (watchTimers.has(id) && state.enabled && isValidLocation(state.location)) {
          successCallback(buildPosition(state.location));
        }
      }, 0);
      watchTimers.set(id, timer);
      return id;
    }
    return origWatchPosition(successCallback, errorCallback, options);
  };

  geo.clearWatch = function (watchId) {
    if (watchTimers.has(watchId)) {
      clearTimeout(watchTimers.get(watchId));
      watchTimers.delete(watchId);
      return;
    }
    return origClearWatch(watchId);
  };
})();
