// Investment universe: "Select all / none" for the country checkboxes (the boxes work without JS too).
(function () {
  "use strict";
  document.querySelectorAll("[data-check-group]").forEach(function (group) {
    group.querySelectorAll("[data-check]").forEach(function (button) {
      button.addEventListener("click", function () {
        var on = button.getAttribute("data-check") === "all";
        group.querySelectorAll("input[type=checkbox]").forEach(function (box) { box.checked = on; });
      });
    });
  });
})();
