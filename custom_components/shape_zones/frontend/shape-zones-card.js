/*
 * Shape Zones dashboard card: zones on a map, who is where, and a button
 * to the editor. Loaded automatically on every dashboard by the
 * integration; Leaflet is only fetched once a card is actually shown.
 */

const VERSION = new URL(import.meta.url).searchParams.get("v") || "dev";
const STATIC_URL = new URL(".", import.meta.url).pathname.replace(/\/$/, "");

const TEXT = {
  de: {
    name: "Shape Zones",
    description: "Deine gezeichneten Zonen auf der Karte, und wer gerade wo ist.",
    edit: "Bearbeiten",
    empty: "leer",
    people: (n) => (n === 1 ? "1 Person" : `${n} Personen`),
    noZones: "Noch keine Zonen. Zeichne sie im Shape-Zones-Editor.",
    notLoaded: "Shape Zones ist nicht eingerichtet.",
    title: "Titel (optional)",
    height: "Kartenhöhe in Pixeln",
    showList: "Liste unter der Karte anzeigen",
    satellite: "Satellitenbild statt Karte",
  },
  en: {
    name: "Shape Zones",
    description: "Your drawn zones on a map, and who is where right now.",
    edit: "Edit",
    empty: "empty",
    people: (n) => (n === 1 ? "1 person" : `${n} people`),
    noZones: "No zones yet. Draw them in the Shape Zones editor.",
    notLoaded: "Shape Zones is not set up.",
    title: "Title (optional)",
    height: "Map height in pixels",
    showList: "Show list below the map",
    satellite: "Satellite image instead of map",
  },
};

const lang = (hass) => TEXT[((hass && hass.language) || "en").startsWith("de") ? "de" : "en"];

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

const escapeHtml = (value) =>
  String(value).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

let leafletPromise;
function loadLeaflet() {
  if (window.L) return Promise.resolve(window.L);
  if (!leafletPromise) {
    leafletPromise = new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = `${STATIC_URL}/leaflet/leaflet.js?v=${VERSION}`;
      script.onload = () => resolve(window.L);
      script.onerror = reject;
      document.head.appendChild(script);
    });
  }
  return leafletPromise;
}

class ShapeZonesCard extends HTMLElement {
  static getStubConfig() {
    return { height: 300, show_list: true };
  }

  static getConfigElement() {
    return document.createElement("shape-zones-card-editor");
  }

  setConfig(config) {
    this._config = { height: 300, show_list: true, satellite: false, ...config };
    if (this._built) this._build();
  }

  getCardSize() {
    return Math.ceil((this._config.height || 300) / 50) + (this._config.show_list ? 2 : 0);
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6, rows: "auto" };
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) {
      this._build();
      this._loadZones();
    } else {
      this._refresh();
    }
  }

  connectedCallback() {
    if (this._map) setTimeout(() => this._map.invalidateSize(), 0);
  }

  _build() {
    this._built = true;
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    const c = this._config;
    const t = lang(this._hass);
    const admin = this._hass && this._hass.user && this._hass.user.is_admin;
    this.shadowRoot.innerHTML = `
      <link rel="stylesheet" href="${STATIC_URL}/leaflet/leaflet.css?v=${VERSION}">
      <style>
        ha-card { overflow: hidden; }
        .head { display: flex; align-items: center; justify-content: space-between; padding: 12px 16px 8px; }
        .head h2 { margin: 0; font-size: 18px; font-weight: 500; }
        .map { height: ${Number(c.height) || 300}px; z-index: 0; }
        .map.dark { background: #1c1c1c; }
        .map.dark .leaflet-tile-pane .leaflet-tile { filter: invert(0.9) hue-rotate(170deg) brightness(1.5) contrast(1.2) saturate(0.3); }
        .list { padding: 4px 8px 8px; }
        .zone { display: flex; align-items: center; gap: 10px; padding: 8px; border-radius: 10px; }
        .dot { width: 12px; height: 12px; border-radius: 50%; flex: none; }
        .name { flex: 1; }
        .who { font-size: 13px; color: var(--secondary-text-color); text-align: right; }
        .on .name { font-weight: 500; }
        .empty { padding: 16px; color: var(--secondary-text-color); }
        a.edit { color: var(--primary-color); text-decoration: none; font-size: 14px; }
        .person { width: 28px; height: 28px; margin: -14px 0 0 -14px; border-radius: 50%; background: var(--primary-color); color: #fff; display: flex; align-items: center; justify-content: center; font-size: 12px; font-weight: 600; border: 2px solid #fff; box-shadow: 0 1px 3px rgba(0,0,0,.4); background-size: cover; background-position: center; }
        .leaflet-container { font: inherit; background: var(--secondary-background-color, #ddd); }
      </style>
      <ha-card>
        ${c.title || admin ? `<div class="head"><h2>${escapeHtml(c.title || "")}</h2>${admin ? `<a class="edit" href="/shape-zones">${escapeHtml(t.edit)}</a>` : ""}</div>` : ""}
        <div class="map"></div>
        <div class="list"></div>
      </ha-card>`;
    const link = this.shadowRoot.querySelector("a.edit");
    if (link) {
      link.addEventListener("click", (ev) => {
        ev.preventDefault();
        history.pushState(null, "", "/shape-zones");
        window.dispatchEvent(new CustomEvent("location-changed"));
      });
    }
    this._map = null;
    this._initMap();
  }

  async _initMap() {
    let L;
    try {
      L = await loadLeaflet();
    } catch (err) {
      return;
    }
    const el = this.shadowRoot.querySelector(".map");
    const { latitude, longitude } = this._hass.config;
    this._map = L.map(el, { zoomControl: false, attributionControl: true, scrollWheelZoom: false }).setView([latitude, longitude], 16);
    const dark = Boolean(this._hass.themes && this._hass.themes.darkMode);
    el.classList.toggle("dark", dark && !this._config.satellite);
    addBaseLayer(L, this._map, this._hass, this._config.satellite ? "satellite" : "map");
    this._margin = createMarginLayer(L, () => this._zones || []).addTo(this._map);
    this._zoneLayer = L.layerGroup().addTo(this._map);
    this._peopleLayer = L.layerGroup().addTo(this._map);
    this._hass
      .callWS({ type: "shape_zones/settings" })
      .then((s) => {
        if (s && s.overlay && this._map) createOverlayLayer(L, s.overlay).addTo(this._map);
      })
      .catch(() => {}); // no extra layer configured or older backend
    new ResizeObserver(() => this._map && this._map.invalidateSize()).observe(el);
    this._drawZones(true);
    this._lastKey = null; // the map is new: draw people even if nothing changed
    this._refresh();
  }

  async _loadZones() {
    try {
      this._zones = await this._hass.callWS({ type: "shape_zones/zones/list" });
      this._error = null;
    } catch (err) {
      this._zones = [];
      this._error = lang(this._hass).notLoaded;
    }
    this._drawZones(true);
    this._refresh();
  }

  _drawZones(fit) {
    if (!this._map || !this._zones) return;
    const L = window.L;
    this._margin.redraw();
    this._zoneLayer.clearLayers();
    for (const z of this._zones) {
      L.polygon([z.outer, ...z.holes], { color: z.color, weight: 2, fillOpacity: 0.2 })
        .bindTooltip(escapeHtml(z.name), { sticky: true })
        .addTo(this._zoneLayer);
    }
    const pts = this._zones.flatMap((z) => z.outer);
    if (fit && pts.length) this._map.fitBounds(pts, { padding: [20, 20], maxZoom: 19 });
  }

  _occupancy() {
    const byZone = {};
    for (const st of Object.values(this._hass.states)) {
      const a = st.attributes || {};
      if (st.entity_id.startsWith("binary_sensor.") && a.zone_id && Array.isArray(a.entity_ids)) {
        byZone[a.zone_id] = a.entity_ids;
      }
    }
    return byZone;
  }

  _refresh() {
    if (!this._hass || !this._zones) return;
    const occupancy = this._occupancy();
    const key = JSON.stringify([occupancy, this._peopleKey()]);
    if (key === this._lastKey) return; // nothing relevant changed
    this._lastKey = key;
    this._renderList(occupancy);
    this._drawPeople();
  }

  _peopleKey() {
    return Object.values(this._hass.states)
      .filter((s) => s.entity_id.startsWith("person."))
      .map((s) => [s.entity_id, s.attributes.latitude, s.attributes.longitude]);
  }

  _renderList(occupancy) {
    const list = this.shadowRoot.querySelector(".list");
    const t = lang(this._hass);
    if (!this._config.show_list) {
      list.innerHTML = "";
      return;
    }
    if (this._error || !this._zones.length) {
      list.innerHTML = `<div class="empty">${escapeHtml(this._error || t.noZones)}</div>`;
      return;
    }
    const nameOf = (id) => (this._hass.states[id] && this._hass.states[id].attributes.friendly_name) || id;
    list.innerHTML = this._zones
      .map((z) => {
        const inside = occupancy[z.id] || [];
        const who = inside.length ? inside.map(nameOf).join(", ") : t.empty;
        return `<div class="zone ${inside.length ? "on" : ""}">
          <span class="dot" style="background:${escapeHtml(z.color)}"></span>
          <span class="name">${escapeHtml(z.name)}</span>
          <span class="who" title="${escapeHtml(t.people(inside.length))}">${escapeHtml(who)}</span>
        </div>`;
      })
      .join("");
  }

  _drawPeople() {
    if (!this._map) return;
    const L = window.L;
    this._peopleLayer.clearLayers();
    for (const st of Object.values(this._hass.states)) {
      if (!st.entity_id.startsWith("person.")) continue;
      const { latitude, longitude, entity_picture: picture, friendly_name: name } = st.attributes;
      if (typeof latitude !== "number" || typeof longitude !== "number") continue;
      const initials = escapeHtml((name || st.entity_id.slice(7)).split(/\s+/).map((w) => w[0]).join("").slice(0, 2).toUpperCase());
      const style = picture ? ` style="background-image:url('${encodeURI(picture)}')"` : "";
      const icon = L.divIcon({ className: "", html: `<div class="person"${style}>${picture ? "" : initials}</div>` });
      L.marker([latitude, longitude], { icon, interactive: false, keyboard: false }).addTo(this._peopleLayer);
    }
  }
}

class ShapeZonesCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = { ...config };
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    if (this._form) this._form.hass = hass;
    else this._render();
  }

  _render() {
    if (!this._hass || !this._config) return;
    const t = lang(this._hass);
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.computeLabel = (s) => ({ title: t.title, height: t.height, show_list: t.showList, satellite: t.satellite })[s.name];
      this._form.schema = [
        { name: "title", selector: { text: {} } },
        { name: "height", selector: { number: { min: 120, max: 1000, step: 10, mode: "box", unit_of_measurement: "px" } } },
        { name: "show_list", selector: { boolean: {} } },
        { name: "satellite", selector: { boolean: {} } },
      ];
      this._form.addEventListener("value-changed", (ev) => {
        this._config = ev.detail.value;
        this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: this._config }, bubbles: true, composed: true }));
      });
      this.appendChild(this._form);
    }
    this._form.hass = this._hass;
    this._form.data = { height: 300, show_list: true, satellite: false, ...this._config };
  }
}

if (!customElements.get("shape-zones-card")) customElements.define("shape-zones-card", ShapeZonesCard);
if (!customElements.get("shape-zones-card-editor")) customElements.define("shape-zones-card-editor", ShapeZonesCardEditor);

window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === "shape-zones-card")) {
  const t = TEXT[(navigator.language || "en").startsWith("de") ? "de" : "en"];
  window.customCards.push({ type: "shape-zones-card", name: t.name, description: t.description, preview: true, documentationURL: "https://github.com/PXLJAKE/ha-shape-zones" });
}
