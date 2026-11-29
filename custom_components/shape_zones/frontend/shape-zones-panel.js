/*
 * Shape Zones editor panel.
 *
 * Plain web component without a build step: small, fast and easy to audit.
 * Leaflet (BSD-2) is shipped next to this file and loaded once on demand.
 */

const TEXT = {
  de: {
    title: "Shape Zones",
    newZone: "Neue Zone",
    noZones: "Noch keine Zonen. Tippe auf „Neue Zone“ und dann auf der Karte nacheinander auf die Ecken.",
    drawHelp: "Tippe nacheinander auf die Ecken. Mindestens drei Ecken, dann „Fertig“.",
    editHelp: "Ecken ziehen zum Verschieben. Kleine Punkte auf den Kanten ziehen oder antippen fügt eine Ecke ein. Ecke antippen und „Ecke löschen“ entfernt sie.",
    undo: "Rückgängig",
    done: "Fertig",
    cancel: "Abbrechen",
    save: "Speichern",
    delete: "Löschen",
    reallyDelete: "Wirklich löschen?",
    deleteCorner: "Ecke löschen",
    name: "Name",
    color: "Farbe",
    icon: "Symbol",
    tolerance: "Toleranz-Rand",
    requestPosition: "Beim Ankommen die Position nachfragen",
    requestPositionHelp: "Kommt jemand in die Nähe dieser Zone, ist aber noch nicht drin, bittet Shape Zones die Home-Assistant-App nach 30, 60 und 120 Sekunden um eine frische Position. Sonst meldet sich ein iPhone oft erst nach 15 Minuten. Ausschalten für kleine Zonen innerhalb einer größeren (z. B. „Haustür“ in „Grundstück“).",
    toleranceHelp: "Wer am Zaun steht, springt nicht ständig rein und raus: Verlassen zählt erst, wenn man so viele Meter draußen ist. Der hellere Rand um die Zone auf der Karte zeigt genau diesen Bereich.",
    map: "Karte",
    satellite: "Satellit",
    overlay: "Zusatzebene",
    corners: "Ecken",
    area: "Fläche",
    nameMissing: "Bitte gib der Zone einen Namen.",
    tooFew: "Eine Zone braucht mindestens drei Ecken.",
    saved: "Gespeichert.",
    deleted: "Zone gelöscht.",
    inside: "drin",
    edit: "Bearbeiten",
    import: "Importieren",
    export: "Exportieren",
    importHelp: "GeoJSON- oder KML-Datei, z. B. aus Google My Maps oder Google Earth. Gespeichert wird erst nach „Alle übernehmen“.",
    importFound: "Gefundene Flächen",
    importSkipped: "Übersprungen",
    importAll: "Alle übernehmen",
    imported: "Zonen importiert.",
    parcels: "Flurstücksgrenzen",
    parcelsHelp: "Blendet die amtlichen Grundstücksgrenzen über der Karte ein, damit du genau nachzeichnen kannst. Sie erscheinen erst, wenn du weit hineinzoomst.",
    none: "Keine",
    customWms: "Eigene WMS-Ebene",
    wmsUrl: "WMS-Adresse (beginnt mit https://)",
    wmsLayers: "Layer-Namen, mit Komma getrennt",
    wmsIncomplete: "Es braucht eine Adresse, die mit https:// beginnt, und mindestens einen Layer-Namen.",
    countries: { de: "Deutschland", at: "Österreich", be: "Belgien", nl: "Niederlande" },
  },
  en: {
    title: "Shape Zones",
    newZone: "New zone",
    noZones: "No zones yet. Tap “New zone”, then tap the corners on the map one after another.",
    drawHelp: "Tap the corners one after another. At least three corners, then “Done”.",
    editHelp: "Drag corners to move them. Drag or tap the small dots on the edges to add a corner. Tap a corner and “Delete corner” to remove it.",
    undo: "Undo",
    done: "Done",
    cancel: "Cancel",
    save: "Save",
    delete: "Delete",
    reallyDelete: "Really delete?",
    deleteCorner: "Delete corner",
    name: "Name",
    color: "Colour",
    icon: "Icon",
    tolerance: "Tolerance margin",
    requestPosition: "Ask for the position on arrival",
    requestPositionHelp: "When somebody gets near this zone but is not inside yet, Shape Zones asks the Home Assistant app for a fresh position after 30, 60 and 120 seconds. Otherwise an iPhone often reports only every 15 minutes. Switch it off for small zones inside a bigger one (e.g. “Front door” inside “Property”).",
    toleranceHelp: "Somebody standing at the fence does not flicker in and out: leaving only counts once they are this many metres outside. The lighter band around the zone on the map shows exactly this area.",
    map: "Map",
    satellite: "Satellite",
    overlay: "Overlay",
    corners: "corners",
    area: "Area",
    nameMissing: "Please give the zone a name.",
    tooFew: "A zone needs at least three corners.",
    saved: "Saved.",
    deleted: "Zone deleted.",
    inside: "inside",
    edit: "Edit",
    import: "Import",
    export: "Export",
    importHelp: "GeoJSON or KML file, e.g. from Google My Maps or Google Earth. Nothing is saved until “Add all”.",
    importFound: "Areas found",
    importSkipped: "Skipped",
    importAll: "Add all",
    imported: "Zones imported.",
    parcels: "Parcel boundaries",
    parcelsHelp: "Shows the official property boundaries over the map, so you can trace them exactly. They appear once you zoom in far enough.",
    none: "None",
    customWms: "Own WMS layer",
    wmsUrl: "WMS address (starts with https://)",
    wmsLayers: "Layer names, separated by commas",
    wmsIncomplete: "An address starting with https:// and at least one layer name are needed.",
    countries: { de: "Germany", at: "Austria", be: "Belgium", nl: "Netherlands" },
  },
};

// Base map. Home Assistant 2026.10+ serves OpenStreetMap tiles through its own
// proxy (/api/map_tiles), the same tiles its own maps use. It needs a short-lived
// token, which is fetched over the WebSocket and renewed before it expires.
// Older versions fall back to the tiles Home Assistant itself used before.
const OSM_ATTRIBUTION = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>';
const TILES = {
  map: {
    url: "/api/map_tiles/raster/{z}/{x}/{y}.png?token={token}",
    attribution: OSM_ATTRIBUTION,
    maxZoom: 20,
    maxNativeZoom: 19,
  },
  legacy: {
    url: "https://basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}.png",
    attribution: `${OSM_ATTRIBUTION}, &copy; <a href="https://carto.com/attributions">CARTO</a>`,
    maxZoom: 20,
  },
  satellite: {
    url: "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
    attribution: "Tiles &copy; Esri, Maxar, Earthstar Geographics",
    maxZoom: 20,
    maxNativeZoom: 19,
  },
};
// Tolerance margin: the band of `tolerance` metres outside each zone edge,
// drawn in the zone colour but lighter. Leaving only counts beyond it, so the
// map shows exactly where somebody still counts as inside. It is drawn on its
// own canvas: a thick outline with the zone itself cut out again.
function createMarginLayer(L, getShapes) {
  const Layer = L.Layer.extend({
    onAdd(map) {
      this._map = map;
      const pane = map.getPane("szMargin") || map.createPane("szMargin");
      pane.style.zIndex = 390;
      pane.style.pointerEvents = "none";
      this._canvas = L.DomUtil.create("canvas", "", pane);
      map.on("moveend zoomend resize viewreset", this.redraw, this);
      map.on("zoomstart", this._hide, this);
      this.redraw();
    },
    onRemove(map) {
      map.off("moveend zoomend resize viewreset", this.redraw, this);
      map.off("zoomstart", this._hide, this);
      this._canvas.remove();
      this._map = null;
    },
    _hide() {
      this._canvas.style.visibility = "hidden";
    },
    redraw() {
      const map = this._map;
      if (!map) return this;
      const size = map.getSize();
      // A hidden panel (another page is open) has no size: nothing to draw,
      // and drawing an empty canvas would throw an error.
      if (!size.x || !size.y) return this;
      const ratio = window.devicePixelRatio || 1;
      const canvas = this._canvas;
      canvas.width = size.x * ratio;
      canvas.height = size.y * ratio;
      canvas.style.width = `${size.x}px`;
      canvas.style.height = `${size.y}px`;
      L.DomUtil.setPosition(canvas, map.containerPointToLayerPoint([0, 0]));
      canvas.style.visibility = "visible";
      const ctx = canvas.getContext("2d");
      const zoom = map.getZoom();
      for (const shape of getShapes()) {
        const tolerance = Number(shape.tolerance) || 0;
        if (tolerance <= 0 || !shape.outer || shape.outer.length < 3) continue;
        const metresPerPixel = (40075016.686 * Math.cos((shape.outer[0][0] * Math.PI) / 180)) / 2 ** (zoom + 8);
        const path = new Path2D();
        for (const ring of [shape.outer, ...(shape.holes || [])]) {
          ring.forEach((pt, i) => {
            const p = map.latLngToContainerPoint(pt);
            if (i) path.lineTo(p.x, p.y);
            else path.moveTo(p.x, p.y);
          });
          path.closePath();
        }
        const width = (2 * tolerance) / metresPerPixel;
        // The light band, plus a thin line on its outer edge (where leaving counts).
        for (const [outerWidth, innerWidth, alpha] of [[width, 0, 0.14], [width + 3, width, 0.6]]) {
          const layer = document.createElement("canvas");
          layer.width = canvas.width;
          layer.height = canvas.height;
          const b = layer.getContext("2d");
          b.setTransform(ratio, 0, 0, ratio, 0, 0);
          b.strokeStyle = shape.color || "#03a9f4";
          b.lineJoin = "round";
          b.lineWidth = outerWidth;
          b.stroke(path);
          b.globalCompositeOperation = "destination-out";
          if (innerWidth) {
            b.lineWidth = innerWidth;
            b.stroke(path);
          }
          b.fill(path, "evenodd");
          ctx.globalAlpha = alpha;
          ctx.drawImage(layer, 0, 0);
        }
      }
      return this;
    },
  });
  return new Layer();
}

// Optional extra layer from the settings, e.g. cadastral parcel boundaries
// from a free WMS service of the state survey office.
function createOverlayLayer(L, overlay) {
  return L.tileLayer.wms(overlay.url, {
    layers: overlay.layers,
    styles: overlay.styles || "",
    format: "image/png",
    transparent: true,
    version: overlay.version || "1.3.0",
    attribution: overlay.attribution || "",
    minZoom: overlay.min_zoom || 0,
    maxZoom: 20,
    zIndex: 5,
  });
}

const TOKEN_REFRESH_MS = 20 * 60 * 1000;
let tilesToken = null;
function mapTilesToken(hass, force = false) {
  if (force || !tilesToken || Date.now() - tilesToken.time > TOKEN_REFRESH_MS) {
    tilesToken = {
      time: Date.now(),
      promise: hass.callWS({ type: "map_tiles/access_token" }).then((r) => r.token).catch(() => null),
    };
  }
  return tilesToken.promise;
}
async function addBaseLayer(L, map, hass, name) {
  if (name === "satellite") return L.tileLayer(TILES.satellite.url, TILES.satellite).addTo(map);
  const token = await mapTilesToken(hass);
  if (!token) return L.tileLayer(TILES.legacy.url, TILES.legacy).addTo(map);
  const layer = L.tileLayer(TILES.map.url, { ...TILES.map, token }).addTo(map);
  // Leaflet reads options.token for every new tile, so a fresh token needs no redraw.
  const renew = async (force) => {
    const fresh = await mapTilesToken(hass, force);
    const changed = fresh && fresh !== layer.options.token;
    if (changed) layer.options.token = fresh;
    return changed;
  };
  const timer = setInterval(() => renew(false), TOKEN_REFRESH_MS);
  let lastError = 0;
  layer.on("tileerror", async () => {
    if (Date.now() - lastError < 30000) return;
    lastError = Date.now();
    if (await renew(true)) layer.redraw();
  });
  layer.on("remove", () => clearInterval(timer));
  return layer;
}

const COLORS = ["#03a9f4", "#4caf50", "#ff9800", "#9c27b0", "#e91e63", "#009688"];

let leafletPromise;
function loadLeaflet(staticUrl, version) {
  if (window.L) return Promise.resolve(window.L);
  if (!leafletPromise) {
    leafletPromise = new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = `${staticUrl}/leaflet/leaflet.js?v=${version}`;
      script.onload = () => resolve(window.L);
      script.onerror = reject;
      document.head.appendChild(script);
    });
  }
  return leafletPromise;
}

const escapeHtml = (value) =>
  String(value).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

function formatArea(m2) {
  if (m2 >= 10000) return `${(m2 / 10000).toLocaleString(undefined, { maximumFractionDigits: 2 })} ha`;
  return `${Math.round(m2).toLocaleString()} m²`;
}

class ShapeZonesPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._zones = [];
    this._mode = "view"; // view | draw | edit
    this._draft = null; // { id?, name, color, icon, tolerance, outer: [[lat, lon]], holes }
    this._selectedCorner = null;
    this._confirmDelete = false;
    this._message = null;
    this._layerName = "map";
    this._started = false;
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) this._start();
    else {
      this._updatePeople();
      this._applyDark();
    }
  }

  set panel(panel) {
    this._config = (panel && panel.config) || {};
  }

  set narrow(narrow) {
    this._narrow = narrow;
    if (this._root) this._root.classList.toggle("narrow", !!narrow);
  }

  get _t() {
    const lang = (this._hass && this._hass.language) || "en";
    return TEXT[lang.startsWith("de") ? "de" : "en"];
  }

  async _start() {
    if (this._started) return;
    this._started = true;
    const staticUrl = this._config.static_url || "/shape_zones_static";
    const version = this._config.version || "dev";
    this._renderShell(staticUrl, version);
    try {
      this.L = await loadLeaflet(staticUrl, version);
    } catch (err) {
      this._showMessage(String(err), true);
      return;
    }
    this._initMap();
    this._loadOverlay();
    await this._loadZones();
    // Opened from a zone's device page: jump straight into editing it.
    const wanted = new URLSearchParams(window.location.search).get("zone");
    const zone = wanted && this._zones.find((z) => z.id === wanted);
    if (zone) this._startEdit(zone);
    else this._fitAll();
  }

  _renderShell(staticUrl, version) {
    const t = this._t;
    this.shadowRoot.innerHTML = `
      <link rel="stylesheet" href="${staticUrl}/leaflet/leaflet.css?v=${version}">
      <style>
        h4 { margin: 16px 0 4px; font-weight: 500; }
        ul.help { padding-left: 18px; }
        :host { display: block; height: 100%; color: var(--primary-text-color); font-family: var(--ha-font-family-body, Roboto, sans-serif); }
        .root { display: flex; flex-direction: column; height: 100vh; height: 100dvh; background: var(--primary-background-color); }
        header { display: flex; align-items: center; gap: 8px; height: 56px; padding: 0 12px; background: var(--app-header-background-color, var(--primary-color)); color: var(--app-header-text-color, #fff); font-size: 20px; flex: none; }
        header button.menu { display: none; }
        .narrow header button.menu { display: inline-flex; }
        .body { flex: 1; display: flex; min-height: 0; }
        .narrow .body { flex-direction: column-reverse; }
        aside { width: 320px; flex: none; overflow: auto; padding: 12px; box-sizing: border-box; background: var(--card-background-color, #fff); border-right: 1px solid var(--divider-color, #e0e0e0); }
        .narrow aside { width: 100%; max-height: 45%; border-right: 0; border-top: 1px solid var(--divider-color, #e0e0e0); }
        #map { flex: 1; min-height: 240px; z-index: 0; }
        #map.dark { background: #1c1c1c; }
        #map.dark .leaflet-tile-pane .leaflet-tile { filter: invert(0.9) hue-rotate(170deg) brightness(1.5) contrast(1.2) saturate(0.3); }
        button { font: inherit; border: 0; border-radius: 10px; padding: 9px 14px; cursor: pointer; background: var(--secondary-background-color, #eee); color: var(--primary-text-color); }
        button.primary { background: var(--primary-color); color: var(--text-primary-color, #fff); }
        button.danger { background: var(--error-color, #db4437); color: #fff; }
        button.icon { background: transparent; color: inherit; padding: 6px; font-size: 22px; line-height: 1; }
        button:disabled { opacity: .5; cursor: default; }
        .row { display: flex; gap: 8px; flex-wrap: wrap; margin: 8px 0; }
        .zone { display: flex; align-items: center; gap: 10px; padding: 10px; border-radius: 12px; cursor: pointer; }
        .zone:hover { background: var(--secondary-background-color, #f3f3f3); }
        .dot { width: 14px; height: 14px; border-radius: 50%; flex: none; }
        .zone .meta { font-size: 13px; color: var(--secondary-text-color); }
        label.check { display: flex; align-items: center; gap: 8px; margin-top: 12px; cursor: pointer; font-size: 14px; color: var(--primary-text-color); }
        label.check input { width: 18px; height: 18px; margin: 0; }
        .help { font-size: 14px; color: var(--secondary-text-color); line-height: 1.4; margin: 8px 0; }
        label { display: block; font-size: 13px; color: var(--secondary-text-color); margin-top: 12px; }
        select { width: 100%; box-sizing: border-box; font: inherit; padding: 9px 10px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--primary-background-color); color: var(--primary-text-color); }
        input[type=text], input[type=number] { width: 100%; box-sizing: border-box; font: inherit; padding: 9px 10px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--primary-background-color); color: var(--primary-text-color); }
        input[type=color] { width: 48px; height: 36px; border: 0; background: none; padding: 0; }
        input[type=range] { width: 100%; }
        .tol { display: flex; gap: 8px; align-items: center; }
        .tol input[type=number] { width: 80px; }
        .msg { margin: 8px 0; padding: 10px 12px; border-radius: 10px; font-size: 14px; background: var(--success-color, #43a047); color: #fff; }
        .msg.error { background: var(--error-color, #db4437); }
        .layers { position: absolute; top: 10px; right: 10px; z-index: 1000; display: flex; gap: 4px; background: var(--card-background-color, #fff); border-radius: 10px; padding: 4px; box-shadow: 0 1px 4px rgba(0,0,0,.25); }
        .layers button { padding: 6px 10px; font-size: 13px; }
        .layers button.active { background: var(--primary-color); color: var(--text-primary-color, #fff); }
        .mapwrap { position: relative; flex: 1; display: flex; min-height: 240px; }
        .corner { width: 16px; height: 16px; margin: -8px 0 0 -8px; border-radius: 50%; background: #fff; border: 3px solid var(--sz-color); box-sizing: border-box; }
        .corner.selected { background: var(--sz-color); transform: scale(1.3); }
        .mid { width: 10px; height: 10px; margin: -5px 0 0 -5px; border-radius: 50%; background: var(--sz-color); opacity: .7; }
        .person { width: 30px; height: 30px; margin: -15px 0 0 -15px; border-radius: 50%; background: var(--primary-color); color: #fff; display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 600; border: 2px solid #fff; box-shadow: 0 1px 3px rgba(0,0,0,.4); background-size: cover; background-position: center; }
        .leaflet-container { font: inherit; background: var(--secondary-background-color, #ddd); }
      </style>
      <div class="root ${this._narrow ? "narrow" : ""}">
        <header>
          <button class="icon menu" title="Menu" aria-label="Menu">☰</button>
          <span>${escapeHtml(t.title)}</span>
        </header>
        <div class="body">
          <aside></aside>
          <div class="mapwrap">
            <div id="map"></div>
            <div class="layers">
              <button data-layer="map" class="active">${escapeHtml(t.map)}</button>
              <button data-layer="satellite">${escapeHtml(t.satellite)}</button>
              <button data-overlay hidden>${escapeHtml(t.overlay)}</button>
            </div>
          </div>
        </div>
      </div>`;
    this._root = this.shadowRoot.querySelector(".root");
    this._aside = this.shadowRoot.querySelector("aside");
    this.shadowRoot.querySelector(".menu").addEventListener("click", () => {
      this.dispatchEvent(new Event("hass-toggle-menu", { bubbles: true, composed: true }));
    });
    this.shadowRoot.querySelectorAll(".layers button[data-layer]").forEach((btn) =>
      btn.addEventListener("click", () => this._setLayer(btn.dataset.layer))
    );
    this.shadowRoot.querySelector(".layers button[data-overlay]").addEventListener("click", () => this._toggleOverlay());
  }

  _initMap() {
    const L = this.L;
    const el = this.shadowRoot.getElementById("map");
    const { latitude, longitude } = this._hass.config;
    this._map = L.map(el, { zoomControl: true, attributionControl: true }).setView([latitude, longitude], 17);
    this._setLayer("map");
    this._margin = createMarginLayer(L, () => this._marginShapes()).addTo(this._map);
    this._zoneLayer = L.layerGroup().addTo(this._map);
    this._editLayer = L.layerGroup().addTo(this._map);
    this._peopleLayer = L.layerGroup().addTo(this._map);
    this._map.on("click", (ev) => this._onMapClick(ev));
    new ResizeObserver(() => this._map.invalidateSize()).observe(el);
    this._updatePeople();
  }

  async _setLayer(name) {
    this._layerName = name;
    if (!this._map) return;
    const request = (this._layerRequest = (this._layerRequest || 0) + 1);
    const layer = await addBaseLayer(this.L, this._map, this._hass, name);
    if (request !== this._layerRequest) {
      layer.remove(); // the user switched again while this one was loading
      return;
    }
    if (this._tiles) this._tiles.remove();
    this._tiles = layer;
    this._applyDark();
    this.shadowRoot.querySelectorAll(".layers button[data-layer]").forEach((b) => b.classList.toggle("active", b.dataset.layer === name));
  }

  // Like Home Assistant's own maps: in dark mode the street map is inverted.
  _applyDark() {
    const el = this.shadowRoot.getElementById("map");
    const dark = Boolean(this._hass && this._hass.themes && this._hass.themes.darkMode);
    if (el) el.classList.toggle("dark", dark && this._layerName === "map");
  }

  async _loadZones() {
    try {
      this._zones = await this._hass.callWS({ type: "shape_zones/zones/list" });
    } catch (err) {
      this._zones = [];
      this._showMessage(err.message || String(err), true);
    }
    this._drawZones();
    this._renderAside();
  }

  _fitAll() {
    const pts = this._zones.flatMap((z) => z.outer);
    if (pts.length) this._map.fitBounds(pts, { padding: [30, 30], maxZoom: 19 });
  }

  async _loadOverlay() {
    let settings;
    try {
      settings = await this._hass.callWS({ type: "shape_zones/settings" });
    } catch (err) {
      return; // older backend or not loaded: simply no extra layer
    }
    this._settings = settings || {};
    this._applyOverlay(this._settings.overlay);
    if (this._mode === "view") this._renderAside();
  }

  // Show the chosen parcel map (or none) and switch it on.
  _applyOverlay(overlay) {
    if (this._overlay) {
      this._overlay.remove();
      this._overlay = null;
    }
    const btn = this.shadowRoot.querySelector(".layers button[data-overlay]");
    btn.hidden = !overlay;
    btn.classList.toggle("active", Boolean(overlay));
    if (overlay) this._overlay = createOverlayLayer(this.L, overlay).addTo(this._map);
  }

  async _chooseOverlay(key, url = "", layers = "") {
    try {
      const res = await this._hass.callWS({ type: "shape_zones/settings/overlay", overlay: key, url, layers });
      Object.assign(this._settings, { overlay: res.overlay, overlay_key: key, overlay_url: url, overlay_layers: layers });
      this._overlayCustom = false;
      this._wmsDraft = null;
      this._applyOverlay(res.overlay);
      this._message = { text: this._t.saved, error: false };
    } catch (err) {
      this._message = { text: err.code === "overlay_incomplete" ? this._t.wmsIncomplete : (err.message || String(err)), error: true };
    }
    this._renderAside();
  }

  _parcelSection() {
    const t = this._t;
    const s = this._settings;
    if (!s || !s.overlay_choices || (this._hass.user && this._hass.user.is_admin === false)) return "";
    const current = this._overlayCustom ? "custom" : (s.overlay_key || "none");
    const groups = {};
    for (const c of s.overlay_choices) (groups[c.country] = groups[c.country] || []).push(c);
    const opt = (value, label) => `<option value="${escapeHtml(value)}" ${value === current ? "selected" : ""}>${escapeHtml(label)}</option>`;
    const options = [
      opt("none", t.none),
      ...Object.entries(groups).map(([country, list]) =>
        `<optgroup label="${escapeHtml(t.countries[country] || country.toUpperCase())}">${list.map((c) => opt(c.key, c.name)).join("")}</optgroup>`),
      opt("custom", t.customWms),
    ].join("");
    const draft = this._wmsDraft || { url: s.overlay_url || "", layers: s.overlay_layers || "" };
    const custom = current === "custom" ? `
      <label>${escapeHtml(t.wmsUrl)}<input type="text" name="wms_url" value="${escapeHtml(draft.url)}"></label>
      <label>${escapeHtml(t.wmsLayers)}<input type="text" name="wms_layers" value="${escapeHtml(draft.layers)}"></label>
      <div class="row"><button class="primary" data-act="wms">${escapeHtml(t.save)}</button></div>` : "";
    return `<h4>${escapeHtml(t.parcels)}</h4>
      <select name="overlay">${options}</select>
      <p class="help">${escapeHtml(t.parcelsHelp)}</p>${custom}`;
  }

  _toggleOverlay() {
    if (!this._overlay) return;
    const on = !this._map.hasLayer(this._overlay);
    if (on) this._overlay.addTo(this._map);
    else this._overlay.remove();
    this.shadowRoot.querySelector(".layers button[data-overlay]").classList.toggle("active", on);
  }

  // Zones whose tolerance margin is shown: all saved ones plus the one being edited.
  _marginShapes() {
    const draftId = this._draft && this._draft.id;
    const shapes = (this._zones || []).filter((z) => !draftId || z.id !== draftId);
    if (this._draft && this._draft.outer.length >= 3 && this._mode !== "draw") shapes.push(this._draft);
    return shapes;
  }

  _drawZones() {
    const L = this.L;
    if (this._margin) this._margin.redraw();
    this._zoneLayer.clearLayers();
    for (const zone of this._zones) {
      // Wake-up circles: dashed, not clickable, only to show where the phone wakes up.
      for (const [lat, lon, radius] of zone.wake_circles || []) {
        L.circle([lat, lon], {
          radius, color: zone.color, weight: 2, opacity: 0.9, dashArray: "8 6",
          fillColor: zone.color, fillOpacity: 0.06, interactive: false,
        }).addTo(this._zoneLayer);
      }
      if (this._draft && this._draft.id === zone.id) continue;
      const poly = L.polygon([zone.outer, ...zone.holes], {
        color: zone.color, weight: 2, fillOpacity: 0.2,
      }).addTo(this._zoneLayer);
      poly.bindTooltip(escapeHtml(zone.name), { sticky: true });
      poly.on("click", (ev) => {
        if (this._mode !== "view") return;
        L.DomEvent.stop(ev);
        this._startEdit(zone);
      });
    }
  }

  _updatePeople() {
    if (!this._map || !this._hass) return;
    const L = this.L;
    this._peopleLayer.clearLayers();
    for (const [entityId, state] of Object.entries(this._hass.states)) {
      if (!entityId.startsWith("person.")) continue;
      const { latitude, longitude, entity_picture: picture, friendly_name: name } = state.attributes;
      if (typeof latitude !== "number" || typeof longitude !== "number") continue;
      const initials = escapeHtml((name || entityId.slice(7)).split(/\s+/).map((w) => w[0]).join("").slice(0, 2).toUpperCase());
      const style = picture ? ` style="background-image:url('${encodeURI(picture)}')"` : "";
      const icon = L.divIcon({ className: "", html: `<div class="person"${style}>${picture ? "" : initials}</div>` });
      L.marker([latitude, longitude], { icon, interactive: false, keyboard: false }).addTo(this._peopleLayer);
    }
  }

  /* ---------- drawing and editing ---------- */

  _startDraw() {
    this._mode = "draw";
    this._draft = {
      name: "",
      color: COLORS[this._zones.length % COLORS.length],
      icon: "mdi:vector-polygon",
      tolerance: 10,
      request_position: true,
      outer: [],
      holes: [],
    };
    this._selectedCorner = null;
    this._confirmDelete = false;
    this._message = null;
    this._renderDraft();
    this._renderAside();
  }

  _startEdit(zone) {
    this._mode = "edit";
    this._draft = JSON.parse(JSON.stringify(zone));
    this._selectedCorner = null;
    this._confirmDelete = false;
    this._message = null;
    this._drawZones();
    this._renderDraft();
    this._renderAside();
    this._map.fitBounds(zone.outer, { padding: [40, 40], maxZoom: 19 });
  }

  _cancel() {
    this._mode = "view";
    this._draft = null;
    this._import = null;
    this._editLayer.clearLayers();
    this._drawZones();
    this._renderAside();
  }

  _onMapClick(ev) {
    if (this._mode === "draw") {
      this._draft.outer.push([ev.latlng.lat, ev.latlng.lng]);
      this._renderDraft();
      this._renderAside();
    } else if (this._mode === "edit" && this._selectedCorner !== null) {
      this._selectedCorner = null;
      this._renderDraft();
      this._renderAside();
    }
  }

  _renderDraft() {
    const L = this.L;
    const d = this._draft;
    this._editLayer.clearLayers();
    if (this._margin) this._margin.redraw();
    if (!d) return;
    const color = d.color;
    if (d.outer.length >= 2) {
      const shape = this._mode === "draw" && d.outer.length < 3 ? L.polyline(d.outer, { color, weight: 3 }) : L.polygon([d.outer, ...d.holes], { color, weight: 3, fillOpacity: 0.25, dashArray: this._mode === "draw" ? "6 6" : null });
      shape.addTo(this._editLayer);
    }
    const n = d.outer.length;
    d.outer.forEach((pt, i) => {
      const icon = L.divIcon({ className: "", html: `<div class="corner ${i === this._selectedCorner ? "selected" : ""}" style="--sz-color:${color}"></div>`, iconSize: [0, 0] });
      const marker = L.marker(pt, { icon, draggable: true, autoPan: true }).addTo(this._editLayer);
      marker.on("drag", (ev) => {
        const ll = ev.target.getLatLng();
        d.outer[i] = [ll.lat, ll.lng];
        this._redrawShapeOnly();
      });
      marker.on("dragend", () => this._renderDraft());
      marker.on("click", (ev) => {
        L.DomEvent.stop(ev);
        if (this._mode === "draw" && i === 0 && n >= 3) {
          this._finishDraw();
          return;
        }
        this._selectedCorner = this._selectedCorner === i ? null : i;
        this._renderDraft();
        this._renderAside();
      });
    });
    if (this._mode === "edit" && n >= 3) {
      d.outer.forEach((pt, i) => {
        const next = d.outer[(i + 1) % n];
        const mid = [(pt[0] + next[0]) / 2, (pt[1] + next[1]) / 2];
        const icon = L.divIcon({ className: "", html: `<div class="mid" style="--sz-color:${color}"></div>`, iconSize: [0, 0] });
        const marker = L.marker(mid, { icon, draggable: true }).addTo(this._editLayer);
        const insert = (ll) => {
          d.outer.splice(i + 1, 0, [ll.lat, ll.lng]);
          this._selectedCorner = i + 1;
          this._renderDraft();
          this._renderAside();
        };
        marker.on("dragend", (ev) => insert(ev.target.getLatLng()));
        marker.on("click", (ev) => {
          L.DomEvent.stop(ev);
          insert(ev.target.getLatLng());
        });
      });
    }
  }

  _redrawShapeOnly() {
    // Cheap update while dragging: only the outline, not all handles.
    const L = this.L;
    const d = this._draft;
    this._editLayer.eachLayer((layer) => {
      if (layer instanceof L.Polygon || layer instanceof L.Polyline) layer.setLatLngs(layer instanceof L.Polygon ? [d.outer, ...d.holes] : d.outer);
    });
    if (this._margin) this._margin.redraw();
  }

  _finishDraw() {
    if (this._draft.outer.length < 3) {
      this._showMessage(this._t.tooFew, true);
      return;
    }
    this._mode = "edit";
    this._renderDraft();
    this._renderAside();
    const input = this._aside.querySelector("input[name=name]");
    if (input) input.focus();
  }

  _undo() {
    this._draft.outer.pop();
    this._renderDraft();
    this._renderAside();
  }

  _deleteCorner() {
    if (this._selectedCorner === null || this._draft.outer.length <= 3) return;
    this._draft.outer.splice(this._selectedCorner, 1);
    this._selectedCorner = null;
    this._renderDraft();
    this._renderAside();
  }

  async _save() {
    const t = this._t;
    const d = this._draft;
    const name = (d.name || "").trim();
    if (!name) {
      this._showMessage(t.nameMissing, true);
      return;
    }
    if (d.outer.length < 3) {
      this._showMessage(t.tooFew, true);
      return;
    }
    const payload = { name, outer: d.outer, holes: d.holes, color: d.color, icon: d.icon || "mdi:vector-polygon", tolerance: Number(d.tolerance), request_position: d.request_position !== false };
    try {
      if (d.id) await this._hass.callWS({ type: "shape_zones/zones/update", zone_id: d.id, ...payload });
      else await this._hass.callWS({ type: "shape_zones/zones/create", ...payload });
    } catch (err) {
      this._showMessage(err.message || String(err), true);
      return;
    }
    this._mode = "view";
    this._draft = null;
    this._editLayer.clearLayers();
    this._message = { text: t.saved, error: false };
    await this._loadZones();
  }

  async _delete() {
    if (!this._confirmDelete) {
      this._confirmDelete = true;
      this._renderAside();
      return;
    }
    try {
      await this._hass.callWS({ type: "shape_zones/zones/delete", zone_id: this._draft.id });
    } catch (err) {
      this._showMessage(err.message || String(err), true);
      return;
    }
    this._mode = "view";
    this._draft = null;
    this._editLayer.clearLayers();
    this._message = { text: this._t.deleted, error: false };
    await this._loadZones();
  }

  _showMessage(text, error) {
    this._message = { text, error };
    this._renderAside();
  }

  /* ---------- import / export ---------- */

  async _readImport(fileObj) {
    let content;
    try {
      content = await fileObj.text();
      this._import = await this._hass.callWS({ type: "shape_zones/zones/import_preview", content, filename: fileObj.name });
    } catch (err) {
      this._showMessage(err.message || String(err), true);
      return;
    }
    this._mode = "import";
    this._message = null;
    const L = this.L;
    this._editLayer.clearLayers();
    for (const z of this._import.zones) {
      L.polygon([z.outer, ...z.holes], { color: "#ff9800", weight: 3, dashArray: "6 6", fillOpacity: 0.2 })
        .bindTooltip(escapeHtml(z.name), { sticky: true })
        .addTo(this._editLayer);
    }
    const pts = this._import.zones.flatMap((z) => z.outer);
    if (pts.length) this._map.fitBounds(pts, { padding: [30, 30], maxZoom: 19 });
    this._renderAside();
  }

  async _acceptImport() {
    const errors = [];
    let i = this._zones.length;
    for (const z of this._import.zones) {
      try {
        await this._hass.callWS({
          type: "shape_zones/zones/create",
          name: z.name, outer: z.outer, holes: z.holes,
          color: COLORS[i++ % COLORS.length],
        });
      } catch (err) {
        errors.push(`${z.name}: ${err.message || err}`);
      }
    }
    this._mode = "view";
    this._import = null;
    this._editLayer.clearLayers();
    this._message = errors.length ? { text: errors.join(" · "), error: true } : { text: this._t.imported, error: false };
    await this._loadZones();
    this._fitAll();
  }

  async _export() {
    try {
      const data = await this._hass.callWS({ type: "shape_zones/zones/export" });
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/geo+json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "shape-zones.geojson";
      this.shadowRoot.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (err) {
      this._showMessage(err.message || String(err), true);
    }
  }

  /* ---------- side panel ---------- */

  _renderAside() {
    const t = this._t;
    const msg = this._message ? `<div class="msg ${this._message.error ? "error" : ""}">${escapeHtml(this._message.text)}</div>` : "";
    if (this._mode === "view") {
      const list = this._zones.length
        ? this._zones.map((z) => `
            <div class="zone" data-id="${escapeHtml(z.id)}" role="button" tabindex="0" title="${escapeHtml(t.edit)}">
              <span class="dot" style="background:${escapeHtml(z.color)}"></span>
              <div><div>${escapeHtml(z.name)}</div><div class="meta">${formatArea(z.area_m2)} · ${z.outer.length} ${escapeHtml(t.corners)}</div></div>
            </div>`).join("")
        : `<p class="help">${escapeHtml(t.noZones)}</p>`;
      this._aside.innerHTML = `${msg}<div class="row">
          <button class="primary" data-act="new">＋ ${escapeHtml(t.newZone)}</button>
          <button data-act="import">${escapeHtml(t.import)}</button>
          ${this._zones.length ? `<button data-act="export">${escapeHtml(t.export)}</button>` : ""}
          <input type="file" accept=".geojson,.json,.kml,application/geo+json,application/vnd.google-earth.kml+xml" hidden>
        </div>${list}${this._parcelSection()}`;
      const file = this._aside.querySelector("input[type=file]");
      file.addEventListener("change", () => file.files[0] && this._readImport(file.files[0]));
      this._bind({
        new: () => this._startDraw(),
        import: () => file.click(),
        export: () => this._export(),
        wms: () => {
          const url = this._aside.querySelector("[name=wms_url]").value.trim();
          const layers = this._aside.querySelector("[name=wms_layers]").value.trim();
          this._wmsDraft = { url, layers }; // keep what was typed if it is refused
          this._chooseOverlay("custom", url, layers);
        },
      });
      const sel = this._aside.querySelector("select[name=overlay]");
      if (sel) sel.addEventListener("change", () => {
        if (sel.value === "custom") {
          this._overlayCustom = true;
          this._message = null;
          this._renderAside();
        } else this._chooseOverlay(sel.value);
      });
      this._aside.querySelectorAll(".zone").forEach((el) => {
        const open = () => this._startEdit(this._zones.find((z) => z.id === el.dataset.id));
        el.addEventListener("click", open);
        el.addEventListener("keydown", (ev) => { if (ev.key === "Enter") open(); });
      });
      return;
    }

    if (this._mode === "import") {
      const imp = this._import;
      const found = imp.zones.map((z) => `<div class="zone"><span class="dot" style="background:#ff9800"></span><div><div>${escapeHtml(z.name)}</div><div class="meta">${formatArea(z.area_m2)} · ${z.outer.length} ${escapeHtml(t.corners)}</div></div></div>`).join("");
      const skipped = imp.skipped.map((z) => `<li><b>${escapeHtml(z.name)}</b>: ${escapeHtml(z.reason)}</li>`).join("");
      this._aside.innerHTML = `${msg}
        <p class="help">${escapeHtml(t.importHelp)}</p>
        <div class="row">
          <button class="primary" data-act="accept" ${imp.zones.length ? "" : "disabled"}>${escapeHtml(t.importAll)} (${imp.zones.length})</button>
          <button data-act="cancel">${escapeHtml(t.cancel)}</button>
        </div>
        ${imp.zones.length ? `<h4>${escapeHtml(t.importFound)}</h4>${found}` : ""}
        ${imp.skipped.length ? `<h4>${escapeHtml(t.importSkipped)}</h4><ul class="help">${skipped}</ul>` : ""}`;
      this._bind({ accept: () => this._acceptImport(), cancel: () => this._cancel() });
      return;
    }

    const d = this._draft;
    if (this._mode === "draw") {
      this._aside.innerHTML = `${msg}
        <p class="help">${escapeHtml(t.drawHelp)}</p>
        <p class="help">${d.outer.length} ${escapeHtml(t.corners)}</p>
        <div class="row">
          <button class="primary" data-act="done" ${d.outer.length < 3 ? "disabled" : ""}>${escapeHtml(t.done)}</button>
          <button data-act="undo" ${d.outer.length ? "" : "disabled"}>${escapeHtml(t.undo)}</button>
          <button data-act="cancel">${escapeHtml(t.cancel)}</button>
        </div>`;
      this._bind({ done: () => this._finishDraw(), undo: () => this._undo(), cancel: () => this._cancel() });
      return;
    }

    this._aside.innerHTML = `${msg}
      <p class="help">${escapeHtml(t.editHelp)}</p>
      <label>${escapeHtml(t.name)}<input type="text" name="name" maxlength="50" value="${escapeHtml(d.name)}"></label>
      <div class="row">
        <label>${escapeHtml(t.color)}<br><input type="color" name="color" value="${escapeHtml(d.color)}"></label>
        <label style="flex:1">${escapeHtml(t.icon)}<input type="text" name="icon" value="${escapeHtml(d.icon)}"></label>
      </div>
      <label>${escapeHtml(t.tolerance)}
        <div class="tol"><input type="range" name="tolerance" min="0" max="100" step="1" value="${Number(d.tolerance)}"><input type="number" name="tolerance_n" min="0" max="100" value="${Number(d.tolerance)}"> m</div>
      </label>
      <p class="help">${escapeHtml(t.toleranceHelp)}</p>
      <label class="check"><input type="checkbox" name="request_position" ${d.request_position !== false ? "checked" : ""}> ${escapeHtml(t.requestPosition)}</label>
      <p class="help">${escapeHtml(t.requestPositionHelp)}</p>
      <p class="help">${d.outer.length} ${escapeHtml(t.corners)}</p>
      <div class="row">
        <button class="primary" data-act="save">${escapeHtml(t.save)}</button>
        <button data-act="cancel">${escapeHtml(t.cancel)}</button>
        <button data-act="corner" ${this._selectedCorner === null || d.outer.length <= 3 ? "disabled" : ""}>${escapeHtml(t.deleteCorner)}</button>
        ${d.id ? `<button class="danger" data-act="delete">${escapeHtml(this._confirmDelete ? t.reallyDelete : t.delete)}</button>` : ""}
      </div>`;
    const q = (n) => this._aside.querySelector(`[name=${n}]`);
    q("name").addEventListener("input", (ev) => { d.name = ev.target.value; });
    q("icon").addEventListener("input", (ev) => { d.icon = ev.target.value; });
    q("color").addEventListener("input", (ev) => { d.color = ev.target.value; this._renderDraft(); });
    const setTol = (v) => {
      d.tolerance = Math.max(0, Math.min(100, Number(v) || 0));
      q("tolerance").value = d.tolerance;
      q("tolerance_n").value = d.tolerance;
      if (this._margin) this._margin.redraw(); // the lighter band follows the slider
    };
    q("request_position").addEventListener("change", (ev) => { d.request_position = ev.target.checked; });
    q("tolerance").addEventListener("input", (ev) => setTol(ev.target.value));
    q("tolerance_n").addEventListener("change", (ev) => setTol(ev.target.value));
    this._bind({ save: () => this._save(), cancel: () => this._cancel(), corner: () => this._deleteCorner(), delete: () => this._delete() });
  }

  _bind(actions) {
    for (const [act, fn] of Object.entries(actions)) {
      const el = this._aside.querySelector(`[data-act=${act}]`);
      if (el) el.addEventListener("click", fn);
    }
  }
}

if (!customElements.get("shape-zones-panel")) {
  customElements.define("shape-zones-panel", ShapeZonesPanel);
}
