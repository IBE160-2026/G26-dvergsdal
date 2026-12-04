"use strict";

/*
 * Gjester on a PC (DW-81, spec 8.5): return links and the after-save redirect end in
 * #husstand-<id>, which names the row in the phone list. At 60em and wider that list is
 * hidden and the table shows instead, so the browser has nothing to scroll to. Here the
 * matching table row (#husstand-tabell-<id>) is scrolled into view, marked like a
 * :target row and given focus, so the next Tab starts there. Without the script the
 * page opens at the top, as before.
 */
const mark = () => {
  const match = /^#husstand-(\d+)$/.exec(window.location.hash);
  if (!match) return;
  const listed = document.getElementById(`husstand-${match[1]}`);
  if (listed && listed.getClientRects().length > 0) return;
  const row = document.getElementById(`husstand-tabell-${match[1]}`);
  if (!row || row.getClientRects().length === 0) return;
  document.querySelector(".is-target")?.classList.remove("is-target");
  row.classList.add("is-target");
  row.tabIndex = -1;
  row.focus({ preventScroll: true });
  row.scrollIntoView({ block: "center" });
};

mark();
window.addEventListener("hashchange", mark);
