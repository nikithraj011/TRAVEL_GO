/* TravelGo – booking form: dependent destination/package dropdowns and live price estimate */
(function () {
  "use strict";
  var dataEl = document.getElementById("packageData");
  var destSel = document.getElementById("destination_id");
  var pkgSel = document.getElementById("package_id");
  var travelers = document.getElementById("travelers");
  var dateInput = document.getElementById("travel_date");
  if (!dataEl || !destSel || !pkgSel) return;

  var packages = JSON.parse(dataEl.textContent);
  var inr = new Intl.NumberFormat("en-IN", { maximumFractionDigits: 0 });
  var $ = function (id) { return document.getElementById(id); };

  function fillPackages(destId, selectedId) {
    pkgSel.innerHTML = "";
    var list = packages.filter(function (p) { return String(p.destination_id) === String(destId); });
    var first = document.createElement("option");
    first.value = "";
    first.textContent = destId ? "Select a package" : "Select a destination first";
    pkgSel.appendChild(first);
    list.forEach(function (p) {
      var o = document.createElement("option");
      o.value = p.id;
      o.textContent = p.name + " (" + p.duration + "D) – ₹" + inr.format(p.price);
      if (String(p.id) === String(selectedId)) o.selected = true;
      pkgSel.appendChild(o);
    });
  }

  function update() {
    var p = packages.filter(function (x) { return String(x.id) === pkgSel.value; })[0];
    var n = parseInt(travelers.value, 10);
    var valid = Number.isInteger(n) && n >= 1;
    $("sumPackage").textContent = p ? p.name : "—";
    $("sumDuration").textContent = p ? p.duration + " days / " + (p.duration - 1) + " nights" : "—";
    $("sumPrice").textContent = p ? "₹" + inr.format(p.price) : "—";
    $("sumTravelers").textContent = valid ? n : "—";
    $("sumTotal").textContent = p && valid ? "₹" + inr.format(p.price * n) : "₹0";
  }

  // Pre-select the destination of the package the visitor clicked "Book Now" on
  var preselected = pkgSel.getAttribute("data-selected");
  if (preselected) {
    var chosen = packages.filter(function (p) { return String(p.id) === String(preselected); })[0];
    if (chosen) { destSel.value = chosen.destination_id; fillPackages(chosen.destination_id, chosen.id); }
  }

  destSel.addEventListener("change", function () { fillPackages(destSel.value, ""); update(); });
  pkgSel.addEventListener("change", update);
  travelers.addEventListener("input", update);
  update();
})();
