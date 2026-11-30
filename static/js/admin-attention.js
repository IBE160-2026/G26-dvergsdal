/* Replace the acted-on row and keep other undo buttons until navigation. */
const attentionPanel = document.getElementById("attention");

attentionPanel?.addEventListener("submit", async (event) => {
  const form = event.target;
  const row = form.closest("[data-attention-key]");
  const button = event.submitter;
  if (!row || !button || typeof window.fetch !== "function") return;
  event.preventDefault();
  button.disabled = true;

  try {
    const response = await fetch(form.action, {
      method: "POST",
      headers: { "X-Attention-Fragment": "1" },
      body: new FormData(form),
    });
    if (response.redirected) {
      window.location.assign(response.url);
      return;
    }
    if (!response.ok) throw new Error("Attention request failed");
    const documentFragment = new DOMParser().parseFromString(await response.text(), "text/html");
    const panel = documentFragment.getElementById("attention");
    const replacement = Array.from(panel.querySelectorAll("[data-attention-key]")).find(
      (candidate) => candidate.dataset.attentionKey === row.dataset.attentionKey,
    );
    if (!replacement) {
      window.location.reload();
      return;
    }
    row.replaceWith(replacement);
    attentionPanel.querySelector("h2").textContent = panel.querySelector("h2").textContent;
    attentionPanel.querySelector(".attention-links").replaceWith(panel.querySelector(".attention-links"));
    replacement.querySelector("button")?.focus();
  } catch {
    button.disabled = false;
    button.focus();
    let error = attentionPanel.querySelector("[role=alert]");
    if (!error) {
      error = document.createElement("p");
      error.setAttribute("role", "alert");
      attentionPanel.append(error);
    }
    error.textContent = "Kunne ikke oppdatere oppfølgingen. Prøv igjen.";
  }
});
