/*
 * «Ingen allergier eller matbehov» is exclusive per person on step 5 of the
 * RSVP form (Story 2.4; FR-25, UX-DR21; EXPERIENCE.md › Choice control).
 *
 * Only an enhancement: without it the server refuses «Ingen …» together with
 * a category or a note and asks the guest to choose one. Within one person's
 * fieldset (`[data-allergy-group]`), ticking «Ingen …» unticks the
 * categories, and ticking a category unticks «Ingen …». The note is never
 * cleared, so nothing typed is lost. Vanilla, no build step.
 *
 * While «Ingen …» is ticked, the person's or-line and categories
 * (`[data-allergy-categories]`) are hidden, so a large household gets a
 * shorter step (DW-101, Rikke 2026-12-05). A group that loads with both
 * ticked (the server's conflict error) keeps its categories visible, so the
 * guest can see what to fix.
 */
(function () {
  "use strict";

  function showCategories(group) {
    var none = group.querySelector("[data-allergy-none]");
    var categories = group.querySelector("[data-allergy-categories]");
    if (!none || !categories) {
      return;
    }
    var anyCategory = group.querySelector("[data-allergy-category]:checked");
    categories.hidden = none.checked && !anyCategory;
  }

  document.querySelectorAll("[data-allergy-group]").forEach(showCategories);

  document.addEventListener("change", function (event) {
    var input = event.target;
    if (!(input instanceof HTMLInputElement)) {
      return;
    }
    var group = input.closest("[data-allergy-group]");
    if (!group) {
      return;
    }
    if (input.checked) {
      var selector = input.hasAttribute("data-allergy-none")
        ? "[data-allergy-category]"
        : input.hasAttribute("data-allergy-category")
          ? "[data-allergy-none]"
          : null;
      if (selector) {
        group.querySelectorAll(selector).forEach(function (other) {
          other.checked = false;
        });
      }
    }
    if (input.hasAttribute("data-allergy-none")) {
      showCategories(group);
    }
  });
})();
