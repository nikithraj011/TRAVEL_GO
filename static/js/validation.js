/* TravelGo – client-side form validation (the server validates again, this is only for faster feedback).
   Usage: <form data-validate> and on inputs: data-rules="required|email|min:2|match:password|int:1:20" */
(function () {
  "use strict";
  var EMAIL = /^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$/;
  var PHONE = /^\+?[0-9][0-9\s\-]{8,14}$/;

  function check(input, form) {
    var rules = (input.getAttribute("data-rules") || "").split("|").filter(Boolean);
    var value = (input.type === "file" ? "" : input.value).trim();
    for (var i = 0; i < rules.length; i++) {
      var parts = rules[i].split(":"), name = parts[0];
      if (name === "required" && !value) return "This field is required.";
      if (!value) continue;
      if (name === "email" && !EMAIL.test(value)) return "Enter a valid email address.";
      if (name === "phone" && !PHONE.test(value)) return "Enter a valid phone number (9-15 digits).";
      if (name === "min" && value.length < parseInt(parts[1], 10)) return "Please enter at least " + parts[1] + " characters.";
      if (name === "password" && (value.length < 8 || !/[A-Za-z]/.test(value) || !/\d/.test(value))) return "Use 8+ characters with a letter and a number.";
      if (name === "match") { var other = form.querySelector("[name='" + parts[1] + "']"); if (other && other.value !== input.value) return "Passwords do not match."; }
      if (name === "int") { var n = Number(value); if (!Number.isInteger(n) || n < +parts[1] || n > +parts[2]) return "Enter a whole number between " + parts[1] + " and " + parts[2] + "."; }
      if (name === "positive" && !(Number(value) > 0)) return "Enter a number greater than 0.";
      if (name === "futuredate") { var d = new Date(value + "T00:00:00"), t = new Date(); t.setHours(0, 0, 0, 0); if (isNaN(d) || d <= t) return "Travel date must be in the future."; }
    }
    if (input.type === "file" && input.files && input.files[0]) {
      var max = parseFloat(input.getAttribute("data-max-mb") || "4");
      if (input.files[0].size > max * 1024 * 1024) return "File is larger than " + max + " MB.";
    }
    return "";
  }

  function show(input, message) {
    var group = input.closest(".form-group") || input.parentNode;
    var out = group.querySelector(".field-error");
    input.classList.toggle("is-invalid", !!message);
    input.setAttribute("aria-invalid", message ? "true" : "false");
    if (out) out.textContent = message;
  }

  document.querySelectorAll("form[data-validate]").forEach(function (form) {
    var fields = form.querySelectorAll("[data-rules], input[type='file']");
    fields.forEach(function (input) {
      input.addEventListener("blur", function () { show(input, check(input, form)); });
      input.addEventListener("input", function () { if (input.classList.contains("is-invalid")) show(input, check(input, form)); });
      input.addEventListener("change", function () { if (input.type === "file") show(input, check(input, form)); });
    });
    form.addEventListener("submit", function (e) {
      var firstBad = null;
      fields.forEach(function (input) {
        var msg = check(input, form);
        show(input, msg);
        if (msg && !firstBad) firstBad = input;
      });
      if (firstBad) { e.preventDefault(); firstBad.focus(); }
    });
  });
})();
