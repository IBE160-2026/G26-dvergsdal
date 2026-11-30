"use strict";

// Story 7.2 follow-up (UX-DR32): turn the server-rendered confirmation into a modal dialog
// with «Avbryt» focused. Esc and a tap on the backdrop cancel, just like «Avbryt».
const block = document.querySelector("[data-withdrawal-dialog]");

if (block && typeof HTMLDialogElement !== "undefined") {
  const dialog = document.createElement("dialog");
  dialog.className = "guest-dialog paper-sheet";
  dialog.setAttribute("role", "alertdialog");
  dialog.setAttribute("aria-labelledby", block.getAttribute("aria-labelledby"));
  dialog.setAttribute("aria-describedby", block.getAttribute("aria-describedby"));
  dialog.setAttribute("aria-modal", "true");
  while (block.firstChild) dialog.append(block.firstChild);
  block.replaceWith(dialog);

  const cancel = dialog.querySelector("[data-withdrawal-cancel]");
  let leaving = false;
  const leave = () => {
    if (leaving) return;
    leaving = true;
    window.location.assign(cancel.href);
  };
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
  dialog.showModal();
  cancel.focus();
  // The page is opened at #trekke-samtykket, and the browser focuses that target after
  // this script has run, which sends focus behind the modal. Put it back on «Avbryt»,
  // unless the guest has already moved focus inside the dialog.
  const refocus = () => {
    if (!dialog.contains(document.activeElement)) cancel.focus();
  };
  window.addEventListener("load", () => requestAnimationFrame(refocus), { once: true });
}
