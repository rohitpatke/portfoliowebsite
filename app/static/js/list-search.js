// Project list filter: narrows the cards on /academic/ and /professional/ by any word in
// their title, summary, skills, organization, venue or year. The query lives in ?q= so a
// filtered view can be shared.

const box = document.querySelector("[data-list-search]");
const grid = document.querySelector("[data-list-grid]");

if (box && grid) {
  const input = box.querySelector("input");
  const status = box.querySelector("[data-list-search-status]");
  const empty = document.querySelector("[data-list-empty]");
  const cards = [...grid.querySelectorAll("[data-search]")];
  const total = cards.length;

  const apply = (query) => {
    const words = query.toLowerCase().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const card of cards) {
      const match = words.every((word) => card.dataset.search.includes(word));
      card.hidden = !match;
      if (match) shown += 1;
    }
    status.textContent = words.length
      ? `Showing ${shown} of ${total} projects.`
      : `Showing all ${total} projects.`;
    if (empty) empty.hidden = shown > 0;
    const url = new URL(window.location.href);
    if (words.length) url.searchParams.set("q", query.trim());
    else url.searchParams.delete("q");
    history.replaceState(null, "", url);
  };

  input.value = new URLSearchParams(window.location.search).get("q") || "";
  input.addEventListener("input", () => apply(input.value));
  box.hidden = false;
  if (input.value) apply(input.value);
}
