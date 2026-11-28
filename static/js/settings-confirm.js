"use strict";

const preview = document.querySelector("[data-settings-dialog]");

if (preview && typeof HTMLDialogElement !== "undefined") {
  const dialog = document.createElement("dialog");
  dialog.className = preview.className;
  dialog.setAttribute("role", "alertdialog");
  dialog.setAttribute("aria-labelledby", "settings-confirm-title");
  dialog.setAttribute("aria-describedby", "settings-confirm-description");
  dialog.setAttribute("aria-modal", "true");
  while (preview.firstChild) dialog.append(preview.firstChild);
  preview.replaceWith(dialog);

  const cancel = dialog.querySelector("[data-settings-cancel]");
  const returnToForm = () => window.history.back();
  cancel?.addEventListener("click", (event) => {
    event.preventDefault();
    returnToForm();
  });
  dialog.addEventListener("cancel", (event) => {
    event.preventDefault();
    returnToForm();
  });
  dialog.addEventListener("click", (event) => {
    if (event.target === dialog) returnToForm();
  });
  dialog.showModal();
  cancel?.focus();
}
