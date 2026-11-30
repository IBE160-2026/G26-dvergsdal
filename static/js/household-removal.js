"use strict";

const removalPanel = document.querySelector("[data-removal-panel]");

if (removalPanel && typeof window.HTMLDialogElement?.prototype.showModal === "function") {
  const removalDialog = document.createElement("dialog");
  removalDialog.className = removalPanel.className;
  removalDialog.setAttribute("role", "alertdialog");
  removalDialog.setAttribute("aria-labelledby", "removal-title");
  removalDialog.setAttribute("aria-describedby", "removal-description");
  removalDialog.setAttribute("aria-modal", "true");
  removalDialog.append(...removalPanel.childNodes);
  removalPanel.replaceWith(removalDialog);

  const cancel = removalDialog.querySelector("[data-removal-cancel]");
  removalDialog.addEventListener("cancel", (event) => {
    event.preventDefault();
    window.location.replace(cancel.href);
  });
  removalDialog.addEventListener("click", (event) => {
    if (event.target === removalDialog) window.location.replace(cancel.href);
  });
  const initialFocus =
    removalDialog.querySelector('[aria-invalid="true"], [role="alert"]') ??
    removalDialog.querySelector("#removal-title");
  if (initialFocus.getAttribute("role") === "alert") initialFocus.tabIndex = -1;
  initialFocus.setAttribute("autofocus", "");
  removalDialog.showModal();
  initialFocus.focus();
}
