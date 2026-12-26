// Quick Peek matching: pick the target role, rank projects and choose bullets for a pasted
// job description. Pure functions over the #resume-data JSON; no DOM here.
//
// Scoring, per project:
//   3 x skills whose terms appear in the JD (site.yaml `skill_aliases` included)
// + IDF-weighted overlap of JD words with the project's title, summary, skills and bullets
// + a bonus when the project has Notion bullets written for the detected role
// + a small bonus for professional work and for recency

import { normalize, termsPattern } from "./skills.js";

const STOPWORDS = new Set(
  `a about above across after again against all also am an and any are as at be because been
  before being below between both but by can could did do does doing down during each either
  etc few for from further get had has have having he her here hers him his how i if in into
  is it its itself just like may me more most must my no nor not now of off on once only or
  other our ours out over own per plus preferred required requirements responsibilities role
  same she should so some such than that the their theirs them then there these they this
  those through to too under until up us very via was we well were what when where which
  while who whom why will with within without would you your yours able ability strong
  experience experienced work working team teams join looking seeking including include using
  use new years year help across based etc candidate candidates position opportunity company`
    .split(/\s+/)
    .filter(Boolean),
);

const MODES = {
  "one-page": { professional: 5, research: 2, bullets: [3, 2, 2, 2, 2], researchBullets: 1, skills: 12 },
  elaborate: { total: 12, minimum: 10, bullets: [3], researchBullets: 2, skills: 18 },
};

function stem(word) {
  if (word.length > 4 && word.endsWith("ies")) return `${word.slice(0, -3)}y`;
  if (word.length > 3 && word.endsWith("s") && !word.endsWith("ss")) return word.slice(0, -1);
  return word;
}

export function tokens(text) {
  const words = normalize(text).match(/[a-z0-9][a-z0-9+#./-]*[a-z0-9+#]|[a-z0-9]/g) || [];
  return new Set(words.filter((w) => w.length > 2 && !STOPWORDS.has(w) && !/^\d+$/.test(w)).map(stem));
}

function projectText(project) {
  const bullets = Object.values(project.bullets || {}).flat();
  return [project.title, project.summary, project.role, project.org, ...project.skills.map((s) => s.name), ...bullets]
    .filter(Boolean)
    .join(" ");
}

export function createMatcher(projects, config, activities = []) {
  const roles = Object.entries(config.roles || {}).map(([name, terms]) => ({
    name,
    terms: terms.map((term, index) => ({
      pattern: termsPattern([String(term).toLowerCase()]),
      // The first term is the job title; multi-word terms are specific phrases.
      weight: index === 0 ? 6 : /\s/.test(term) ? 3 : 1,
    })),
  }));

  const prepared = projects.map((project) => ({
    ...project,
    skillPatterns: project.skills.map(({ name, terms }) => ({ name, pattern: termsPattern(terms) })),
    words: tokens(projectText(project)),
  }));

  const documentFrequency = new Map();
  for (const project of prepared) {
    for (const word of project.words) documentFrequency.set(word, (documentFrequency.get(word) || 0) + 1);
  }
  const idf = (word) => Math.log((prepared.length + 1) / ((documentFrequency.get(word) || 0) + 1));

  function rankRoles(jd) {
    const haystack = normalize(jd);
    const head = haystack.slice(0, 160); // the job title is usually in the first line
    return roles
      .map(({ name, terms }) => ({
        name,
        score: terms.reduce((sum, { pattern, weight }) => {
          if (!pattern.test(haystack)) return sum;
          return sum + weight * (pattern.test(head) ? 2 : 1);
        }, 0),
      }))
      .sort((a, b) => b.score - a.score); // stable: ties keep config order
  }

  function bulletsFor(project, roleOrder, limit, jdWords) {
    const role = roleOrder.find((name) => project.bullets?.[name]?.length);
    const pool = role ? project.bullets[role] : [project.summary];
    if (pool.length <= limit) return { role, bullets: pool };
    // Keep the bullets that overlap the JD most, in their original (Notion) order.
    const scored = pool.map((text, index) => {
      let overlap = 0;
      for (const word of tokens(text)) if (jdWords.has(word)) overlap += idf(word);
      return { text, index, overlap };
    });
    const keep = new Set(
      [...scored].sort((a, b) => b.overlap - a.overlap || a.index - b.index).slice(0, limit).map((b) => b.index),
    );
    return { role, bullets: scored.filter((b) => keep.has(b.index)).map((b) => b.text) };
  }

  function scoreProjects(jd, role) {
    const haystack = normalize(jd);
    const jdWords = tokens(jd);
    const newestYear = Math.max(...prepared.map((p) => Number(p.end.slice(0, 4))));
    return prepared
      .map((project) => {
        const matched = project.skillPatterns.filter((s) => s.pattern.test(haystack)).map((s) => s.name);
        let overlap = 0;
        for (const word of project.words) if (jdWords.has(word)) overlap += idf(word);
        const score =
          matched.length * 3 +
          overlap * 0.6 +
          (project.bullets?.[role]?.length ? 2 : 0) +
          (project.type === "professional" ? 1.5 : 0) +
          Math.max(0, 3 - (newestYear - Number(project.end.slice(0, 4)))) * 0.3;
        return { project, matched, overlap, score };
      })
      .sort((a, b) => b.score - a.score);
  }

  // Returns the resume model rendered by resume.js (HTML) and lib/resume-pdf.js (PDF).
  function build(jd, { mode = "one-page", role: roleOverride } = {}) {
    const settings = MODES[mode] || MODES["one-page"];
    const rankedRoles = rankRoles(jd);
    const role = roleOverride && roles.some((r) => r.name === roleOverride) ? roleOverride : rankedRoles[0]?.name;
    const roleOrder = [role, ...rankedRoles.map((r) => r.name).filter((name) => name !== role)];
    const ranked = scoreProjects(jd, role);
    const relevant = ranked.filter((r) => r.matched.length || r.overlap > 0);
    const jdWords = tokens(jd);

    let picked;
    if (mode === "elaborate") {
      const pool = relevant.length >= settings.minimum ? relevant : ranked;
      picked = pool.slice(0, settings.total);
    } else {
      const pool = relevant.length >= settings.professional ? relevant : ranked;
      const professional = pool.filter((r) => r.project.type === "professional").slice(0, settings.professional);
      // Research earns one of the scarce one-page slots only when it is a real match.
      const bar = (professional[0]?.score || 0) * 0.4;
      const research = pool.filter((r) => r.project.type === "academic" && r.score >= bar).slice(0, settings.research);
      picked = [...professional, ...research];
    }

    let professionalIndex = 0;
    const items = picked.map(({ project, matched, score }) => {
      const isProfessional = project.type === "professional";
      const limit = isProfessional
        ? (settings.bullets[professionalIndex++] ?? settings.bullets.at(-1))
        : settings.researchBullets;
      const { bullets } = bulletsFor(project, roleOrder, limit, jdWords);
      return { ...project, matched, score, bullets, skillPatterns: undefined, words: undefined };
    });

    return {
      mode,
      role,
      roles: roles.map((r) => r.name),
      experience: groupByOrg(items.filter((i) => i.type === "professional"), prepared, config),
      research: items.filter((i) => i.type === "academic"),
      skills: pickSkills(items, settings.skills),
      summary: config.summary || "",
      education: config.education || [],
      // Activities go on the elaborate resume only; one page is kept for the work.
      activities: mode === "elaborate" ? activities.slice(0, 4) : [],
      projectCount: items.length,
    };
  }

  return { build, rankRoles };
}

function groupByOrg(items, allProjects, config) {
  const groups = new Map();
  for (const item of items) {
    const org = item.org || "Independent";
    if (!groups.has(org)) {
      const tenure = allProjects.filter((p) => p.type === "professional" && (p.org || "Independent") === org);
      groups.set(org, {
        org,
        position: config.positions?.[org] || "",
        start: tenure.map((p) => p.start).sort()[0],
        end: tenure.map((p) => p.end).sort().at(-1),
        items: [],
      });
    }
    groups.get(org).items.push(item);
  }
  const byNewest = (a, b) => b.end.localeCompare(a.end) || b.start.localeCompare(a.start);
  for (const group of groups.values()) group.items.sort(byNewest);
  return [...groups.values()].sort(byNewest);
}

function pickSkills(items, limit) {
  const counts = new Map();
  const matched = new Set(items.flatMap((i) => i.matched));
  for (const item of items) for (const { name } of item.skills) counts.set(name, (counts.get(name) || 0) + 1);
  return [...counts.entries()]
    .sort((a, b) => Number(matched.has(b[0])) - Number(matched.has(a[0])) || b[1] - a[1])
    .slice(0, limit)
    .map(([name]) => ({ name, matched: matched.has(name) }));
}

// Trim a one-page model so it fits, one step per call, in this order: third bullets, extra
// research, second bullets beyond the top three projects, the weakest project (down to
// four), then any remaining second bullets. Returns false when nothing is left to trim.
export function trimOnce(model) {
  const professional = model.experience.flatMap((g) => g.items);
  const items = [...professional, ...model.research];
  const weakestFirst = (list) => [...list].sort((a, b) => a.score - b.score);
  const topThree = new Set(weakestFirst(professional).reverse().slice(0, 3));

  const steps = [
    () => weakestFirst(items).find((i) => i.bullets.length > 2),
    () => (model.research.length > 1 ? { drop: weakestFirst(model.research)[0] } : null),
    () => weakestFirst(professional).find((i) => i.bullets.length > 1 && !topThree.has(i)),
    () => (items.length > 4 ? { drop: weakestFirst(items)[0] } : null),
    () => weakestFirst(items).find((i) => i.bullets.length > 1),
  ];
  for (const step of steps) {
    const target = step();
    if (!target) continue;
    if (target.drop) {
      model.research = model.research.filter((i) => i !== target.drop);
      for (const group of model.experience) group.items = group.items.filter((i) => i !== target.drop);
      model.experience = model.experience.filter((g) => g.items.length);
      model.projectCount -= 1;
    } else {
      target.bullets = target.bullets.slice(0, -1);
    }
    return true;
  }
  return false;
}

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

function month(value) {
  const [year, m] = value.split("-");
  return `${MONTHS[Number(m) - 1]} ${year}`;
}

export function formatRange(start, end, now = new Date()) {
  const current = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}`;
  const last = end >= current ? "Present" : month(end);
  return start === end ? month(start) : `${month(start)} – ${last}`;
}
