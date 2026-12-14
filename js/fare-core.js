/* Address-to-address fare estimator core. Shared by browser widget and Node tests.
   Distance: OpenStreetMap Nominatim geocoding + OSRM road routing; falls back to
   straight-line (haversine) x 1.25 when routing fails. No API keys. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.FareEstimatorCore = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";
  var BASE = 3.0, PER_MILE = 3.75, TI_DISCOUNT = 0.25, ROAD_FACTOR = 1.25;
  var METERS_PER_MILE = 1609.344;
  // Cape Cod / Massachusetts bias box: left, top, right, bottom (lon/lat)
  var VIEWBOX = "-70.75,42.05,-69.90,41.20";

  function round2(n) { return Math.round((n + Number.EPSILON) * 100) / 100; }

  function fare(miles, insecure) {
    var m = Math.max(0, Number(miles) || 0);
    var full = round2(BASE + PER_MILE * m);
    var discounted = round2(full * (1 - TI_DISCOUNT));
    return { miles: m, full: full, discounted: discounted, total: insecure ? discounted : full, discountApplied: !!insecure };
  }

  function haversineMiles(a, b) {
    var R = 3958.7613, rad = Math.PI / 180;
    var dLat = (b.lat - a.lat) * rad, dLon = (b.lon - a.lon) * rad;
    var s = Math.sin(dLat / 2) * Math.sin(dLat / 2) +
      Math.cos(a.lat * rad) * Math.cos(b.lat * rad) * Math.sin(dLon / 2) * Math.sin(dLon / 2);
    return 2 * R * Math.asin(Math.min(1, Math.sqrt(s)));
  }

  function withTimeout(url, ms, opts) {
    var ctl = typeof AbortController !== "undefined" ? new AbortController() : null;
    var t = setTimeout(function () { if (ctl) ctl.abort(); }, ms);
    var o = Object.assign({ signal: ctl ? ctl.signal : undefined }, opts || {});
    return fetch(url, o).then(function (r) { clearTimeout(t); if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); },
      function (e) { clearTimeout(t); throw e; });
  }

  var geoCache = {};
  function geocode(q) {
    q = String(q || "").trim();
    if (!q) return Promise.resolve(null);
    var key = q.toLowerCase();
    if (geoCache[key]) return Promise.resolve(geoCache[key]);
    var url = "https://nominatim.openstreetmap.org/search?format=json&addressdetails=0&limit=1&countrycodes=us&viewbox=" +
      VIEWBOX + "&q=" + encodeURIComponent(q);
    return withTimeout(url, 10000, { headers: { "Accept": "application/json" } }).then(function (j) {
      if (!j || !j.length) return null;
      var p = { lat: parseFloat(j[0].lat), lon: parseFloat(j[0].lon), label: j[0].display_name };
      geoCache[key] = p;
      return p;
    });
  }

  function roadMiles(a, b) {
    var url = "https://router.project-osrm.org/route/v1/driving/" + a.lon + "," + a.lat + ";" + b.lon + "," + b.lat + "?overview=false";
    return withTimeout(url, 10000).then(function (j) {
      if (!j || j.code !== "Ok" || !j.routes || !j.routes.length) throw new Error("no route");
      return { miles: j.routes[0].distance / METERS_PER_MILE, source: "road" };
    }).catch(function () {
      return { miles: haversineMiles(a, b) * ROAD_FACTOR, source: "approx" };
    });
  }

  return { fare: fare, round2: round2, haversineMiles: haversineMiles, geocode: geocode, roadMiles: roadMiles, VIEWBOX: VIEWBOX };
});
