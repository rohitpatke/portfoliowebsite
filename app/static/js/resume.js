// /resume/: shows a resume straight away (resume.default_role in site.yaml), downloads it as a
// PDF, and can tailor it to a pasted job description. A JD saved in this tab is reused.
// Content is built with textContent only, never innerHTML.

import { MIN_JD_LENGTH, SAMPLE_JD, loadJD, saveJD } from "./lib/jd-store.js";
import { createMatcher, formatRange, trimOnce } from "./lib/resume-match.js";
import { drawResume, loadJsPDF, projectRole } from "./lib/resume-pdf.js";

function readJSON(id) {
  try {
    return JSON.parse(document.getElementById(id).textContent);
  } catch (error) {
    console.warn(`[resume] Could not read #${id}`, error);
    return null;
  }
}

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = text;
  return node;
}

function slug(text) {
  return text.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
}

// ---------- HTML rendering ----------

function renderHeader(site) {
  const header = element("header", "resume-doc__header");
  header.append(element("h2", "resume-doc__name", site.name), element("p", "resume-doc__tagline", site.tagline));
  const contact = element("ul", "resume-doc__contact");
  contact.setAttribute("role", "list");
  const links = [
    ["ti-mail", site.email, `mailto:${site.email}`],
    ["ti-brand-linkedin", "LinkedIn", site.linkedin],
    ["ti-world", siteHost(site), siteHome(site)],
  ];
  for (const [icon, label, href] of links) {
    const item = element("li");
    const link = element("a", null, label);
    link.href = href;
    const glyph = element("i", `ti ${icon}`);
    glyph.setAttribute("aria-hidden", "true");
    link.prepend(glyph);
    item.append(link);
    contact.append(item);
  }
  header.append(contact);
  return header;
}

// The public address (SITE_URL) when configured, else wherever the page is being served.
export function siteHome(site) {
  return site.url || new URL("/", window.location.href).href;
}

function siteHost(site) {
  const url = new URL(siteHome(site));
  return `${url.host}${url.pathname}`.replace(/\/$/, "");
}

function section(title) {
  const node = element("section", "resume-doc__section");
  const id = `resume-${slug(title)}`;
  node.setAttribute("aria-labelledby", id);
  const heading = element("h3", "resume-doc__heading", title);
  heading.id = id;
  node.append(heading);
  return node;
}

function headRow(className, { title, url, subtitle, dates }) {
  const row = element("div", `${className}__head`);
  const main = element("p", `${className}__main`);
  if (url) {
    const link = element("a", `${className}__title`, title);
    link.href = url;
    const arrow = element("i", "ti ti-arrow-up-right");
    arrow.setAttribute("aria-hidden", "true");
    link.append(arrow);
    main.append(link);
  } else {
    main.append(element("strong", `${className}__title`, title));
  }
  if (subtitle) main.append(element("span", `${className}__subtitle`, subtitle));
  row.append(main, element("p", `${className}__dates`, dates));
  return row;
}

function renderItem(item, subtitle) {
  const node = element("div", `resume-item track--${item.type}`);
  node.append(headRow("resume-item", { title: item.title, url: item.url, subtitle, dates: formatRange(item.start, item.end) }));
  const list = element("ul", "resume-item__bullets");
  for (const bullet of item.bullets) list.append(element("li", null, bullet));
  node.append(list);
  return node;
}

function renderResume(container, model, site) {
  const parts = [renderHeader(site)];

  if (model.summary) {
    const summary = section("Summary");
    summary.append(element("p", "resume-doc__summary", model.summary));
    parts.push(summary);
  }

  if (model.experience.length) {
    const experience = section("Experience");
    for (const group of model.experience) {
      const org = element("div", "resume-org");
      org.append(headRow("resume-org", { title: group.org, subtitle: group.position, dates: formatRange(group.start, group.end) }));
      for (const item of group.items) org.append(renderItem(item, projectRole(item, group)));
      experience.append(org);
    }
    parts.push(experience);
  }

  if (model.research.length) {
    const research = section("Research & Projects");
    for (const item of model.research) research.append(renderItem(item, item.venue || item.org));
    parts.push(research);
  }

  if (model.skills.length) {
    const skills = section("Skills");
    const list = element("ul", "tags");
    list.setAttribute("role", "list");
    for (const skill of model.skills) list.append(element("li", skill.matched ? "tag tag--match" : "tag", skill.name));
    skills.append(list);
    parts.push(skills);
  }

  if (model.activities.length) {
    const activities = section("Activities");
    for (const activity of model.activities) {
      const row = element("div", "resume-item track--neutral");
      row.append(
        headRow("resume-item", {
          title: activity.title,
          url: activity.url,
          subtitle: [activity.category, activity.org].filter(Boolean).join(" · "),
          dates: formatRange(activity.start, activity.end),
        }),
      );
      const list = element("ul", "resume-item__bullets");
      list.append(element("li", null, activity.summary));
      row.append(list);
      activities.append(row);
    }
    parts.push(activities);
  }

  if (model.education.length) {
    const education = section("Education");
    for (const entry of model.education) {
      const row = element("div", "resume-org resume-org--education");
      row.append(headRow("resume-org", { title: entry.degree, subtitle: entry.school, dates: String(entry.year) }));
      if (entry.note) row.append(element("p", "resume-org__note", entry.note));
      education.append(row);
    }
    parts.push(education);
  }

  container.replaceChildren(...parts);
}

// ---------- Page controller ----------

function initResumePage() {
  const page = document.querySelector("[data-resume-page]");
  const data = readJSON("resume-data");
  const site = readJSON("resume-site");
  if (!page || !data || !site) return;

  const matcher = createMatcher(data.projects, data.config || {}, data.activities || []);
  const ui = {
    status: document.querySelector("[data-resume-status]"),
    toolbar: page.querySelector("[data-resume-toolbar]"),
    roleSelect: page.querySelector("[data-resume-role]"),
    modeButtons: [...page.querySelectorAll("[data-resume-mode]")],
    jd: page.querySelector("[data-resume-jd]"),
    jdLabel: page.querySelector("[data-resume-jd-label]"),
    form: page.querySelector("[data-resume-form]"),
    input: page.querySelector("[data-resume-form] textarea"),
    error: page.querySelector("[data-resume-error]"),
    doc: page.querySelector("[data-resume-doc]"),
    actions: page.querySelector("[data-resume-actions]"),
    download: page.querySelector("[data-resume-download]"),
    downloadStatus: page.querySelector("[data-resume-download-status]"),
  };

  const params = new URLSearchParams(window.location.search);
  const hashJD = window.location.hash.startsWith("#jd=") ? decodeURIComponent(window.location.hash.slice(4)) : "";
  if (hashJD) history.replaceState(null, "", window.location.pathname + window.location.search);

  const defaultRole = data.config?.default_role || null;
  const state = {
    jd: hashJD || loadJD(),
    mode: params.get("mode") === "elaborate" ? "elaborate" : "one-page",
    role: params.get("role") || null, // null = detected from the JD, or the default role
    model: null,
    fitted: false,
  };

  for (const name of matcher.build("", {}).roles) ui.roleSelect.append(new Option(name, name));

  async function fitOnePage(model) {
    // Shrink until the PDF is one page, so the preview and the download always agree.
    try {
      const jsPDF = await loadJsPDF();
      for (let guard = 0; guard < 40 && drawResume(jsPDF, model, site).pages > 1; guard += 1) {
        if (!trimOnce(model)) break;
      }
      return true;
    } catch (error) {
      console.warn("[resume] PDF library unavailable", error);
      return false;
    }
  }

  async function render({ focusResult = false } = {}) {
    const tailored = state.jd.length >= MIN_JD_LENGTH;
    const model = matcher.build(tailored ? state.jd : "", {
      mode: state.mode,
      role: state.role || (tailored ? null : defaultRole),
    });
    const pdfReady = state.mode === "one-page" ? await fitOnePage(model) : true;
    state.model = model;

    ui.roleSelect.value = model.role;
    for (const button of ui.modeButtons) button.setAttribute("aria-pressed", String(button.dataset.resumeMode === state.mode));
    ui.jdLabel.textContent = tailored ? "Edit the job description" : "Tailor it to a job description";
    ui.jd.open = false;
    ui.status.textContent =
      (tailored
        ? `Tailored to your job description (${model.role} focus): ${model.projectCount} matching projects, `
        : `My ${model.role.toLowerCase()} resume: ${model.projectCount} projects, `) +
      (state.mode === "one-page" ? "fitted to one page." : "with the full detail.") +
      (tailored ? "" : " Paste a job description below to tailor it.");

    renderResume(ui.doc, model, site);
    for (const node of [ui.toolbar, ui.doc, ui.actions]) node.hidden = false;
    if (focusResult) {
      const heading = ui.doc.querySelector("h2");
      heading.tabIndex = -1;
      heading.focus({ preventScroll: true });
      ui.doc.scrollIntoView({ block: "start" });
    }
    if (!pdfReady) {
      ui.downloadStatus.textContent = "The PDF library didn't load, so this preview may run past one page. Print → Save as PDF still works.";
    }
  }

  ui.roleSelect.addEventListener("change", () => {
    state.role = ui.roleSelect.value;
    const url = new URL(window.location.href);
    url.searchParams.set("role", state.role);
    history.replaceState(null, "", url);
    render();
  });

  for (const button of ui.modeButtons) {
    button.addEventListener("click", () => {
      state.mode = button.dataset.resumeMode;
      const url = new URL(window.location.href);
      url.searchParams.set("mode", state.mode);
      history.replaceState(null, "", url);
      render();
    });
  }

  ui.form.addEventListener("submit", (event) => {
    event.preventDefault();
    const text = ui.input.value.trim();
    if (text.length < MIN_JD_LENGTH) {
      ui.error.textContent = `Please paste at least ${MIN_JD_LENGTH} characters of the job description (you have ${text.length}).`;
      ui.input.setAttribute("aria-invalid", "true");
      ui.input.focus();
      return;
    }
    ui.error.textContent = "";
    ui.input.removeAttribute("aria-invalid");
    state.jd = text;
    state.role = null;
    state.mode = event.submitter?.value === "elaborate" ? "elaborate" : "one-page";
    const url = new URL(window.location.href);
    url.searchParams.set("mode", state.mode);
    history.replaceState(null, "", url);
    saveJD(text);
    render({ focusResult: true });
  });

  page.querySelector("[data-resume-sample]").addEventListener("click", () => {
    ui.input.value = SAMPLE_JD;
    ui.input.focus();
  });

  ui.download.addEventListener("click", async () => {
    if (!state.model) return;
    ui.download.disabled = true;
    ui.downloadStatus.textContent = "Building your PDF…";
    try {
      const jsPDF = await loadJsPDF();
      const { doc } = drawResume(jsPDF, state.model, site);
      doc.save(`${slug(site.name)}-resume-${slug(state.model.role)}${state.mode === "elaborate" ? "-detailed" : ""}.pdf`);
      ui.downloadStatus.textContent = "Downloaded. Every project title in the PDF links to its case study.";
    } catch (error) {
      console.error("[resume]", error);
      ui.downloadStatus.textContent = "Couldn't build the PDF (the PDF library may be blocked). Use your browser's Print → Save as PDF instead.";
    } finally {
      ui.download.disabled = false;
    }
  });

  ui.input.value = state.jd;
  render();
}

initResumePage();
