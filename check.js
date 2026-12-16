(function () {
  "use strict";
  /* "Is yours on the list?" A small version of the app's rules, over the list in check-data.js.
     It never says an ingredient is fine: no match here only means no match in this demo. */
  const { items, words, kind } = window.DIET_DATA;
  const $ = (s) => document.querySelector(s);
  const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };
  const track = (name, data) => window.dispatchEvent(new CustomEvent("kyttos", { detail: { name, ...data } }));
  const byID = Object.fromEntries(items.map((i) => [i.id, i]));
  const label = (i) => i.short ?? i.name;
  const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
  const norm = (s) => s.toLowerCase().normalize("NFC").replace(/[’‘]/g, "'").replace(/[^\p{L}\p{N}'-]+/gu, " ").trim();

  const TABS = [["allergen", "Allergies"], ["condition", "Conditions"], ["diet", "Diets"], ["avoid", "Avoiding"], ["pattern", "Limits and life stages"]];
  const FEW = 12;
  /* On a condition page the item is fixed and there is no list to tick. */
  const root = $("#check"), base = root.dataset.base ?? "", fixed = root.dataset.item, own = "own" in root.dataset;
  let tab = "allergen", all = false;
  const asked = (new URLSearchParams(location.search).get("pick") ?? "").split(",");
  /* Links from posts and ads use the same short names as ?for= */
  const ALIAS = { nuts: ["peanuts", "tree_nuts"], sugar: ["low_sugar"], salt: ["low_sodium"] };
  const start = asked.flatMap((a) => ALIAS[a] ?? a).filter((a) => byID[a]);
  const picked = new Set(fixed ? [fixed] : start.length ? start : ["milk", "ibs"]);

  /* ---------- Ingredients ---------- */
  const names = new Map();
  for (const w of words) for (const n of [w.n, ...w.a]) names.set(norm(n), { w, n });
  const longest = [...names.keys()].sort((a, b) => b.length - a.length);
  const look = (text) => {
    const t = norm(text);
    if (!t) return null;
    if (/,|;/.test(text.trim().replace(/[,;]$/, ""))) return { many: true };
    if (names.has(t)) return names.get(t);
    if (/(^| |-)(free|vegan|non-dairy|dairy-free|plant-based|imitation|no|without)( |-|$)/.test(t)) return { claim: true };
    const s = t.replace(/s$/, "");
    if (names.has(s)) return names.get(s);
    const hit = longest.find((k) => k.length > 2 && ` ${t} `.includes(` ${k} `));
    return hit ? { ...names.get(hit), part: names.get(hit).n } : null;
  };

  /* ---------- The rule for one pick ---------- */
  const LIMIT = { sugar: "adds sugar", sodium: "adds salt", satfat: "adds saturated fat" };
  const WITH = { ibs: "IBS", lactose: "lactose intolerance", histamine: "histamine intolerance", migraine: "migraine", fodmap: "FODMAP sensitivity", fructose: "fructose malabsorption", sibo: "SIBO" };
  const what = (f) => kind[f] === "insects" ? "It’s made from insects." : /^(a|an) /.test(kind[f]) ? `It’s ${kind[f]}.` : `It contains ${kind[f]}.`;
  const judge = (item, w) => {
    if (w.m[item.id]) return { level: "heads", why: w.m[item.id] };
    const f = item.watch.find((x) => w.f.includes(x));
    if (!f) return item.whole ? { level: "whole", why: "One word can’t answer this. The app reads the whole label." } : { level: "none", why: "Not a match in this demo." };
    if (f === "carb") return { level: "heads", why: "It adds starch. Check the carbohydrate line on the pack.", f };
    if (LIMIT[f] && item.id !== "paleo") return { level: "heads", why: `It ${LIMIT[f]}. The app checks how much is in 100 g.`, f };
    if (item.rule === "life" && f === "caffeine") return { level: "heads", why: "It adds caffeine. The app checks how much.", f };
    if (WITH[item.id]) return { level: "heads", why: `It contains ${kind[f]}, which many people with ${WITH[item.id]} watch for.`, f };
    if (["nightshades", "polyols"].includes(item.id)) return { level: "heads", why: what(f), f };
    return { level: "skip", why: what(f), f };
  };
  const RANK = { skip: 4, heads: 3, whole: 2, none: 1 };
  const BADGE = {
    skip: ["Skip this", "bad", '<svg viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" d="M6.2 1h7.6L19 6.2v7.6L13.8 19H6.2L1 13.8V6.2z"/><path d="m7 7 6 6m0-6-6 6" stroke="#fff" stroke-width="2" stroke-linecap="round"/></svg>'],
    heads: ["Heads-up", "warn", '<svg viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" d="M8.5 2.2a1.7 1.7 0 0 1 3 0l7.2 13.2a1.7 1.7 0 0 1-1.5 2.6H2.8a1.7 1.7 0 0 1-1.5-2.6z"/><path d="M10 7v4.5m0 3v.1" stroke="#fff" stroke-width="2" stroke-linecap="round"/></svg>'],
    whole: ["Needs the full label", "calm", ""],
    none: ["No match here", "calm", ""],
  };
  const badge = (level) => { const b = el("span", `bdg ${BADGE[level][1]}`); b.innerHTML = BADGE[level][2]; b.append(BADGE[level][0]); return b; };
  const icon = (i) => { if (!i.icon) return el("span", "noicon"); const m = new Image(28, 28); m.src = `${base}media/icons/${i.id}.svg`; m.alt = ""; return m; };

  /* ---------- The sheet, laid out like the app's ingredient page ---------- */
  const sheet = $("#sheet"), word = $("#word"), hints = $("#hints");
  const plain = (title, text) => { sheet.append(el("h3", "name", title), el("p", "kind", text)); say(`${title} ${text}`); };
  let sayTimer;
  const say = (t) => { clearTimeout(sayTimer); sayTimer = setTimeout(() => { $("#said").textContent = t; }, 500); };
  /* Conditions with no proven triggers: show the word as one the reader added. */
  const mineOnly = (typed, hit) => {
    const shown = cap(typed);
    sheet.classList.add("warn");
    sheet.append(badge("heads"), el("h3", "name", shown));
    if (hit?.w.t) sheet.append(el("h4", "", "What it is"), el("p", "card", hit.w.t));
    const li = el("li", "card"), head = el("div", "head2"), ul = el("ul", "mine");
    head.append(el("b", "", "Your own word"), badge("heads"));
    li.append(head, el("p", "", "You asked us to watch for this."));
    ul.append(li);
    sheet.append(el("h4", "", "For you"), ul);
    const also = hit && !hit.part ? [hit.w.n, ...hit.w.a].filter((n) => norm(n) !== norm(typed)).slice(0, 6) : [];
    if (also.length) { const box = el("div", "also"); for (const n of also) box.append(el("span", "", cap(n))); sheet.append(el("h4", "", "Also watching for"), box); }
    say(`${shown}. Heads-up. You asked us to watch for this.`);
  };
  const draw = () => {
    const typed = word.value.trim(), hit = look(typed), mine = [...picked].map((id) => byID[id]);
    sheet.className = "sheet";
    sheet.replaceChildren(el("span", "grab"), el("span", "done", "Done"));
    sheet.scrollTop = 0;
    if (!typed) return plain("Type an ingredient", "Any word from the back of a pack. Or tap one of the suggestions.");
    if (hit?.many) return plain("One at a time here", "The app reads the whole list in one photo. Here, type a single ingredient.");
    if (hit?.claim) return plain("That’s a claim", "Words like “free” and “vegan” come from the front of the pack. Type an ingredient from the list on the back.");
    if (own && !hit?.claim && !hit?.many) return mineOnly(typed, hit);
    if (!hit) return plain(cap(typed), "This word isn’t in our small demo. The app looks it up in 32,730 names. If it still can’t tell, it says “Check the label”. It won’t guess.");
    const { w } = hit, shown = cap(!names.has(norm(typed)) ? hit.n : norm(typed) === norm(hit.w.n) ? hit.w.n : typed);
    if (!mine.length) return plain(shown, "Tick an allergy, condition or diet to see what it means for you.");

    const only = hit.part ? `We only know “${hit.part}” here. The rest of the name isn’t in this demo.` : null;
    const res = mine.map((i) => { const r = judge(i, w); return { i, ...r, why: r.level === "none" && only ? only : r.why }; }).sort((a, b) => RANK[b.level] - RANK[a.level]), top = res[0];
    sheet.classList.add(BADGE[top.level][1]);
    sheet.append(badge(top.level), el("h3", "name", shown));
    const counts = [...new Set(w.f.map((f) => kind[f]))].slice(0, 3);
    if (norm(shown) !== norm(w.n)) sheet.append(el("p", "kind", `Same family as ${w.n.toLowerCase()}`));
    sheet.append(el("h4", "", "What it is"), el("p", "card", w.t || `On a label, this counts as ${counts.join(", ").replace(/, ([^,]+)$/, " and $1")}.`), el("h4", "", "For you"));
    const ul = el("ul", "mine");
    for (const r of res) {
      const li = el("li", "card"), head = el("div", "head2");
      head.append(icon(r.i), el("b", "", label(r.i)), badge(r.level));
      li.append(head, el("p", "", r.why));
      ul.append(li);
    }
    sheet.append(ul);
    const f = top.level === "skip" || top.level === "heads" ? top.f : null;
    const also = f ? words.filter((x) => x !== w && x.f.includes(f)).slice(0, 8) : [];
    if (also.length > 2) {
      const box = el("div", "also");
      for (const x of also) box.append(el("span", "", x.n));
      sheet.append(el("h4", "", "Other words to watch for"), box);
    }
    const g = !fixed && res.find((r) => r.i.guide)?.i;
    if (g) { const a = el("a", "toguide", `Label guide: ${label(g)}`); a.href = `guides/${g.guide}.html`; sheet.append(a); }
    say(`${shown}. ${res.map((r) => `${label(r.i)}: ${BADGE[r.level][0]}. ${r.why}`).join(" ")}`);
  };

  /* Suggestions: while typing, names that match. Otherwise, words that matter for the picks, least obvious first. */
  const suggest = () => {
    const t = norm(word.value), exact = names.has(t);
    let list;
    if (t && !exact) {
      const seen = new Set();
      list = [...names.entries()].filter(([k]) => k.startsWith(t) || (t.length > 2 && k.includes(` ${t}`)) || (t.length > 2 && k.includes(t)))
        .sort(([a], [b]) => b.startsWith(t) - a.startsWith(t) || a.length - b.length).filter(([, v]) => !seen.has(v.w) && seen.add(v.w)).map(([, v]) => v.n);
    } else {
      const lists = fixed ? [[...document.querySelectorAll(".lookfor [data-word]")].map((a) => a.dataset.word)] : [...picked].map((id) => words.filter((w) => ["skip", "heads"].includes(judge(byID[id], w).level)).map((w) => w.n));
      list = [];
      for (let k = 0; k < 6; k++) for (const l of lists) if (l[k] && !list.includes(l[k])) list.push(l[k]);
      if (!list.length) list = ["Whey powder", "Malt extract", "E471", "Carmine", "Inulin"];
      list = list.filter((n) => norm(n) !== t);
    }
    hints.replaceChildren(...list.slice(0, 5).map((n) => {
      const b = el("button", "", n.toLowerCase().replace(/^e(\d)/, "E$1").replace(/^(bha|bht)$/, (m) => m.toUpperCase()));
      b.type = "button";
      b.addEventListener("click", () => { word.value = b.textContent; update(); word.focus({ preventScroll: true }); track("check", { word: n }); });
      return b;
    }));
  };
  const update = () => { draw(); suggest(); };
  word.addEventListener("input", update);
  /* On a small screen the phone sits below the form, so bring it into view. */
  const toPhone = () => {
    if (!matchMedia("(max-width: 820px)").matches) return false;
    $(".live").scrollIntoView({ block: "center", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    return true;
  };
  $("#try").addEventListener("submit", (e) => {
    e.preventDefault(); update(); track("check", {});
    if (toPhone()) word.blur();
  });

  for (const a of document.querySelectorAll(".lookfor [data-word]")) a.addEventListener("click", (e) => { word.value = a.dataset.word; update(); if (toPhone()) e.preventDefault(); track("check", { word: a.dataset.word }); });

  window.dietCheck = (id, text) => { const h = look(text); return h?.w ? judge(byID[id], h.w).level : h ? Object.keys(h)[0] : null; };   /* for tests */
  if (fixed) { update(); return; }

  /* ---------- The list ---------- */
  const find = $("#find"), chips = $("#chips"), tabs = $("#tabs"), more = $("#showAll");
  for (const [id, name] of TABS) {
    const b = el("button", "", name);
    b.type = "button"; b.dataset.tab = id;
    b.append(el("span", "", String(items.filter((i) => i.cat === id).length)));
    b.addEventListener("click", () => { tab = id; all = false; find.value = ""; list(); });
    tabs.append(b);
  }
  const list = () => {
    const q = norm(find.value);
    const found = q ? items.filter((i) => [i.name, i.short ?? "", ...(i.terms ?? [])].some((n) => ` ${norm(n)}`.includes(` ${q}`))) : items.filter((i) => i.cat === tab);
    for (const b of tabs.children) b.setAttribute("aria-pressed", String(!q && b.dataset.tab === tab));
    const some = q || all ? found : found.slice(0, FEW);
    /* Keep ticked ones in view, whichever list is open. */
    const rest = q ? [] : [...picked].map((id) => byID[id]).filter((i) => !some.includes(i));
    chips.replaceChildren(...[...rest, ...some].map((i) => {
      const l = el("label"), box = el("input"), s = el("span");
      box.type = "checkbox"; box.checked = picked.has(i.id); box.value = i.id;
      s.append(icon(i), label(i));
      l.append(box, s);
      return l;
    }));
    if (q && !found.length) chips.append(el("p", "empty", `“${find.value.trim()}” isn’t on our list yet.`));
    more.hidden = Boolean(q) || found.length <= FEW;
    more.textContent = all ? "Show fewer" : `Show all ${found.length}`;
    more.setAttribute("aria-expanded", String(all));
  };
  chips.addEventListener("change", (e) => {
    const id = e.target.value;
    if (e.target.checked) picked.add(id); else picked.delete(id);
    track("pick", { id, on: e.target.checked });
    update();
  });
  find.addEventListener("input", list);
  more.addEventListener("click", () => { all = !all; list(); });
  for (const a of document.querySelectorAll("[data-pick]")) a.addEventListener("click", () => {
    picked.clear();
    for (const id of a.dataset.pick.split(",")) picked.add(id);
    tab = byID[a.dataset.pick.split(",")[0]].cat; all = false; find.value = "";
    list();
    word.value = a.dataset.word;
    update(); track("strip", { id: a.dataset.pick });
  });
  if (start.length) {
    tab = byID[start[0]].cat;
    word.value = (words.find((w) => ["skip", "heads"].includes(judge(byID[start[0]], w).level))?.n ?? "Whey powder").toLowerCase();
  }
  /* Links from posts land here. The list above is drawn by script, so go there once it has its real height. */
  if (location.hash === "#check") addEventListener("load", () => requestAnimationFrame(() => $("#check").scrollIntoView({ behavior: "instant" })));
  $("#demoCount").textContent = words.length;
  list(); update();
})();
