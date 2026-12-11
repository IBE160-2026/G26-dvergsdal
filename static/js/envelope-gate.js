/*
 * The envelope's gate on the guest front page (spec-konvolutt-apning.md,
 * AD-21). Loaded in `<head>` without `defer`, so it runs before the body is
 * painted: it puts `has-envelope` on `<html>` only on a first visit on this
 * device, and the stylesheet shows the cover only under that class. So a first
 * visit never flashes the invitation, and a later one never flashes the cover.
 *
 * The cover is skipped, and the page is exactly as without JavaScript, when
 * the guest has asked for less motion (or the browser cannot say), under
 * forced colours, when `localStorage` cannot be read or written, when the
 * browser cannot animate elements, when the address has a fragment (an
 * arrival meant for a place on the page, such as `#status`), or when the
 * envelope has been opened here before (envelope.js stores the flag).
 *
 * If envelope.js never runs (a failed download), nothing could open the
 * cover; so at `DOMContentLoaded`, which comes after deferred scripts, a
 * cover that envelope.js has not marked ready is taken away again.
 */
(function () {
  "use strict";
  var root = document.documentElement;
  try {
    if (
      !window.matchMedia("(prefers-reduced-motion: no-preference)").matches ||
      window.matchMedia("(forced-colors: active)").matches ||
      typeof root.animate !== "function" ||
      window.location.hash !== "" ||
      window.localStorage.getItem("konvolutt-apnet") !== null
    ) {
      return;
    }
    // The flag must be writable too, or the cover would show on every visit.
    window.localStorage.setItem("konvolutt-probe", "1");
    window.localStorage.removeItem("konvolutt-probe");
  } catch (error) {
    return; // storage blocked or full: straight to the invitation
  }
  root.classList.add("has-envelope");
  // DOMContentLoaded fires after the deferred envelope.js has run.
  document.addEventListener("DOMContentLoaded", function () {
    if (!document.querySelector('[data-envelope="ready"]')) {
      root.classList.remove("has-envelope");
    }
  });
})();
