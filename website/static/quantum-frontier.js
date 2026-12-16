// The complete catalogue remains readable as native disclosures without JavaScript.
(() => {
  const root = document.querySelector(".qf");
  if (!root) return;
  const form = root.querySelector(".qf-tools");
  const rows = Array.from(root.querySelectorAll(".qf-item"));
  const count = root.querySelector(".qf-count");
  const { term, part, kind } = form.elements;
  const index = rows.map(row => row.textContent.toLowerCase().replace(/\s+/g, " "));
  function filter() {
    const words = term.value.toLowerCase().trim().split(/\s+/);
    let shown = 0;
    rows.forEach((row, i) => {
      row.hidden = Boolean((part.value && part.value !== row.dataset.part) ||
        (kind.value && kind.value !== row.dataset.kind) ||
        !words.every(word => index[i].includes(word)));
      if (!row.hidden) shown++;
    });
    count.textContent = shown ? "Showing " + shown + " of " + rows.length :
      "No matches. Change a filter or reset the search.";
  }
  function reveal() {
    const row = document.getElementById(location.hash.slice(1));
    if (!rows.includes(row)) return;
    if (row.hidden) {
      form.reset();
      filter();
    }
    row.open = true;
    row.querySelector("summary").focus({ preventScroll: true });
    row.scrollIntoView({ block: "start" });
  }
  form.hidden = false;
  form.addEventListener("input", filter);
  form.addEventListener("submit", event => event.preventDefault());
  // Native reset restores controls after dispatching the event.
  form.addEventListener("reset", () => requestAnimationFrame(filter));
  window.addEventListener("hashchange", reveal);
  root.addEventListener("click", event => {
    const link = event.target.closest('a[href^="#"]');
    if (link && link.hash === location.hash) reveal();
  });
  filter();
  reveal();
})();
