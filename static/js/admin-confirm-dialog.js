"use strict";

// Pretest polish, part 3 (EXPERIENCE.md › Admin protection tiers, tier 2): turn the
// server-rendered confirmation panel into a modal dialog. Without JavaScript the
// panel stays a page of its own. «Avbryt», Escape and a click on the backdrop all
// follow the «Avbryt» link, which points at the button that opened the confirmation.
const panel = document.querySelector("[data-confirm-dialog]");
const cancel = panel?.querySelector("[data-confirm-cancel]");

// Without a way out the page stays as it is (tier 1).
if (cancel && typeof window.HTMLDialogElement?.prototype.showModal === "function") {
  const dialog = document.createElement("dialog");
  dialog.className = panel.className;
  dialog.setAttribute("role", "alertdialog");
  dialog.setAttribute("aria-modal", "true");
  for (const name of ["aria-labelledby", "aria-describedby"]) {
    if (panel.hasAttribute(name)) dialog.setAttribute(name, panel.getAttribute(name));
  }
  dialog.append(...panel.childNodes);
  panel.replaceWith(dialog);

  let leaving = false;
  // Once the confirmation is sent it is saved on the server, so a late Escape, «Avbryt»
  // or backdrop click must not take the couple to a page that looks cancelled.
  dialog.addEventListener("submit", () => {
    leaving = true;
  });
  // `replace`, so Back does not return to the posted confirmation.
  const leave = () => {
    if (leaving) return;
    leaving = true;
    window.location.replace(cancel.href);
  };
  cancel.addEventListener("click", (event) => {
    event.preventDefault();
    leave();
  });
  dialog.addEventListener("cancel", (event) => {
    event.preventDefault();
    leave();
  });
  // Chromium may close a modal opened without user activation on Escape without a
  // cancelable `cancel` event; the question would then vanish, so leave on `close` too.
  dialog.addEventListener("close", leave, { once: true });
  dialog.addEventListener("click", (event) => {
    if (event.target !== dialog) return;
    const { left, right, top, bottom } = dialog.getBoundingClientRect();
    const inside =
      event.clientX >= left && event.clientX <= right && event.clientY >= top && event.clientY <= bottom;
    if (!inside) leave();
  });

  // The page marks its first focus with `autofocus`: «Avbryt», or a notice to read first.
  // `showModal` usually focuses it already; the explicit call and the check after `load`
  // keep it there if the browser has moved focus behind the modal meanwhile.
  const first = dialog.querySelector("[autofocus]") ?? cancel;
  dialog.showModal();
  first.focus();
  const refocus = () => {
    if (!dialog.contains(document.activeElement)) first.focus();
  };
  window.addEventListener("load", () => requestAnimationFrame(refocus), { once: true });
}
