// Shared skill matching: one pattern per skill that matches any of its terms as a whole word
// or phrase ("ml" must not match "html").

export function escapeRegExp(text) {
  return text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

export function termsPattern(terms) {
  return new RegExp(`(^|[^a-z0-9])(${terms.map(escapeRegExp).join("|")})($|[^a-z0-9])`);
}

// Lowercase, single-spaced text for matching against termsPattern().
export function normalize(text) {
  return text.toLowerCase().replace(/\s+/g, " ");
}
