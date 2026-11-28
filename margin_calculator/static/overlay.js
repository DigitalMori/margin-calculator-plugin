// Floating margin calculator: opens and closes the chat-like panel of templates/overlay.jinja2.
(function () {
  "use strict";

  function init() {
    const panel = document.getElementById("mcwPanel");
    const toggle = document.getElementById("mcwToggle");
    if (!panel || !toggle || toggle.dataset.mcwReady) return;
    toggle.dataset.mcwReady = "1";
    const icon = toggle.querySelector("[data-mcw-icon]");
    const STORAGE_KEY = "zenshop_mcw_open";

    function setOpen(open, focus) {
      panel.hidden = !open;
      panel.classList.toggle("hidden", !open);
      panel.classList.toggle("flex", open);
      toggle.setAttribute("aria-expanded", String(open));
      icon.className = (open ? "ti ti-x" : "ti ti-calculator") + " text-2xl";
      try { sessionStorage.setItem(STORAGE_KEY, open ? "1" : "0"); } catch (e) { /* storage unavailable */ }
      if (open && focus) document.getElementById("mcwListPrice")?.focus();
      if (!open && focus) toggle.focus();
    }

    toggle.addEventListener("click", () => setOpen(panel.hidden, true));
    document.getElementById("mcwClose").addEventListener("click", () => setOpen(false, true));
    panel.addEventListener("keydown", (e) => { if (e.key === "Escape") { e.stopPropagation(); setOpen(false, true); } });

    // Stay open while moving between backoffice pages in the same tab.
    let remembered = false;
    try { remembered = sessionStorage.getItem(STORAGE_KEY) === "1"; } catch (e) { /* storage unavailable */ }
    if (remembered) setOpen(true, false);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
