// The hero is split at x percent: day on the left, night on the right.
// Whichever side covers more of the hero sets the theme of the page.
(() => {
  const root = document.documentElement;
  const read = () => { try { return localStorage.getItem("split"); } catch { return null; } };
  const save = (v) => { try { localStorage.setItem("split", v); } catch {} };

  const stored = read();
  let x = stored === null || !Number.isFinite(+stored) ? 50 : Math.min(100, Math.max(0, +stored));
  const theme = () => (x > 50 ? "day" : "night");
  root.dataset.theme = theme();

  document.addEventListener("DOMContentLoaded", () => {
    const hero = document.querySelector(".hero");
    const handle = document.querySelector(".handle");
    const buttons = document.querySelectorAll("[data-set]");

    const render = () => {
      // The seam is slanted by 3%, so push it past the edge at both ends.
      hero?.style.setProperty("--x", (x <= 0 ? -4 : x >= 100 ? 104 : x) + "%");
      root.dataset.theme = theme();
      handle?.setAttribute("aria-valuenow", Math.round(x));
      handle?.setAttribute("aria-valuetext", `${Math.round(x)}% day`);
      buttons.forEach((b) => b.setAttribute("aria-pressed", b.dataset.set === theme()));
    };
    const set = (v) => { x = Math.min(100, Math.max(0, v)); render(); };

    buttons.forEach((b) => b.addEventListener("click", () => { set(b.dataset.set === "day" ? 100 : 0); save(x); }));

    render();
    categories();
    if (!hero) return;

    handle.addEventListener("pointerdown", (e) => { handle.setPointerCapture(e.pointerId); hero.classList.add("drag"); });
    handle.addEventListener("pointermove", (e) => {
      if (!handle.hasPointerCapture(e.pointerId)) return;
      const box = hero.getBoundingClientRect();
      const v = ((e.clientX - box.left) / box.width) * 100;
      set(v < 4 ? 0 : v > 96 ? 100 : v);
    });
    const end = () => { hero.classList.remove("drag"); save(x); };
    handle.addEventListener("pointerup", end);
    handle.addEventListener("pointercancel", end);
    handle.addEventListener("keydown", (e) => {
      const next = { ArrowLeft: x - 5, ArrowDown: x - 5, ArrowRight: x + 5, ArrowUp: x + 5, Home: 0, End: 100 }[e.key];
      if (next === undefined) return;
      e.preventDefault();
      set(next);
      save(x);
    });
  });

  // A category is a moving strip until it is clicked, then a still grid.
  // The open one is kept in the URL so Back from a project returns to it.
  function categories() {
    const all = [...document.querySelectorAll(".category")];
    if (!all.length) return;
    const open = (el, on) => {
      const button = el.querySelector("h2 button");
      const hint = el.querySelector(".hint");
      el.classList.toggle("open", on);
      button.setAttribute("aria-expanded", on);
      hint.textContent = on ? hint.dataset.open : hint.dataset.closed;
    };
    const fromUrl = () => {
      const el = all.find((c) => "#" + c.id === location.hash);
      if (el) { open(el, true); el.scrollIntoView(); }
    };
    all.forEach((el) => {
      el.querySelector("h2 button").addEventListener("click", () => {
        const on = !el.classList.contains("open");
        open(el, on);
        history.replaceState(null, "", on ? "#" + el.id : location.pathname + location.search);
      });
      const strip = el.querySelector(".strip");
      strip.addEventListener("focusout", () => { strip.scrollLeft = 0; });
    });
    addEventListener("hashchange", fromUrl);
    fromUrl();
  }
})();
