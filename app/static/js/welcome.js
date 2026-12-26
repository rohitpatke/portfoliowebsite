// Welcome dialog: opens on the homepage the first time a browser visits, never again.
// Deep links (/#contact) skip it: that visitor already knows where they're going.
// Its form hands a pasted job description to /resume/ through sessionStorage.

import { MIN_JD_LENGTH, SAMPLE_JD, saveJD } from "./lib/jd-store.js";

const SEEN_KEY = "welcome:seen";

function seen() {
  try {
    return localStorage.getItem(SEEN_KEY) === "1";
  } catch {
    return true; // storage blocked: we can't remember, so don't risk showing it every visit
  }
}

function markSeen() {
  try {
    localStorage.setItem(SEEN_KEY, "1");
  } catch {
    /* storage disabled */
  }
}

function initPeekForm(form, dialog) {
  const input = form.querySelector("textarea");
  const error = form.querySelector("[data-peek-error]");

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const text = input.value.trim();
    if (text.length < MIN_JD_LENGTH) {
      error.textContent = `Please paste at least ${MIN_JD_LENGTH} characters of the job description (you have ${text.length}).`;
      input.setAttribute("aria-invalid", "true");
      input.focus();
      return;
    }
    const mode = event.submitter?.value === "elaborate" ? "elaborate" : "one-page";
    const url = new URL(form.action, window.location.href);
    url.searchParams.set("mode", mode);
    // No sessionStorage: the fragment stays in the browser and never reaches the server.
    if (!saveJD(text)) url.hash = `jd=${encodeURIComponent(text)}`;
    dialog.close(); // leave the top layer before the page transition
    window.location.assign(url);
  });

  input.addEventListener("input", () => {
    if (error.textContent && input.value.trim().length >= MIN_JD_LENGTH) {
      error.textContent = "";
      input.removeAttribute("aria-invalid");
    }
  });

  form.querySelector("[data-peek-sample]")?.addEventListener("click", () => {
    input.value = SAMPLE_JD;
    input.dispatchEvent(new Event("input"));
    input.focus();
  });
}

function initWelcome() {
  const dialog = document.querySelector("[data-welcome]");
  if (!dialog || typeof dialog.showModal !== "function") return;

  const close = () => dialog.close();
  dialog.querySelectorAll("[data-welcome-close]").forEach((button) => button.addEventListener("click", close));
  // A click on the backdrop lands on the <dialog> element itself.
  dialog.addEventListener("click", (event) => {
    if (event.target === dialog) close();
  });
  // No focus juggling on close: the dialog sits first in <body> (base.html), so the next Tab
  // after closing reaches the skip link at the top of the page.

  initPeekForm(dialog.querySelector("[data-peek-form]"), dialog);

  if (!seen() && !window.location.hash) openWhenVisible(dialog);
}

// Open only once the page is on screen and has painted: a modal makes everything behind it
// inert, so it must never open into a background tab or before the page can be seen.
function openWhenVisible(dialog) {
  const open = () => {
    if (dialog.open || seen()) return;
    markSeen(); // first visit only, even if they leave without closing it
    dialog.showModal();
  };
  const afterPaint = () => requestAnimationFrame(() => requestAnimationFrame(open));

  if (document.visibilityState === "visible") {
    afterPaint();
    return;
  }
  const onVisible = () => {
    if (document.visibilityState !== "visible") return;
    document.removeEventListener("visibilitychange", onVisible);
    afterPaint();
  };
  document.addEventListener("visibilitychange", onVisible);
}

initWelcome();
