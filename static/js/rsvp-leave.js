(function () {
  "use strict";
  const form = document.getElementById("rsvp-form");
  const exit = form?.querySelector("[data-rsvp-exit]");
  const dialog = document.getElementById("rsvp-leave");
  if (!exit || !dialog) return;

  function snapshot() {
    const values = new FormData(form);
    for (const field of ["csrfmiddlewaretoken", "revisjon", "respondent", "innsending", "sum"]) {
      values.delete(field);
    }
    return new URLSearchParams([...values].filter(([, value]) => value !== "")).toString();
  }

  const initial = snapshot();
  let hasDraft = form.hasAttribute("data-rsvp-pending");
  if (form.hasAttribute("data-rsvp-csrf-failed") && initial) hasDraft = true;

  if (typeof dialog.showModal === "function") {
    exit.addEventListener("click", (event) => {
      if (!hasDraft && snapshot() === initial) return;
      event.preventDefault();
      dialog.showModal();
      dialog.querySelector("[data-rsvp-stay]").focus();
    });
    dialog.addEventListener("close", () => exit.focus());
    dialog.addEventListener("click", (event) => {
      if (event.target !== dialog) return;
      const { left, right, top, bottom } = dialog.getBoundingClientRect();
      if (event.clientX < left || event.clientX > right || event.clientY < top || event.clientY > bottom) {
        dialog.close();
      }
    });
  }

  if (!form.hasAttribute("data-rsvp-autosave") || !window.fetch || !window.AbortController) return;

  let saved = initial;
  let timer;
  let inFlight;
  let waitingToSubmit = false;
  let submitting = false;

  function scheduleSave() {
    window.clearTimeout(timer);
    timer = window.setTimeout(save, 220);
  }

  function autosavePayload() {
    const payload = new FormData(form);
    payload.set("action", "autosave");
    payload.delete("respondent");
    return payload;
  }

  function save() {
    const contents = snapshot();
    if (waitingToSubmit || inFlight || contents === saved) return;
    const payload = autosavePayload();
    const controller = new AbortController();
    const timeout = window.setTimeout(() => controller.abort(), 3000);
    inFlight = fetch(form.getAttribute("action") || location.href, {
      method: "POST",
      body: payload,
      credentials: "same-origin",
      signal: controller.signal,
    }).then(
      (response) => {
        if (response.status === 204) {
          saved = contents;
          hasDraft = true;
        }
      },
      () => {
        // A normal POST still carries the entire step after an offline save attempt.
      },
    ).finally(() => {
      window.clearTimeout(timeout);
      inFlight = null;
      if (!waitingToSubmit && snapshot() !== contents) scheduleSave();
    });
  }

  // Story 7.3: a reload or a closed tab within the 220 ms wait still keeps the last change.
  // A submit carries the whole step itself, so it needs no beacon.
  window.addEventListener("pagehide", () => {
    window.clearTimeout(timer);
    if (submitting || waitingToSubmit || !navigator.sendBeacon) return;
    const contents = snapshot();
    if (contents === saved) return;
    if (navigator.sendBeacon(form.getAttribute("action") || location.href, autosavePayload())) {
      saved = contents;
      hasDraft = true;
    }
  });

  window.addEventListener("pageshow", () => {
    submitting = false;
  });
  form.addEventListener("input", scheduleSave);
  form.addEventListener("submit", (event) => {
    window.clearTimeout(timer);
    submitting = true;
    if (!inFlight) return;
    event.preventDefault();
    if (waitingToSubmit) return;
    waitingToSubmit = true;
    inFlight.then(() => {
      waitingToSubmit = false;
      form.requestSubmit(event.submitter || undefined);
    });
  });
})();
