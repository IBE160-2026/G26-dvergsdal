/*
 * The envelope opening on the guest front page (spec-konvolutt-apning.md,
 * decisions 3–5 of spec-konvolutt-og-nye-farger.md; approved in
 * .working/konvolutt-14-gyllen.html). Runs only when envelope-gate.js has
 * shown the cover (`has-envelope` on `<html>`).
 *
 * A tap (or Enter or Space) on the envelope:
 * 1. 0–1.4 s: the flap opens and carries the seal with it (site.css);
 * 2. 1.3–2.5 s: the card, a copy of the hero sheet, rises a little out of the
 *    pocket;
 * 3. 2.6–4.8 s: in one movement the envelope falls down and out of the screen,
 *    open flap and all, while the card stays where it is;
 * 4. 4.9–6.3 s: the card moves into the hero's place and becomes the
 *    invitation, while the cover fades.
 * Then the cover is removed, the page is at the top and focus is on the hero
 * sheet. The flag `konvolutt-apnet` is stored at the tap (and again at the
 * end), so a guest who leaves during the opening goes straight in next time.
 *
 * A second tap or key during the opening jumps straight to the end (not the
 * second click of a double-click, nor a held key's repeats). Focus that
 * reaches the page outside the cover by any way (Tab, a screen reader's
 * cursor, find in page) skips it too and stays where it went, so nobody
 * ever reaches a link hidden under the cover.
 */
(function () {
  "use strict";
  var root = document.documentElement;
  var cover = document.querySelector("[data-envelope]");
  var hero = document.querySelector(".hero");
  if (!cover || !hero || !root.classList.contains("has-envelope")) {
    return;
  }
  var button = cover.querySelector(".envelope");
  var pocket = cover.querySelector(".envelope__window");
  var card = cover.querySelector(".envelope__card");

  var RISE_AT = 1300;
  var FALL_AT = 2600;
  var SETTLE_AT = 4900;
  var SETTLE_MS = 1400;
  var RISEN = 0.3; // how much of the card is out of the pocket after the rise
  var POCKET_DEPTH = 0.9; // where the card's top sits in the closed envelope
  var FLAP_HEIGHT = 0.68; // the open flap stands this far above the envelope

  var copy = null;
  var opening = false;
  var done = false;

  function toTop() {
    try {
      window.scrollTo({ top: 0, left: 0, behavior: "instant" });
    } catch (error) {
      window.scrollTo(0, 0); // a browser that rejects "instant"
    }
  }

  function remember() {
    try {
      window.localStorage.setItem("konvolutt-apnet", "1");
    } catch (error) {
      // Storage blocked: the cover simply shows again on the next visit.
    }
  }

  function finish(keepFocus) {
    if (done) {
      return;
    }
    done = true;
    remember();
    cover.remove();
    if (copy) {
      copy.remove();
    }
    hero.style.visibility = "";
    root.classList.remove("has-envelope");
    document.removeEventListener("click", skip, true);
    document.removeEventListener("keydown", skipByKey);
    document.removeEventListener("focusin", focusElsewhere);
    toTop();
    if (!keepFocus) {
      hero.setAttribute("tabindex", "-1");
      hero.focus({ preventScroll: true });
    }
  }

  function skip(event) {
    if (event.type === "click" && event.detail > 1) {
      return; // the second click of a double-click is not a second tap
    }
    event.preventDefault();
    event.stopPropagation();
    finish(false);
  }

  function skipByKey(event) {
    if (event.repeat) {
      return; // a held key is one press
    }
    if (event.key === "Enter" || event.key === " " || event.key === "Escape") {
      skip(event);
    }
  }

  function open() {
    opening = true;
    remember();
    toTop();

    // The card is a copy of the real hero sheet, scaled to the pocket's width.
    copy = hero.cloneNode(true);
    copy.querySelectorAll("[id]").forEach(function (element) {
      element.removeAttribute("id");
    });
    copy.inert = true;
    copy.setAttribute("aria-hidden", "true");
    var heroBox = hero.getBoundingClientRect();
    copy.style.width = heroBox.width + "px";
    card.append(copy);
    var scale = pocket.clientWidth / heroBox.width;
    var cardHeight = heroBox.height * scale;
    var envelopeHeight = button.clientHeight;

    // `risen` is how much of the card is above the pocket's bottom edge;
    // `lift` holds the card still on screen while the envelope moves down.
    function place(risen, lift) {
      var y = cardHeight * (1 - risen) - envelopeHeight * POCKET_DEPTH - (lift || 0);
      card.style.transform = "translateY(" + y + "px) scale(" + scale + ")";
    }
    place(0);
    cover.classList.add("is-opening");
    // From the next task on, so the tap or key that opened it is not a skip.
    window.setTimeout(function () {
      if (!done) {
        document.addEventListener("click", skip, true);
        document.addEventListener("keydown", skipByKey);
      }
    }, 0);

    window.setTimeout(function () {
      if (done) {
        return;
      }
      cover.classList.add("is-rising");
      place(RISEN);
    }, RISE_AT);

    window.setTimeout(function () {
      if (done) {
        return;
      }
      // Far enough that the open flap leaves the screen too, and at least far
      // enough that the whole card is free of the pocket.
      var top = button.getBoundingClientRect().top;
      var drop = Math.max(
        window.innerHeight - top + envelopeHeight * FLAP_HEIGHT + 40,
        cardHeight * 0.7 - envelopeHeight * POCKET_DEPTH + 40
      );
      cover.classList.add("is-falling");
      button.style.transform = "translateY(" + drop + "px)";
      place(RISEN, drop);
    }, FALL_AT);

    window.setTimeout(function () {
      if (done) {
        return;
      }
      var from = card.getBoundingClientRect();
      var to = hero.getBoundingClientRect();
      copy.classList.add("envelope-flying");
      Object.assign(copy.style, {
        left: to.left + "px",
        top: to.top + "px",
        width: to.width + "px"
      });
      document.body.append(copy);
      hero.style.visibility = "hidden";
      cover.classList.add("is-settling");
      var dx = from.left - to.left;
      var dy = from.top - to.top;
      var s = from.width / to.width;
      var settle = copy.animate(
        [{ transform: "translate(" + dx + "px, " + dy + "px) scale(" + s + ")" }, { transform: "none" }],
        { duration: SETTLE_MS, easing: "cubic-bezier(0.4, 0, 0.2, 1)", fill: "forwards" }
      );
      settle.onfinish = function () {
        finish(false);
      };
    }, SETTLE_AT);
  }

  button.addEventListener("click", function () {
    if (!opening) {
      open();
    }
  });
  // Focus that reaches the page by any way (Tab, a screen reader's cursor,
  // find in page, an anchor) skips the cover and stays where it went.
  function focusElsewhere(event) {
    if (!cover.contains(event.target)) {
      finish(true);
    }
  }
  document.addEventListener("focusin", focusElsewhere);
  cover.setAttribute("data-envelope", "ready");
})();
