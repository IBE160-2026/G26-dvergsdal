/*
 * Copy payment details or a guest's invitation URL (Stories 2.7 and 6.3).
 *
 * The values are plain selectable text without JavaScript. The buttons are
 * shown only when `navigator.clipboard.writeText` exists in a
 * secure context. A click writes the button's `data-copy`, empties every
 * other `.copy-status` and puts «Kopiert» in this row's. When the write is
 * refused, the row's value is revealed if necessary and selected, and the
 * status reads «Trykk og hold for å kopiere». The status spans are in the
 * page from load; the script empties and fills their text with a short delay
 * so a repeat is announced again.
 */
(function () {
  "use strict";
  var clipboard = navigator.clipboard;
  if (!window.isSecureContext || !clipboard || typeof clipboard.writeText !== "function") {
    return;
  }
  var statuses = document.querySelectorAll(".copy-status");
  var announcement;

  function show(status, text) {
    window.clearTimeout(announcement);
    Array.prototype.forEach.call(statuses, function (other) {
      if (other !== status) {
        other.textContent = "";
      }
    });
    // Emptied first and filled a moment later, so the same text twice is
    // still a change the screen reader announces.
    status.textContent = "";
    announcement = window.setTimeout(function () {
      status.textContent = text;
    }, 100);
  }

  function selectValue(value) {
    var range = document.createRange();
    range.selectNodeContents(value);
    var selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
  }

  Array.prototype.forEach.call(document.querySelectorAll("button[data-copy]"), function (button) {
    var row = button.closest("dd");
    var status = row.querySelector(".copy-status");
    var value = row.querySelector("[data-copy-value]");
    var fallback = row.querySelector("[data-copy-fallback]");
    var unavailable = row.querySelector("[data-copy-unavailable]");
    if (fallback) fallback.hidden = true;
    if (unavailable) unavailable.hidden = true;
    button.hidden = false;
    button.addEventListener("click", function () {
      clipboard.writeText(button.getAttribute("data-copy")).then(
        function () {
          if (fallback) fallback.hidden = true;
          show(status, "Kopiert");
        },
        function () {
          if (fallback) fallback.hidden = false;
          selectValue(value);
          show(status, "Trykk og hold for å kopiere");
        }
      );
    });
  });
})();
