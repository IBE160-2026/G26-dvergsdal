// Round five 2a (Rikke, 2026-12-09): the RSVP form's pop-ups for the programme,
// Hardingasete and privacy (rsvp/includes/info-dialogs.html). Each button with
// `data-info-dialog` opens the dialog with that id as a modal. «Lukk», Esc and a
// tap on the backdrop close it, and focus goes back to the button. Without this
// script the buttons are what they are in the HTML: links that open the page in
// a new tab, and the privacy submit that saves the step (AD-1).
(function () {
  "use strict";

  for (const opener of document.querySelectorAll("[data-info-dialog]")) {
    const dialog = document.getElementById(opener.dataset.infoDialog);
    if (!dialog || typeof dialog.showModal !== "function") continue;

    if (opener.tagName === "A") {
      // It opens a pop-up now, not a new tab, so it is a button.
      opener.setAttribute("role", "button");
      opener.querySelector("[data-new-tab]")?.remove();
      opener.addEventListener("keydown", (event) => {
        if (event.key !== " ") return;
        event.preventDefault();
        opener.click();
      });
    }

    opener.addEventListener("click", (event) => {
      // Ctrl/Cmd/Shift-click or a middle click keeps the link's own new tab.
      if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      dialog.showModal();
    });
    dialog.querySelector("[data-info-dialog-close]")?.addEventListener("click", () => dialog.close());
    dialog.addEventListener("close", () => opener.focus());
    dialog.addEventListener("click", (event) => {
      if (event.target !== dialog) return;
      const { left, right, top, bottom } = dialog.getBoundingClientRect();
      if (event.clientX < left || event.clientX > right || event.clientY < top || event.clientY > bottom) {
        dialog.close();
      }
    });
  }
})();
