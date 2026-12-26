// Text-based PDF of the resume model (selectable, ATS-readable, with clickable project
// links), drawn with jsPDF. jsPDF loads from the CDN on first use, so other pages never pay
// for it.

import { formatRange } from "./resume-match.js";

const JSPDF_URL = "https://cdn.jsdelivr.net/npm/jspdf@4.2.1/+esm";

let jsPDFPromise;
export function loadJsPDF() {
  jsPDFPromise ??= import(JSPDF_URL).then((module) => module.jsPDF);
  return jsPDFPromise;
}

// US Letter in points, with the site's ink and professional-track colours.
const PAGE = { width: 612, height: 792, marginX: 46, top: 42, bottom: 40 };
const WIDTH = PAGE.width - 2 * PAGE.marginX;
const INK = [24, 24, 27];
const MUTED = [82, 82, 91];
const ACCENT = [15, 118, 110];
const LINE = [212, 212, 216];

// The built-in Helvetica only covers WinAnsi; map the few other characters used in content.
const REPLACEMENTS = { "₹": "INR ", "₂": "2", "₃": "3", "ρ": "rho", "→": "->", "≈": "~", "≥": ">=", "≤": "<=", "−": "-", "✓": "" };
const WINANSI_EXTRA = new Set("€‚ƒ„…†‡ˆ‰Š‹ŒŽ‘’“”•–—˜™š›œžŸ");

export function pdfText(text) {
  return [...String(text ?? "")]
    .map((ch) => REPLACEMENTS[ch] ?? (ch.charCodeAt(0) <= 0xff || WINANSI_EXTRA.has(ch) ? ch : ""))
    .join("");
}

function absolute(url) {
  return new URL(url, window.location.href).href;
}

class Writer {
  constructor(jsPDF) {
    this.doc = new jsPDF({ unit: "pt", format: "letter", compress: true });
    this.y = PAGE.top;
  }

  font(style, size, color = INK) {
    this.doc.setFont("helvetica", style);
    this.doc.setFontSize(size);
    this.doc.setTextColor(...color);
  }

  ensure(height) {
    if (this.y + height > PAGE.height - PAGE.bottom) {
      this.doc.addPage();
      this.y = PAGE.top;
    }
  }

  lines(text, width) {
    return this.doc.splitTextToSize(pdfText(text), width);
  }

  heading(title) {
    this.ensure(30);
    this.y += 7;
    this.font("bold", 9.5, ACCENT);
    this.doc.text(title.toUpperCase(), PAGE.marginX, this.y, { charSpace: 0.8 });
    this.y += 4;
    this.doc.setDrawColor(...LINE);
    this.doc.setLineWidth(0.6);
    this.doc.line(PAGE.marginX, this.y, PAGE.marginX + WIDTH, this.y);
    this.y += 11;
  }

  // Left text (optionally a link) with a right-aligned date on the first line.
  row({ left, leftStyle = "bold", size = 10, color = INK, after, date, url }) {
    this.font("normal", 9, MUTED);
    const dateWidth = date ? this.doc.getTextWidth(pdfText(date)) + 10 : 0;
    this.font(leftStyle, size, color);
    const wrapped = this.lines(left, WIDTH - dateWidth);
    const lineHeight = size * 1.25;
    this.ensure(wrapped.length * lineHeight + 14);
    wrapped.forEach((line, index) => {
      this.font(leftStyle, size, color);
      const y = this.y + index * lineHeight;
      this.doc.text(line, PAGE.marginX, y);
      if (url) {
        const width = this.doc.getTextWidth(line);
        this.doc.link(PAGE.marginX, y - size, width, size * 1.2, { url: absolute(url) });
      }
    });
    const lastWidth = this.doc.getTextWidth(wrapped.at(-1));
    if (date) {
      this.font("normal", 9, MUTED);
      this.doc.text(pdfText(date), PAGE.marginX + WIDTH, this.y, { align: "right" });
    }
    this.y += (wrapped.length - 1) * lineHeight;
    if (after) {
      this.font("normal", 9, MUTED);
      const room = WIDTH - dateWidth - lastWidth - 8;
      const text = pdfText(after);
      if (wrapped.length === 1 && this.doc.getTextWidth(text) <= room) {
        this.doc.text(text, PAGE.marginX + lastWidth + 8, this.y);
      } else {
        this.y += 11;
        for (const line of this.lines(after, WIDTH)) {
          this.doc.text(line, PAGE.marginX, this.y);
          this.y += 11;
        }
        this.y -= 11;
      }
    }
    this.y += lineHeight;
  }

  paragraph(text, { size = 9.5, color = INK, gap = 4 } = {}) {
    this.font("normal", size, color);
    const lineHeight = size * 1.32;
    for (const line of this.lines(text, WIDTH)) {
      this.ensure(lineHeight);
      this.doc.text(line, PAGE.marginX, this.y);
      this.y += lineHeight;
    }
    this.y += gap;
  }

  bullets(items) {
    const size = 9;
    const lineHeight = size * 1.3;
    const indent = 11;
    for (const item of items) {
      this.font("normal", size);
      const wrapped = this.lines(item, WIDTH - indent);
      this.ensure(Math.min(wrapped.length, 2) * lineHeight);
      this.doc.text("•", PAGE.marginX + 2, this.y);
      for (const line of wrapped) {
        this.ensure(lineHeight);
        this.font("normal", size);
        this.doc.text(line, PAGE.marginX + indent, this.y);
        this.y += lineHeight;
      }
      this.y += 1;
    }
    this.y += 2.5;
  }

  // "a · b · c" where each part may be a link.
  inlineLinks(parts, size = 9) {
    let x = PAGE.marginX;
    parts.forEach(({ text, url }, index) => {
      if (index > 0) {
        this.font("normal", size, MUTED);
        this.doc.text("·", x + 4, this.y);
        x += 14;
      }
      this.font("normal", size, url ? ACCENT : MUTED);
      const label = pdfText(text);
      this.doc.text(label, x, this.y);
      const width = this.doc.getTextWidth(label);
      if (url) this.doc.link(x, this.y - size, width, size * 1.2, { url });
      x += width;
    });
    this.y += size * 1.4;
  }
}

// A project's role, unless it only repeats the organization's title.
export function projectRole(item, group) {
  const role = item.role?.replace(/\s*\(.*\)\s*$/, "") || "";
  return role && role !== group.position ? role : "";
}

function projectEntry(writer, item, subtitle) {
  writer.row({
    left: item.title,
    size: 9.75,
    color: ACCENT,
    url: item.url,
    after: subtitle,
    date: formatRange(item.start, item.end),
  });
  writer.y += 1;
  writer.bullets(item.bullets);
}

export function drawResume(jsPDF, model, site) {
  const writer = new Writer(jsPDF);
  const { doc } = writer;

  writer.font("bold", 20);
  doc.text(pdfText(site.name), PAGE.marginX, writer.y + 6);
  writer.y += 24;
  writer.font("normal", 10.5, MUTED);
  doc.text(pdfText(site.tagline), PAGE.marginX, writer.y);
  writer.y += 15;
  const home = new URL(site.url || "/", window.location.href); // SITE_URL when configured
  writer.inlineLinks([
    { text: site.email, url: `mailto:${site.email}` },
    { text: site.linkedin.replace(/^https?:\/\/(www\.)?/, ""), url: site.linkedin },
    { text: `${home.host}${home.pathname}`.replace(/\/$/, ""), url: home.href },
  ]);

  if (model.summary) {
    writer.heading("Summary");
    writer.paragraph(model.summary);
  }

  if (model.experience.length) {
    writer.heading("Experience");
    for (const group of model.experience) {
      writer.ensure(48);
      writer.row({
        left: group.org,
        size: 10.5,
        after: group.position,
        date: formatRange(group.start, group.end),
      });
      writer.y += 2;
      for (const item of group.items) projectEntry(writer, item, projectRole(item, group));
    }
  }

  if (model.research.length) {
    writer.heading("Research & Projects");
    for (const item of model.research) projectEntry(writer, item, item.venue || item.org || "");
  }

  if (model.skills.length) {
    writer.heading("Skills");
    writer.paragraph(model.skills.map((s) => s.name).join("  ·  "), { size: 9.25 });
  }

  if (model.activities?.length) {
    writer.heading("Activities");
    for (const activity of model.activities) {
      writer.row({
        left: activity.title,
        size: 9.75,
        color: ACCENT,
        url: activity.url,
        after: [activity.category, activity.org].filter(Boolean).join(" · "),
        date: formatRange(activity.start, activity.end),
      });
      writer.y += 1;
      writer.bullets([activity.summary]);
    }
  }

  if (model.education.length) {
    writer.heading("Education");
    for (const entry of model.education) {
      writer.row({ left: entry.degree, size: 9.75, after: entry.school, date: String(entry.year) });
      writer.y += 2;
    }
  }

  const pages = doc.getNumberOfPages();
  if (pages > 1) {
    for (let page = 1; page <= pages; page += 1) {
      doc.setPage(page);
      writer.font("normal", 8, MUTED);
      doc.text(`${pdfText(site.name)} · Page ${page} of ${pages}`, PAGE.marginX + WIDTH, PAGE.height - 24, { align: "right" });
    }
  }

  doc.setProperties({
    title: `${site.name} resume – ${model.role}`,
    author: site.name,
    subject: `Resume tailored for ${model.role}`,
    keywords: model.skills.map((s) => s.name).join(", "),
  });
  return { doc, pages };
}
