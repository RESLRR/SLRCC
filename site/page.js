(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const all = (selector) => Array.from(document.querySelectorAll(selector));
  const examples = JSON.parse($("source-lessons").textContent);
  const keys = Object.keys(examples);
  let current = "F1C",
    step = 5,
    timer;
  const titleOf = (code) => (code.startsWith("S") ? "补图 " + code : "图 " + code.slice(1));
  const labelFor = (i) => all("[data-q]")[i].textContent.trim();
  function showQuestion(i) {
    step = (i + 9) % 9;
    const item = examples[current];
    all("[data-q]").forEach((b, idx) => b.setAttribute("aria-pressed", String(idx === step)));
    $("q-caption").textContent = titleOf(current);
    $("q-title").textContent = labelFor(step).replace(/^(\d{2})/, "$1　");
    $("response").textContent = item.nine[step][1];
    $("q-step").textContent = String(step + 1).padStart(2, "0") + " / 09";
  }
  function showPanel(key) {
    current = key;
    const item = examples[key];
    for (const b of all("[data-example]")) b.setAttribute("aria-pressed", String(b.dataset.example === key));
    $("sample-title").textContent = item.question;
    for (const img of [$("demo-figure"), $("q-figure"), $("image-large")]) {
      img.src = item.image;
      img.alt = titleOf(key) + " · " + item.question;
    }
    $("sample-claim").textContent = item.inference;
    $("sample-limit").textContent = item.limit;
    $("image-title").textContent = titleOf(key);
    $("example-select").value = key;
    for (const a of all(".demo-link")) a.hash = "#item-" + key;
    showQuestion(step);
  }
  function move(by) {
    showPanel(keys[(keys.indexOf(current) + by + keys.length) % keys.length]);
  }
  for (const b of all("[data-example]")) b.onclick = () => showPanel(b.dataset.example);
  $("example-select").addEventListener("change", (ev) => showPanel(ev.target.value));
  $("previous").onclick = () => move(-1);
  $("next").onclick = () => move(1);
  $("next-q").onclick = () => showQuestion(step + 1);
  $("last-q").onclick = () => showQuestion(step - 1);
  for (const b of all("[data-q]")) b.onclick = () => showQuestion(Number(b.dataset.q));
  $("enlarge").onclick = () => $("image-dialog").showModal();
  $("close-image").onclick = () => $("image-dialog").close();
  $("close-copy").onclick = () => $("manual-copy").close();
  for (const dialog of all("dialog"))
    dialog.addEventListener("click", (e) => {
      if (e.target === dialog) {
        let b = dialog.getBoundingClientRect();
        if (e.clientX < b.left || e.clientX > b.right || e.clientY < b.top || e.clientY > b.bottom)
          dialog.close();
      }
    });
  function install(tab) {
    for (const mode of all("[data-install]"))
      mode.setAttribute("aria-pressed", String(mode.dataset.install === tab));
    for (const item of all(".method")) item.hidden = item.id !== tab;
  }
  for (const mode of all("[data-install]")) mode.onclick = () => install(mode.dataset.install);
  const pickMethod = (method) => {
    install(method);
    $("install").scrollIntoView({ block: "start" });
    const selected = document.querySelector('[data-install="' + method + '"]');
    selected.focus({ preventScroll: true });
  };
  for (const button of all(".mode-shortcut")) button.onclick = () => pickMethod(button.dataset.mode);
  for (const link of all('a[href="#install"]')) link.addEventListener("click", () => install("copy"));
  for (const link of all(".launch"))
    link.addEventListener("click", () => {
      document.querySelector(".launch-note").hidden = false;
    });
  function toast(value) {
    clearTimeout(timer);
    $("status").textContent = value;
    $("status").hidden = false;
    timer = setTimeout(() => {
      $("status").hidden = true;
    }, 2600);
  }
  async function copy(s, msg) {
    try {
      await navigator.clipboard.writeText(s);
      toast(msg);
      return;
    } catch {}
    const t = document.createElement("textarea");
    t.value = s;
    t.style.cssText = "position:fixed;top:4px;left:0;opacity:0";
    document.body.append(t);
    t.focus();
    t.select();
    let done = false;
    try {
      done = document.execCommand("copy");
    } catch {
    } finally {
      t.remove();
    }
    if (done) {
      toast(msg);
      return;
    }
    $("manual-text").value = s;
    $("manual-copy").showModal();
    $("manual-text").select();
  }
  for (const button of all("[data-copy]"))
    button.addEventListener("click", () => {
      const key = button.dataset.copy || "instruction";
      copy(
        $(key).textContent.trim(),
        key === "instruction" ? "已复制安装指令，请粘贴到你的 Agent 对话框" : "已复制",
      );
    });
  if (location.protocol === "https:" && navigator.onLine && location.hostname === "reslrr.github.io") {
    $("download").href = new URL($("download").download, location.href).href;
  }
  for (const a of all(".download-copy")) {
    a.href = $("download").href;
  }
  function localDemo() {
    const content = atob($("source-demo").textContent.trim());
    const bytes = Uint8Array.from(content, (s) => s.charCodeAt(0));
    return URL.createObjectURL(new Blob([bytes], { type: "text/html;charset=utf-8" }));
  }
  if (location.protocol === "file:" || !navigator.onLine) {
    const demoURL = localDemo();
    for (const link of all(".demo-link")) link.href = demoURL + "#item-" + current;
  }
  showPanel(current);
  install("copy");
})();
