/*
 * The envelope's gate on the guest front page (spec-konvolutt-apning.md,
 * AD-21). Loaded in `<head>` without `defer`, so it runs before the body is
 * painted: it puts `has-envelope` on `<html>` only on a first visit on this
 * device, and the stylesheet shows the cover only under that class. So a first
 * visit never flashes the invitation, and a later one never flashes the cover.
 *
 * The cover is skipped, and the page is exactly as without JavaScript, when
 * the guest has asked for less motion (or the browser cannot say), under
 * forced colours, when `localStorage` is blocked (reading it throws), when the
 * browser cannot animate elements, or when the envelope has been opened here
 * before (envelope.js stores the flag).
 *
 * If envelope.js never runs (a failed download), nothing could open the
 * cover; so at `load`, a cover that envelope.js has not marked ready is
 * taken away again.
 */
(function () {
  "use strict";
  var root = document.documentElement;
  try {
    if (
      !window.matchMedia("(prefers-reduced-motion: no-preference)").matches ||
      window.matchMedia("(forced-colors: active)").matches ||
      typeof root.animate !== "function" ||
      window.localStorage.getItem("konvolutt-apnet") !== null
    ) {
      return;
    }
  } catch (error) {
    return; // storage blocked: straight to the invitation
  }
  root.classList.add("has-envelope");
  window.addEventListener("load", function () {
    if (!document.querySelector('[data-envelope="ready"]')) {
      root.classList.remove("has-envelope");
    }
  });
})();
