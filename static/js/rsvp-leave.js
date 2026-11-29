const exit = document.querySelector("[data-rsvp-exit]");
const dialog = document.getElementById("rsvp-leave");

if (exit && typeof dialog?.showModal === "function") {
  exit.addEventListener("click", (event) => {
    event.preventDefault();
    dialog.showModal();
    dialog.querySelector("[data-rsvp-stay]").focus();
  });
  dialog.addEventListener("close", () => exit.focus());
}
