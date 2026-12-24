/* Only attached to the editorial archive and articles. The homepage stays black. */
(() => {
  const storageKey = "nullmetric-opinions-theme";
  let current = "dark";
  try {
    if (localStorage.getItem(storageKey) === "light") current = "light";
  } catch {
    // The switch still works if storage is blocked.
  }
  function apply(theme) {
    current = theme;
    document.documentElement.dataset.editorialTheme = theme;
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.content = theme === "dark" ? "#141414" : "#f4f1eb";
  }
  apply(current);
  document.addEventListener("DOMContentLoaded", () => {
    const button = document.getElementById("theme-toggle");
    const label = document.getElementById("theme-label");
    if (!button || !label) return;
    function updateButton() {
      button.setAttribute("aria-pressed", String(current === "dark"));
      label.textContent = current === "dark" ? "Light" : "Dark";
      button.title = current === "dark" ? "Switch to light theme" : "Switch to dark theme";
    }
    updateButton();
    button.hidden = false;
    button.addEventListener("click", () => {
      apply(current === "dark" ? "light" : "dark");
      try { localStorage.setItem(storageKey, current); } catch {}
      updateButton();
    });
  });
})();
