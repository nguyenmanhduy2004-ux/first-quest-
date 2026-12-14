const mapElement = document.getElementById("forecast-map");
const status = document.getElementById("forecast-map-status");
const { latitude, longitude, locationName, apiKey, mapId } = mapElement.dataset;
const position = { lat: Number(latitude), lng: Number(longitude) };
let failed = false;

function showMapError() {
  failed = true;
  mapElement.hidden = true;
  status.hidden = false;
  status.textContent = "地図を読み込めませんでした。下のリンクから Google マップで確認できます。";
}

window.gm_authFailure = showMapError;

window.initForecastMap = async function () {
  try {
    const [{ Map }, { AdvancedMarkerElement }] = await Promise.all([
      google.maps.importLibrary("maps"),
      google.maps.importLibrary("marker"),
    ]);
    if (failed) return;

    const map = new Map(mapElement, {
      center: position,
      zoom: 15,
      mapId,
      mapTypeControl: false,
    });
    new AdvancedMarkerElement({ map, position, title: locationName });
    status.hidden = true;
  } catch {
    showMapError();
  }
};

const mapsUrl = new URL("https://maps.googleapis.com/maps/api/js");
mapsUrl.searchParams.set("key", apiKey);
mapsUrl.searchParams.set("loading", "async");
mapsUrl.searchParams.set("callback", "initForecastMap");

const script = document.createElement("script");
script.src = mapsUrl.href;
script.async = true;
script.addEventListener("error", showMapError);
document.head.append(script);
