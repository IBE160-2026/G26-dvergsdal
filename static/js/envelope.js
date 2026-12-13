/*
 * The envelope opening on the guest front page (spec-konvolutt-apning.md,
 * decisions 3–5 of spec-konvolutt-og-nye-farger.md; approved in
 * .working/konvolutt-14-gyllen.html). Runs only when envelope-gate.js has
 * shown the cover (`has-envelope` on `<html>`).
 *
 * A tap (or Enter or Space) on the envelope:
 * 1. 0–2.2 s: the flap opens and carries the seal with it (site.css; slowed
 *    from 1.4 s by Rikke after her phone test, 2026-12-11);
 * 2. 2.0–3.2 s: the card, a copy of the hero sheet, rises a little out of the
 *    pocket;
 * 3. 3.3–5.5 s: in one movement the envelope falls down and out of the screen,
 *    open flap and all, while the card stays where it is;
 * 4. 5.6–7.0 s: the card moves into the hero's place while the cover fades,
 *    and then fades away over the real hero sheet (0.3 s).
 * Then the cover is removed and the page is at the top. After an opening made
 * with the keyboard, focus is on the hero sheet; after a tap, focus is left
 * alone, so no ring shows (Rikke, MT-153, 2026-12-11). The flag `konvolutt-apnet` is stored at the tap (and again at the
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

  var FLAP_MS = 2200; // the flap's transition in site.css
  var RISE_AT = 2000;
  var FALL_AT = 3300;
  var SETTLE_AT = 5600;
  var SETTLE_MS = 1400;
  var FADE_MS = 300;
  var viaKeyboard = false;
  var flyer = null;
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
    if (flyer) {
      flyer.remove();
    }
    hero.style.visibility = "";
    root.classList.remove("has-envelope");
    document.removeEventListener("click", skip, true);
    document.removeEventListener("keydown", skipByKey);
    document.removeEventListener("focusin", focusElsewhere);
    toTop();
    if (!keepFocus && viaKeyboard) {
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
      viaKeyboard = true;
      skip(event);
    }
  }

  // The torn paper edge (filter #edge-b3 on `.paper-sheet::before`) is costly
  // to redraw while the card moves and grows, and phones stutter. So the sheet
  // is drawn once, at the hero's own size, into a plain picture
  // (paper-sheet.js), and the moving copies show that picture instead
  // (`is-baked`). It is the same picture the real sheet shows, so the copy and
  // the sheet match when they meet. If anything fails, the copies keep the
  // live filter.
  var baked = null;

  // Drawn while the guest is still looking at the closed envelope, so the
  // picture is ready long before the card starts to move.
  var bakingStarted = false;

  function startBaking() {
    if (!bakingStarted && window.paperSheet) {
      bakingStarted = true;
      var box = hero.getBoundingClientRect();
      window.paperSheet.bake(box.width, box.height, function (picture) {
        if (!done) {
          baked = picture;
          [copy, flyer].forEach(useBaked);
        }
      });
    }
  }

  function useBaked(element) {
    if (element && baked) {
      // Scaled up and down while it moves, so drawn smoothly, not pixelated.
      window.paperSheet.show(element, Object.assign({}, baked, { rendering: "auto" }));
    }
  }

  // The card is a copy of the real hero sheet, scaled to the pocket's width.
  // It is made, and the sheet's picture drawn, while the guest is still
  // looking at the closed envelope, so the tap only has to start the flap
  // (Rikke, 2026-12-11: «den hopper åpen»).
  function prepare() {
    if (copy) {
      return;
    }
    copy = hero.cloneNode(true);
    copy.querySelectorAll("[id]").forEach(function (element) {
      element.removeAttribute("id");
    });
    copy.inert = true;
    copy.setAttribute("aria-hidden", "true");
    copy.style.width = hero.getBoundingClientRect().width + "px";
    card.append(copy);
    cover.classList.add("is-prepared");
    startBaking();
  }

  function open() {
    opening = true;
    // Drawing a sheet takes a moment on a slow phone, so none starts while the
    // flap opens: it never stalls and then jumps open (Rikke, 2026-12-11:
    // «den hopper åpen»).
    if (window.paperSheet) {
      window.paperSheet.holdFor(FLAP_MS);
    }
    remember();
    toTop();
    prepare();
    var heroBox = hero.getBoundingClientRect();
    copy.style.width = heroBox.width + "px";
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
      // The flying copy is drawn now, at its full size and unseen, so the torn
      // paper edge is painted once before the glide instead of in every frame
      // while the card grows (Rikke: torn edges all the way, 2026-12-11).
      flyer = copy.cloneNode(true);
      useBaked(flyer);
      var to = hero.getBoundingClientRect();
      flyer.classList.add("envelope-flying");
      Object.assign(flyer.style, {
        left: to.left + "px",
        top: to.top + "px",
        width: to.width + "px",
        transform: "none",
        opacity: "0"
      });
      document.body.append(flyer);
      button.style.transform = "translateY(" + drop + "px)";
      place(RISEN, drop);
    }, FALL_AT);

    window.setTimeout(function () {
      if (done) {
        return;
      }
      var from = card.getBoundingClientRect();
      var to = hero.getBoundingClientRect();
      flyer.style.opacity = "";
      copy.remove();
      copy = flyer;
      hero.style.visibility = "hidden";
      cover.classList.add("is-settling");
      var dx = from.left - to.left;
      var dy = from.top - to.top;
      var s = from.width / to.width;
      var settle = copy.animate(
        [{ transform: "translate(" + dx + "px, " + dy + "px) scale(" + s + ")" }, { transform: "none" }],
        { duration: SETTLE_MS, easing: "cubic-bezier(0.4, 0, 0.2, 1)", fill: "forwards" }
      );
      // The real sheet shows under the copy, and the copy fades away over it,
      // so a last pixel of difference never shows as a jump (Rikke, MT-153).
      settle.onfinish = function () {
        hero.style.visibility = "";
        copy.animate([{ opacity: 1 }, { opacity: 0 }], {
          duration: FADE_MS,
          fill: "forwards"
        }).onfinish = function () {
          finish(false);
        };
      };
    }, SETTLE_AT);
  }

  button.addEventListener("click", function (event) {
    if (!opening) {
      // A click with no pointer behind it (detail 0) is Enter or Space. After a
      // tap, the envelope lets go of focus, so no ring follows the finger
      // through the opening or onto the sheet (Rikke, MT-153, 2026-12-11).
      viaKeyboard = event.detail === 0;
      if (!viaKeyboard) {
        button.blur();
      }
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
  if (document.readyState === "complete") {
    window.setTimeout(prepare, 200);
  } else {
    window.addEventListener("load", function () {
      window.setTimeout(prepare, 200);
    });
  }
})();
