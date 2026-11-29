"use strict";

const editor = document.querySelector("[data-household-form]");
const addPerson = editor?.querySelector("[data-household-add-person]");

if (addPerson) {
  const total = editor.querySelector("#id_form-TOTAL_FORMS");
  const people = editor.querySelector("[data-household-people]");
  const template = document.querySelector("[data-household-person-template]");

  addPerson.addEventListener("click", (event) => {
    event.preventDefault();
    const index = Number(total.value);
    const max = Number(editor.dataset.maxPeople);
    if (index >= max) return;

    const person = template.content.cloneNode(true);
    person.querySelector("[data-household-person-number]").textContent = index + 1;
    for (const field of person.querySelectorAll("[id], [name], [for]")) {
      for (const attribute of ["id", "name", "for"]) {
        const value = field.getAttribute(attribute);
        if (value) field.setAttribute(attribute, value.replace("__prefix__", index));
      }
    }
    const name = person.querySelector(`#id_form-${index}-name`);
    people.append(person);
    total.value = index + 1;
    if (index + 1 === max) addPerson.remove();
    name.focus();
  });
}

editor?.querySelector("[data-household-errors]")?.focus();

const preview = document.querySelector("[data-household-confirm]");
if (preview && typeof HTMLDialogElement !== "undefined") {
  const dialog = document.createElement("dialog");
  dialog.className = preview.className;
  dialog.setAttribute("role", "alertdialog");
  dialog.setAttribute("aria-labelledby", preview.getAttribute("aria-labelledby"));
  dialog.append(...preview.childNodes);
  preview.replaceWith(dialog);
  const cancel = dialog.querySelector("[data-household-cancel]");
  dialog.addEventListener("cancel", (event) => {
    event.preventDefault();
    cancel.click();
  });
  dialog.showModal();
  cancel.focus();
}
