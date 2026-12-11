/*
 * Step 2 of the RSVP form, «Hvilke dager skal dere være med?» (round five 2b;
 * FR-14, FR-70; EXPERIENCE.md › Microcopy). Rikke: the days for each person
 * «skal komme med en gang … og bli borte igjen».
 *
 * Only an enhancement: the day groups (`[data-day-groups]`) are always in the
 * markup. Picking the third choice (`[data-day-pick]`) shows them at once and
 * enables their inputs; picking one of the first two hides them and disables
 * every input in them, so a hidden group is never sent. The third choice's
 * `aria-expanded` follows (it names the groups with `aria-controls`, the
 * GOV.UK conditional-reveal pattern). The state is also set at start and on
 * `pageshow`, since a reload or the back/forward cache can restore a checked
 * radio without a `change`. Without this script the guest picks the third
 * choice and «Fortsett», and the server shows the groups on the same page.
 * Vanilla, no build step.
 */
(function () {
  "use strict";

  var groups = document.querySelector("[data-day-groups]");
  var pick = document.querySelector("[data-day-pick]");
  if (!groups || !pick) {
    return;
  }

  function show(visible) {
    groups.hidden = !visible;
    pick.setAttribute("aria-expanded", visible ? "true" : "false");
    groups.querySelectorAll("input").forEach(function (input) {
      input.disabled = !visible;
    });
  }

  document.addEventListener("change", function (event) {
    var input = event.target;
    if (input instanceof HTMLInputElement && input.name === pick.name) {
      show(pick.checked);
    }
  });
  window.addEventListener("pageshow", function () {
    show(pick.checked);
  });
  show(pick.checked);
})();
