(function () {
  "use strict";
  /* The App Store link lives in link.js. Until it's set, the buttons open a launch-day sign-up. */
  const SIGNUP_ENDPOINT = "";
  /* Real reviews only, with permission: { quote: "…", who: "Parent of a child with a nut allergy", face: "mom" }
     While this is empty the page shows marked placeholders. */
  const REVIEWS = [];

  const $ = (s) => document.querySelector(s);
  const $$ = (s) => [...document.querySelectorAll(s)];
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  /* One place to hook analytics up: window.addEventListener("kyttos", e => …) */
  const track = (name, data = {}) => window.dispatchEvent(new CustomEvent("kyttos", { detail: { name, ...data } }));

  /* ---------- The film: the real app, recorded ---------- */
  const film = $("#film"), pause = $("#pause");
  let stopped = calm.matches;
  const showState = () => {
    pause.classList.toggle("is-paused", film.paused);
    pause.setAttribute("aria-label", film.paused ? "Play the video" : "Pause the video");
  };
  film.addEventListener("play", showState);
  film.addEventListener("pause", showState);
  pause.addEventListener("click", () => {
    stopped = !film.paused;
    if (stopped) film.pause(); else film.play().catch(() => {});
  });
  new IntersectionObserver(([e]) => {
    if (e.isIntersecting && !stopped) film.play().catch(() => {}); else film.pause();
  }, { threshold: 0.2 }).observe(film);
  showState();

  /* ---------- Same box, different people. Every screen is the app's own answer; tint = their mascot's colour. ---------- */
  const CASES = [
    { id: "nuts", pick: "A child with a nut allergy", shot: "sam", tint: "#2d8cf0", tone: "bad", words: ["almond"], title: "Skip it for Sam.",
      text: "Almond flour is third on the list, so it’s a main ingredient. Tree nuts are a firm skip for him.",
      alt: "For Sam: Skip this one. It has almond flour (tree nut)." },
    { id: "celiac", pick: "Celiac disease", shot: "leo", tint: "#ff7f66", tone: "bad", words: ["malt"], title: "Skip it for Leo.",
      text: "Malt extract comes from barley, and barley has gluten. The word “gluten” isn’t printed anywhere on the box.",
      alt: "For Leo: Skip this one. It has malt extract (gluten)." },
    { id: "lactose", pick: "Lactose intolerance", shot: "ana", tint: "#2bb565", tone: "warn", words: ["whey"], title: "A heads-up for Ana.",
      text: "Whey comes from milk and can set off lactose intolerance. Ana can handle a little, so it’s a warning and not a ban.",
      alt: "For Ana: Take a closer look. Whey powder is a common lactose intolerance trigger." },
    { id: "vegan", pick: "A vegan diet", shot: "noor", tint: "#5b6cf0", tone: "bad", words: ["honey", "whey"], title: "Skip it for Noor.",
      text: "Oats, almonds, sunflower oil: it looks plant-based. But the honey and the whey both come from animals.",
      alt: "For Noor: Skip this one. It has honey. And 1 more." },
    { id: "sugar", pick: "Cutting sugar", shot: "me", tint: "#ffc81f", tone: "warn", words: ["sugar"], title: "A heads-up for you.",
      text: "It reads the nutrition table too. 24 g of sugar in every 100 g is high, even in a bar that sounds healthy.",
      alt: "For you: Take a closer look. 24 g sugar per 100 g (high)." },
    { id: "salt", pick: "Watching salt", shot: "mom", tint: "#ff8cc6", tone: "good", words: ["salt"], title: "Nothing to flag for Mom.",
      text: "0.45 g of salt per 100 g isn’t high. It tells you when there’s nothing to worry about in her rules, too.",
      alt: "For Mom: Nothing to flag. Nothing on this label matched Mom’s rules." },
  ];
  const picks = $("#picks"), phone = $("#casePhone"), print = $("#print");
  const asked = new URLSearchParams(location.search).get("for");
  const first = CASES.find((c) => c.id === asked) ?? CASES[0];

  for (const c of CASES) {
    const label = document.createElement("label"), input = document.createElement("input"), text = document.createElement("span");
    Object.assign(input, { type: "radio", name: "case", value: c.id, checked: c === first });
    text.textContent = c.pick;
    label.append(input, text);
    picks.append(label);
    const img = new Image(640, 1392);
    img.src = `media/${c.shot}.jpg`;
    img.alt = c.alt;
    img.dataset.id = c.id;
    phone.append(img);
  }
  const show = (c) => {
    for (const img of phone.children) { const on = img.dataset.id === c.id; img.classList.toggle("on", on); img.setAttribute("aria-hidden", String(!on)); }
    for (const w of print.querySelectorAll("[data-w]")) w.className = c.words.includes(w.dataset.w) ? `mk ${c.tone}` : "";
    $("#who").style.setProperty("--tint", c.tint);
    $("#toldTitle").textContent = c.title;
    $("#toldTitle").className = c.tone;
    $("#toldText").textContent = c.text;
  };
  picks.addEventListener("change", (e) => { const c = CASES.find((x) => x.id === e.target.value); show(c); track("case", { id: c.id }); });
  show(first);

  /* ---------- Reviews ---------- */
  const SLOTS = [
    { face: "mom", quote: "A time the app caught something they would have bought.", who: "Parent of a child with a nut allergy" },
    { face: "sam", quote: "How shopping changed after the diagnosis.", who: "Someone living with celiac disease" },
    { face: "adult", quote: "One scan for a home with different needs.", who: "Someone who cooks for four" },
  ];
  const TINT = { you: "#ffc81f", sam: "#2d8cf0", mom: "#ff8cc6", kid: "#ff9a1f", adult: "#9fd43c" };
  for (const r of REVIEWS.length ? REVIEWS : SLOTS) {
    const li = document.createElement("li"), q = document.createElement(REVIEWS.length ? "blockquote" : "p"), by = document.createElement("p");
    li.innerHTML = `<svg aria-hidden="true"><use href="#m-${r.face}"/></svg>`;
    li.style.setProperty("--tint", TINT[r.face]);
    if (!REVIEWS.length) { li.className = "slot"; const tag = document.createElement("p"); tag.className = "tag"; tag.textContent = "Placeholder: real review goes here"; li.append(tag); }
    q.className = "q"; q.textContent = r.quote; by.className = "by"; by.textContent = r.who;
    li.append(q, by);
    $("#quotes").append(li);
  }

  /* ---------- Getting the app ---------- */
  const dialog = $("#dialog"), note = $("#dialogNote");
  for (const b of $$("[data-get]")) b.addEventListener("click", (e) => {
    track("get", { from: b.dataset.get });
    if (window.APP_STORE_URL) return;
    e.preventDefault();
    note.textContent = "";
    dialog.showModal();
  });
  $("#closeDialog").addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", (e) => { if (e.target === dialog) dialog.close(); });
  $("#signup").addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!SIGNUP_ENDPOINT) { note.textContent = "Preview only: sign-ups aren’t connected yet, so nothing was sent."; return; }
    try {
      const r = await fetch(SIGNUP_ENDPOINT, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email: $("#email").value }) });
      if (!r.ok) throw new Error(String(r.status));
      note.textContent = "Done. We’ll write on launch day.";
      track("signup");
    } catch { note.textContent = "That didn’t go through. Try again in a minute."; }
  });

  /* Phones only: the button stays in reach between the hero and the last section. */
  const dock = $("#dock"), seen = new Set();
  const io = new IntersectionObserver((list) => {
    for (const e of list) e.isIntersecting ? seen.add(e.target) : seen.delete(e.target);
    const on = seen.size === 0;
    dock.classList.toggle("on", on);
    dock.inert = !on;
  });
  io.observe($(".hero .act"));
  io.observe($("#get"));
})();
