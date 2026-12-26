// Mobile menu: below 900 px the nav links collapse behind a "Menu" button (disclosure
// pattern). Without this script the links simply wrap onto a second row.

const nav = document.querySelector("[data-nav]");
const toggle = nav?.querySelector("[data-nav-toggle]");
const links = nav?.querySelector("[data-nav-links]");

if (nav && toggle && links) {
  const compact = window.matchMedia("(max-width: 899px)");

  const setOpen = (open, { focusToggle = false } = {}) => {
    toggle.setAttribute("aria-expanded", String(open));
    nav.classList.toggle("nav--open", open);
    if (!open && focusToggle) toggle.focus();
  };

  nav.classList.add("nav--enhanced");
  toggle.hidden = false;

  toggle.addEventListener("click", () => setOpen(toggle.getAttribute("aria-expanded") !== "true"));

  nav.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && nav.classList.contains("nav--open")) {
      setOpen(false, { focusToggle: true });
    }
  });

  document.addEventListener("click", (event) => {
    if (nav.classList.contains("nav--open") && !nav.contains(event.target)) setOpen(false);
  });

  // Leaving the compact layout closes the menu so it can't reappear half-open.
  compact.addEventListener("change", () => setOpen(false));
}
