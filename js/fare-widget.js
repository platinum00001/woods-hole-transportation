/* Fare estimator widget: wires up any [data-fare-estimator] form on the page. */
(function () {
  "use strict";
  var C = window.FareEstimatorCore;
  if (!C) return;
  var forms = document.querySelectorAll("[data-fare-estimator]");
  var money = function (n) { return "$" + n.toFixed(2); };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };

  Array.prototype.forEach.call(forms, function (form) {
    var pick = form.querySelector("[data-fe-pickup]"), drop = form.querySelector("[data-fe-dropoff]");
    var locBtn = form.querySelector("[data-fe-locate]");
    var disc = form.querySelector("[data-fe-discount]");
    var manual = form.querySelector("[data-fe-manual]"), milesIn = form.querySelector("[data-fe-miles]");
    var out = form.querySelector("[data-fe-result]"), status = form.querySelector("[data-fe-status]");
    var btn = form.querySelector("[data-fe-go]");
    var myLoc = null; // {lat, lon} when pickup came from the device location
    var last = null;  // last distance result {miles, source, manual}
    var timer = null, runId = 0;

    function setStatus(msg, isErr) { status.textContent = msg || ""; status.className = "fe-status" + (isErr ? " err" : ""); }
    function showManual(show) { manual.hidden = !show; }

    function render() {
      if (!last) return;
      var f = C.fare(last.miles, disc.checked);
      var mi = (Math.round(last.miles * 10) / 10).toFixed(1);
      var html = '<div class="fe-price">';
      if (f.discountApplied) {
        html += '<s class="fe-was"><span class="fe-sr">Original estimate </span>' + money(f.full) + '</s> <b class="fe-now">' + money(f.discounted) + "</b>";
      } else {
        html += '<b class="fe-now">' + money(f.full) + "</b>";
      }
      html += '<span class="fe-lbl">estimated fare</span></div>';
      html += '<p class="fe-miles">Trip distance: about ' + mi + " miles" +
        (last.source === "approx" ? " (approximate straight-line estimate)" : last.source === "manual" ? " (entered by you)" : " by road") + "</p>";
      if (f.discountApplied) html += '<p class="fe-disc">Transportation insecurity discount (25% off) applied: you save ' + money(C.round2(f.full - f.discounted)) + ".</p>";
      if (last.note) html += '<p class="fe-src">' + esc(last.note) + "</p>";
      html += '<p class="fe-note">Estimate only; final fare by meter.</p>';
      out.innerHTML = html;
      out.hidden = false;
    }

    function resolvePoint(input, isPickup) {
      if (isPickup && myLoc) return Promise.resolve(myLoc);
      return C.geocode(input.value).catch(function () { return null; });
    }

    function calculate(auto) {
      var id = ++runId;
      var manualMiles = parseFloat(milesIn.value);
      if (!manual.hidden && milesIn.value !== "" && isFinite(manualMiles) && manualMiles >= 0 && (!pick.value.trim() && !myLoc || !drop.value.trim() || manual.dataset.force === "1")) {
        last = { miles: manualMiles, source: "manual" }; setStatus(""); render(); return;
      }
      if ((!pick.value.trim() && !myLoc) || !drop.value.trim()) {
        if (!auto) setStatus("Please enter both a pickup and a drop-off address.", true);
        return;
      }
      setStatus("Finding your route…");
      if (btn) btn.disabled = true;
      Promise.all([resolvePoint(pick, true), resolvePoint(drop, false)]).then(function (pts) {
        if (id !== runId) return null;
        if (!pts[0] || !pts[1]) {
          var which = !pts[0] && !pts[1] ? "both addresses" : !pts[0] ? "the pickup address" : "the drop-off address";
          showManual(true); manual.dataset.force = "1";
          setStatus("We couldn't find " + which + ". Check the spelling, or type the trip distance in miles below.", true);
          if (milesIn.value !== "" && isFinite(manualMiles) && manualMiles >= 0) { last = { miles: manualMiles, source: "manual" }; render(); }
          return null;
        }
        showManual(false); manual.dataset.force = "0";
        return C.roadMiles(pts[0], pts[1]).then(function (d) {
          if (id !== runId) return;
          last = { miles: d.miles, source: d.source };
          setStatus("");
          render();
        });
      }).catch(function () {
        if (id !== runId) return;
        showManual(true); manual.dataset.force = "1";
        setStatus("The address lookup isn't available right now. You can type the trip distance in miles below.", true);
      }).then(function () { if (id === runId && btn) btn.disabled = false; });
    }

    function schedule() {
      clearTimeout(timer);
      timer = setTimeout(function () {
        if ((pick.value.trim() || myLoc) && drop.value.trim()) calculate(true);
      }, 900);
    }

    form.addEventListener("submit", function (e) { e.preventDefault(); clearTimeout(timer); calculate(false); });
    [pick, drop].forEach(function (el) {
      el.addEventListener("input", function () { if (el === pick) { myLoc = null; el.removeAttribute("data-located"); } schedule(); });
    });
    milesIn.addEventListener("input", function () {
      var m = parseFloat(milesIn.value);
      if (milesIn.value !== "" && isFinite(m) && m >= 0) { last = { miles: m, source: "manual" }; render(); }
    });
    disc.addEventListener("change", render);

    if (locBtn) locBtn.addEventListener("click", function () {
      if (!navigator.geolocation) { setStatus("Location isn't available in this browser. Please type your pickup address.", true); return; }
      setStatus("Getting your location…");
      navigator.geolocation.getCurrentPosition(function (pos) {
        myLoc = { lat: pos.coords.latitude, lon: pos.coords.longitude, label: "My current location" };
        pick.value = "My current location";
        pick.setAttribute("data-located", "1");
        setStatus("");
        if (drop.value.trim()) calculate(true);
      }, function () {
        setStatus("We couldn't get your location. Please type your pickup address.", true);
      }, { enableHighAccuracy: true, timeout: 12000, maximumAge: 60000 });
    });
  });
})();
