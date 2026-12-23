// Fixed, offline reader runtime. The emitted report has no network or storage dependency.
(() => {
  "use strict";
  if (!window.HTMLDialogElement || !window.ResizeObserver) return;
  // Configuration is serialized as escaped text, never as an executable JS expression.
  const model = JSON.parse(document.getElementById("reader-data").textContent);
  for (const key of ["figures", "panels", "sections", "tables", "tableCodes"])
    Object.setPrototypeOf(model[key], null);
  const printedTables = new Set(Object.values(model.tableCodes).filter(Boolean));
  const { first } = model;
  const { figures: fig, panels: pan, sequence: order, sections: secs, tables } = model;
  const $ = (id) => document.getElementById(id),
    one = (s, r = document) => r.querySelector(s),
    many = (s, r = document) => Array.from(r.querySelectorAll(s));
  const root = document.documentElement,
    bar = $("readbar"),
    main = one("main");
  const short = (k) => fig[k]?.short || pan[k]?.short || k;
  for (const [key, entry] of Object.entries(pan)) {
    const article = $("item-" + key);
    entry.question = one(".panel-question, h4", article)?.textContent || entry.label;
    entry.note = one(".q7 p", article)?.textContent || "";
  }
  const ico = (k) =>
    ({
      prev: one("#prevPanel svg"),
      next: one("#nextPanel svg"),
      arr: one("#starter svg"),
      chart: one("#findFigure svg"),
      zoom: one("#all-open svg"),
    })[k].cloneNode(true);
  const text = (tag, t, c) => {
    const n = document.createElement(tag);
    if (c) n.className = c;
    if (t != null) n.textContent = t;
    return n;
  };
  const link = (k, t, c, tip) => {
    let n = text("a", t, c);
    n.href = "#item-" + k;
    if (tip) n.title = tip;
    return n;
  };
  const btn = (t, c) => {
    let n = text("button", t, c);
    n.type = "button";
    return n;
  };
  const keyOf = (n) => n.id.replace(/^item-/, "");
  const groupOf = (k) => (fig[k] ? k : pan[k]?.fig);
  const isSmall = () => matchMedia("(max-width:860px)").matches;
  const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
  const anchorFor = (k) => $("item-" + k) || $(k);

  const memories = Object.create(null);
  let active = "",
    group = "",
    section = "",
    lastGroup = first,
    choice = first,
    readSize = 100,
    flow = "auto",
    focusing = false,
    scheduled = false;
  let serial = 0,
    seq = 0,
    viewRef = null,
    oldView = null,
    layoutLock = 0;
  const headerHeight = () => Math.ceil(bar.getBoundingClientRect().height);
  function mark(list, check, type = "aria-current") {
    list.forEach((x) => {
      if (check(x)) {
        if (x.getAttribute(type) !== "true") x.setAttribute(type, "true");
      } else x.removeAttribute(type);
    });
  }
  function href(a, k, label, tip) {
    if (!k) {
      a.hidden = true;
      a.removeAttribute("href");
      return;
    }
    a.hidden = false;
    a.href = "#item-" + k;
    a.textContent = label;
    a.title = tip || label;
  }
  function whole(g) {
    return fig[g].abstract ? "图形摘要" : "整图 " + short(g);
  }
  function groupLinkTitle(g) {
    return fig[g].label + " · " + fig[g].title;
  }
  function letters(node, g, sel) {
    if (node.dataset.group !== g) {
      node.dataset.group = g;
      const items = fig[g].panels.map((k) => {
        const a = link(k, pan[k].label, "letter", short(k) + " · " + pan[k].question);
        a.setAttribute("aria-label", short(k) + " " + pan[k].question);
        a.dataset.child = k;
        if (pan[k].label.length > 3) a.classList.add("long-code");
        return a;
      });
      node.replaceChildren(...items);
    }
    mark(many("a", node), (a) => a.dataset.child === sel);
  }
  function related(node, g) {
    let targets = fig[g].parents.length ? fig[g].parents : fig[g].companions;
    node.replaceChildren();
    if (targets.length) {
      node.append(text("span", fig[g].parents.length ? "关联主图" : "相关补图"));
      for (let k of targets) node.append(link(k, fig[k].label, "", groupLinkTitle(k)));
    }
  }
  function side(g, k) {
    if (g !== $("neighborLetters").dataset.group) {
      mark(many("[data-figure-link]"), (a) => a.dataset.figureLink === g);
      $("neighborName").textContent = fig[g].label;
      $("neighborCaption").textContent = fig[g].title;
      $("neighborAll").href = "#item-" + g;
      $("neighborAll").title = groupLinkTitle(g);
      related($("neighborRel"), g);
    }
    letters($("neighborLetters"), g, k);
  }
  function nextInFigure(k, d) {
    const g = groupOf(k);
    if (!g || fig[g].panels.length < 2) return "";
    const all = fig[g].panels;
    if (k === g) return d > 0 ? all[0] : all[all.length - 1];
    return all[all.indexOf(k) + d] || "";
  }
  function drawContext(k, sc) {
    const g = groupOf(k);
    if (section !== sc) {
      section = sc;
      mark(many(".section-list a"), (a) => a.hash === "#" + sc);
      $("crumb").textContent = secs[sc] || "文章概览";
      $("crumb").href = "#" + (sc || "top");
    }
    if (active === k && group === (g || "")) return;
    if (active) anchorFor(active)?.classList.remove("is-current");
    active = k;
    group = g || "";
    const h = headerHeight();
    $("context").hidden = !g;
    $("notFig").hidden = !!g;
    if (g) {
      if (pan[k]) memories[g] = k;
      lastGroup = g;
      anchorFor(k)?.classList.add("is-current");
      const wholePage = g === k;
      $("whereId").textContent = wholePage ? fig[g].label : short(k);
      $("where").title = "切换图号 · " + groupLinkTitle(g);
      const prev = nextInFigure(k, -1),
        next = nextInFigure(k, 1);
      for (let [id, x, word] of [
        ["prevPanel", prev, "上一子图"],
        ["nextPanel", next, "下一子图"],
      ]) {
        let n = $(id);
        n.disabled = !x;
        n.hidden = fig[g].panels.length < 2;
        n.dataset.go = x;
        n.title = x
          ? word + " · " + short(x) + "  " + pan[x].question
          : id === "prevPanel"
            ? "已到本图第一幅"
            : "已到本图最后一幅";
        n.setAttribute("aria-label", x ? word + " " + short(x) : n.title);
      }
      const target = wholePage ? memories[g] || fig[g].panels[0] : g;
      const label = wholePage
        ? fig[g].abstract
          ? "读解图形摘要"
          : (memories[g] ? "回到 " : "从 ") + short(target) + (memories[g] ? "" : " 开始")
        : fig[g].abstract
          ? "查看原图"
          : "查看" + whole(g);
      href(
        $("toWhole"),
        target,
        label,
        wholePage ? "打开子图解读" : "回到" + groupLinkTitle(g) + "（W）",
      );
      let parent = fig[g].parents[0];
      href(
        $("toParent"),
        parent,
        parent ? "主图 " + short(parent) : "",
        parent ? "跳至对应的" + groupLinkTitle(parent) : "",
      );
      side(g, k);
      const w = $("item-" + g);
      mark(many(".inline-grid a", w), (a) => a.hash === "#item-" + memories[g]);
      for (let z of many(".zone", w)) z.classList.toggle("focused", z.dataset.target === memories[g]);
      if (wholePage) {
        let n = one(".whole-tools .map-origin", w);
        if (n)
          n.textContent = memories[g]
            ? "已定位 " + short(memories[g]) + " · 点图中区域进入解读"
            : "点图中区域进入对应子图";
      }
    } else {
      if (tables[k]) {
        $("crumb").textContent = tables[k].split(" · ")[0];
        $("crumb").href = "#item-" + k;
      } else {
        $("crumb").textContent = secs[sc] || "文章概览";
        $("crumb").href = "#" + (sc || "top");
      }
    }
    const h2 = headerHeight();
    if (h !== h2 || !root.style.getPropertyValue("--bar-h"))
      root.style.setProperty("--bar-h", h2 + "px");
  }
  for (let g of Object.keys(fig)) {
    const wrapper = one(".image-wrap", $("item-" + g));
    if (!wrapper) continue;
    const im = one("img", wrapper),
      zones = one(".zones", wrapper);
    const b = btn("放大整图", "map-enlarge");
    b.prepend(ico("zoom"));
    b.addEventListener("click", () => openImage(im, g));
    const actions = text("div", null, "whole-tools");
    if (zones) actions.append(text("span", "点图中区域进入对应子图", "map-origin"));
    actions.append(b);
    const m = text("div", null, "map-grid");
    m.style.setProperty(
      "--map-aspect",
      String(Number(im.getAttribute("width")) / Number(im.getAttribute("height"))),
    );
    m.append(im);
    if (zones) m.append(zones);
    m.setAttribute("title", "点击原图空白处放大");
    m.addEventListener("click", (ev) => {
      if (!ev.target.closest("a")) openImage(im, g);
    });
    wrapper.replaceChildren(m, actions);
  }
  order.forEach((k, i) => {
    const article = $("item-" + k);
    function seqlink(t, rev) {
      if (!t) return text("span");
      const a = link(
        t,
        null,
        rev ? "seqL" : "seqR",
        (rev ? "按行文上一幅 · " : "按行文下一幅 · ") + short(t) + "　" + pan[t].question,
      );
      if (rev) a.append(ico("prev"));
      a.append(text("span", rev ? "上一幅" : "下一幅"), document.createTextNode(short(t)));
      if (!rev) a.append(ico("next"));
      return a;
    }
    let seqbar = text("nav", null, "sequence");
    seqbar.setAttribute("aria-label", "按行文顺序切换子图");
    seqbar.append(seqlink(order[i - 1], true), text("span", "按行文顺序"), seqlink(order[i + 1], false));
    article.append(seqbar);
    const h = one(".panel-head h3", article);
    h.title = h.textContent;
    h.textContent = fig[pan[k].fig].abstract
      ? "图形摘要 · " + pan[k].label
      : fig[pan[k].fig].label + " · 子图 " + pan[k].label;
    const q = one(".plate>.ref", article);
    if (q) q.setAttribute("aria-label", "图片跳转");
    for (let summary of many("details.zoom summary", article)) {
      summary.title = "点击查看大图，可滚轮缩放和拖动";
      one("span", summary).textContent = "点击放大";
      summary.addEventListener("click", (e) => {
        e.preventDefault();
        openImage(one("img", summary), k);
      });
    }
  });
  const oldJump = one("#evidence>.jump");
  if (oldJump) {
    let fold = text("details", null, "jump");
    fold.append(text("summary", "展开全文图表顺序 · 按正文首次引用排列"));
    oldJump.replaceWith(fold);
    oldJump.classList.remove("jump");
    fold.append(oldJump);
  }
  const landmarks = many(
    "main > header, main section[id],main [data-passage],main [data-evidence],main [data-figure],main article[id]:not([data-evidence]):not([data-figure]),main .angle,main footer",
  );
  landmarks.forEach((n, i) => {
    if (!n.id) n.id = "reading-place-" + i;
  });
  const locs = landmarks.filter((x) => x.matches("[data-evidence],[data-figure],[data-passage]"));
  const blocks = many("main > section[id]");
  function floorNode(arr, px) {
    let l = 0,
      r = arr.length;
    while (l < r) {
      const m = (l + r) >> 1;
      if (arr[m].getBoundingClientRect().top <= px) l = m + 1;
      else r = m;
    }
    return arr[l - 1] || null;
  }
  function current() {
    const top = headerHeight(),
      y = top + Math.min(115, (innerHeight - top) * 0.2);
    const sc = floorNode(blocks, y)?.id || "top";
    if (sc !== "evidence") return { k: "", sc };
    let el = floorNode(locs, y);
    if (el && el.matches("[data-evidence],[data-figure]") && el.getBoundingClientRect().bottom > top + 5)
      return { k: keyOf(el), sc };
    if (el && el.matches("[data-passage]")) {
      let next = locs[locs.indexOf(el) + 1];
      if (
        next &&
        next.matches("[data-figure],[data-evidence]") &&
        next.getBoundingClientRect().top < top + Math.min(205, innerHeight * 0.37)
      )
        return { k: keyOf(next), sc };
    }
    return { k: "", sc };
  }
  function safeHash() {
    try {
      return decodeURIComponent(location.hash.slice(1));
    } catch {
      return "";
    }
  }
  function saveView() {
    let y = headerHeight() + 12;
    let n = floorNode(landmarks, y + 2) || landmarks[0],
      b = n.getBoundingClientRect();
    return {
      id: n.id,
      // Repeated resizes can otherwise amplify subpixel rounding at the top of a panel.
      rel: Math.abs(y - b.top) < 1.5 ? 0 : (y - b.top) / Math.max(1, b.height),
      atTop: scrollY < 3,
      scroll: scrollY,
      k: active,
      w: innerWidth,
      h: innerHeight,
      flow,
      size: readSize,
      depth: one("input[name=depth]:checked")?.id,
    };
  }
  function reposition(p, exact = false) {
    if (!p) return;
    if (p.atTop) {
      window.scrollTo(0, 0);
      return;
    }
    const n = $(p.id);
    if (!n) return;
    const g = groupOf(p.k);
    drawContext(g ? p.k : "", n.closest("section")?.id || "top");
    if (
      exact &&
      p.w === innerWidth &&
      p.h === innerHeight &&
      p.flow === flow &&
      p.size === readSize &&
      p.depth === one("input[name=depth]:checked")?.id
    ) {
      window.scrollTo(0, p.scroll);
      return;
    }
    const b = n.getBoundingClientRect();
    const delta = clamp(p.rel, -0.18, 1.09) * b.height;
    window.scrollTo(0, Math.round(scrollY + b.top + delta - headerHeight() - 12));
  }
  function sync() {
    scheduled = false;
    if (focusing || layoutLock) return;
    const { k, sc } = current();
    drawContext(k, sc);
    $("scroll-progress").style.transform =
      "scaleX(" +
      clamp(scrollY / Math.max(1, document.documentElement.scrollHeight - innerHeight), 0, 1) +
      ")";
    if (!one("dialog[open]")) viewRef = saveView();
  }
  function schedule() {
    if (!scheduled) {
      scheduled = true;
      requestAnimationFrame(sync);
    }
  }
  function closeDialogs() {
    for (let d of many("dialog[open]")) d.close();
  }
  function applyLayout() {
    let small = main.clientWidth < Math.round((800 * readSize) / 100);
    main.classList.toggle("is-snug", small);
    document.body.dataset.flow = flow;
    root.style.setProperty("--read-size", String(readSize / 100));
    root.style.setProperty("--bar-h", headerHeight() + "px");
    $("textSize").textContent = readSize + "%";
    $("lessFont").disabled = readSize <= 85;
    $("moreFont").disabled = readSize >= 150;
    mark(many("[data-flow]", $("flowChoice")), (a) => a.dataset.flow === flow, "aria-pressed");
  }
  function realign(p) {
    let run = ++serial;
    layoutLock = run;
    applyLayout();
    reposition(p);
    requestAnimationFrame(() => {
      if (run !== serial) return;
      applyLayout();
      reposition(p);
      layoutLock = 0;
      oldView = null;
      schedule();
    });
  }
  function returnEnabled() {
    let n = $("returnSpot");
    n.disabled = seq < 1;
    n.title = n.disabled ? "跳转后可返回原处" : "返回上次阅读位置";
  }
  function navigate(id, push = true) {
    let n = $(id);
    if (!n) return;
    closeDialogs();
    layoutLock = 0;
    serial++;
    focusing = true;
    const k = keyOf(n),
      sc = n.closest("section")?.id || "top";
    if (push) {
      let previous = saveView();
      try {
        history.replaceState({ edition: 1, seq, previous }, "", location.href);
        history.pushState({ edition: 1, seq: seq + 1, target: id }, "", "#" + encodeURIComponent(id));
        seq++;
      } catch {
        location.hash = id;
      }
    }
    returnEnabled();
    drawContext(groupOf(k) || tables[k] ? k : "", sc);
    if (n.matches("article,section,[data-passage]")) {
      n.tabIndex = -1;
      n.focus({ preventScroll: true });
    }
    if (id === "top") scrollTo(0, 0);
    else scrollTo(0, Math.round(n.getBoundingClientRect().top + scrollY - headerHeight() - 12));
    oldView = null;
    viewRef = saveView();
    focusing = false;
    schedule();
  }
  const hop = (k) => {
    if (k) navigate("item-" + k);
  };
  try {
    history.scrollRestoration = "manual";
    history.replaceState(
      { edition: 1, seq: 0, target: location.hash.slice(1) || "top" },
      "",
      location.href,
    );
  } catch {}
  addEventListener("popstate", (e) => {
    const s = e.state;
    closeDialogs();
    seq = s?.seq || 0;
    returnEnabled();
    if (s?.previous) {
      focusing = true;
      reposition(s.previous, true);
      focusing = false;
      schedule();
    } else navigate(s?.target || safeHash() || "top", false);
  });
  addEventListener("hashchange", () => {
    if (!history.state?.edition) {
      let id = safeHash();
      if ($(id)) navigate(id, false);
    }
  });
  $("returnSpot").onclick = () => {
    if (seq > 0) history.back();
  };
  for (const n of [$("prevPanel"), $("nextPanel")]) n.onclick = () => hop(n.dataset.go);
  document.addEventListener("click", (e) => {
    const n = e.target.closest("a,button");
    if (!n || e.defaultPrevented) return;
    if (n.matches("[data-close]")) {
      n.closest("dialog").close();
      return;
    }
    if (n.matches(".openjump")) {
      e.preventDefault();
      openFinder(false);
      return;
    }
    if (n.id === "contents") {
      e.preventDefault();
      $("chapters").showModal();
      return;
    }
    if (
      n.tagName !== "A" ||
      !n.hash ||
      !n.getAttribute("href").startsWith("#") ||
      e.ctrlKey ||
      e.metaKey ||
      e.shiftKey ||
      e.altKey
    )
      return;
    const id = decodeURIComponent(n.hash.slice(1));
    if (!$(id)) return;
    e.preventDefault();
    navigate(id);
  });
  for (let d of many("dialog"))
    d.addEventListener("click", (e) => {
      if (e.target === d) {
        let b = d.getBoundingClientRect();
        if (e.clientX < b.left || e.clientX > b.right || e.clientY < b.top || e.clientY > b.bottom)
          d.close();
      }
    });
  const finder = $("finder"),
    q = $("query");
  function row(key, label, desc) {
    const a = link(key);
    a.append(text("b", label), text("span", desc), ico("arr"));
    return a;
  }
  function choose(g, initial = false) {
    choice = g;
    const f = fig[g];
    mark(many("[data-pick]"), (t) => t.dataset.pick === g, "aria-pressed");
    $("selectedTitle").textContent = groupLinkTitle(g);
    href($("selectedFull"), g, "看整图", groupLinkTitle(g));
    letters($("popLetters"), g, active);
    related($("linksRel"), g);
    $("panelList").replaceChildren(...f.panels.map((k) => row(k, short(k), pan[k].question)));
    if (!initial) {
      let fs = $("findBody");
      fs.scrollTop = 0;
      if (fs.clientHeight < 360) $("targetGroup").scrollIntoView({ block: "start" });
    }
  }
  for (let n of many("[data-pick]")) n.onclick = () => choose(n.dataset.pick);
  const tidy = (s) =>
    s
      .normalize("NFKC")
      .toUpperCase()
      .trim()
      .replace(/[\s.·，,:：_/-]+/g, "");
  function querykey(s) {
    let x = tidy(s)
      .replace(/^SUPPLEMENT(?:ARY|AL)(?:FIGURE|FIG)S?/, "S")
      .replace(/^(补充表|补表|SUPPLEMENTARYTABLE|SUPPLEMENTALTABLE)S?/, "TS")
      .replace(/^主表|^表|^TABLE/, "T")
      .replace(/^补充图|^补图/, "S")
      .replace(/^主图|^图|^FIGURE|^FIG/, "")
      .replace(/子图|面板/g, "")
      .replace(/^SS/, "S")
      .replace(/^TSS/, "TS");
    if (/^T\d/.test(x) && !printedTables.has(x.slice(1)) && printedTables.has("S" + x.slice(1)))
      x = "TS" + x.slice(1);
    if (/^\d/.test(x)) x = "F" + x;
    if (/^[A-Z]$/.test(x)) {
      const local = fig[choice]?.panels.find((k) => tidy(pan[k].label) === x);
      if (local) x = local.toUpperCase();
    }
    return x;
  }
  const items = [];
  for (const [g, f] of Object.entries(fig)) {
    items.push({ k: g, label: short(g), title: groupLinkTitle(g), body: tidy(groupLinkTitle(g)) });
    for (const k of f.panels)
      items.push({
        k,
        label: short(k),
        title: pan[k].question,
        body: tidy(pan[k].question + " " + pan[k].note),
      });
  }
  for (const [k, title] of Object.entries(tables)) {
    const code = model.tableCodes[k];
    const label = code ? "表" + code : k === "TR" ? "资源表" : k;
    items.push({ k, label, alias: code ? "T" + code : "", title, body: tidy(title) });
  }
  let selected = 0;
  function selectResult(n) {
    const entries = many("a", $("matchesList"));
    if (!entries.length) return;
    selected = (n + entries.length) % entries.length;
    entries.forEach((entry, i) => entry.classList.toggle("active", i === selected));
    entries[selected].scrollIntoView({ block: "nearest" });
  }
  function search() {
    const str = q.value.trim();
    $("findBody").hidden = !!str;
    $("resultSet").hidden = !str;
    if (!str) return;
    const target = querykey(str),
      term = tidy(str),
      code = /^(F|S|TS?)\d/.test(target);
    let results = items
      .map((i) => {
        const id = i.k.toUpperCase(),
          printed = i.alias || tidy(i.label),
          literal = target.replace(/^F(?=\d)/, "");
        const direct = id === target || id === term || printed === literal;
        return [
          direct
            ? 0
            : code && (id.startsWith(target) || printed.startsWith(literal))
              ? 1
              : i.body.includes(term)
                ? 2
                : 9,
          i,
        ];
      })
      .filter((x) => x[0] < 9)
      .sort((a, b) => a[0] - b[0])
      .map((x) => x[1]);
    if (["GRAPHICALABSTRACT", "GA", "图形摘要"].includes(term))
      results = items.filter((i) => fig[i.k]?.abstract);
    $("matches").textContent = results.length
      ? "找到 " + results.length + " 项，回车打开选中项"
      : "未找到结果。试试图号、表号或文中关键词。";
    $("matchesList").replaceChildren(...results.map((i) => row(i.k, i.label, i.title)));
    $("resultSet").scrollTop = 0;
    selected = 0;
    one("a", $("matchesList"))?.classList.add("active");
  }
  q.oninput = search;
  q.addEventListener("keydown", (e) => {
    if (e.isComposing) return;
    if (e.key === "Enter") {
      e.preventDefault();
      if (q.value.trim()) many("a", $("matchesList"))[selected]?.click();
      else hop(choice);
    }
    if (["ArrowDown", "ArrowUp"].includes(e.key) && q.value.trim()) {
      e.preventDefault();
      selectResult(selected + (e.key === "ArrowDown" ? 1 : -1));
    }
  });
  function openFinder(byKey) {
    q.value = "";
    search();
    finder.showModal();
    choose(group || lastGroup || first, true);
    $("findBody").scrollTop = 0;
    if (byKey || (matchMedia("(pointer:fine)").matches && !isSmall())) q.focus({ preventScroll: true });
    else one(".dlg-close", finder).focus({ preventScroll: true });
  }
  $("viewOpts").onclick = () => $("reader-settings").showModal();
  const adjustFont = (v) => {
    let old = saveView();
    readSize = clamp(v, 85, 150);
    realign(old);
  };
  $("lessFont").onclick = () => adjustFont(readSize - 10);
  $("moreFont").onclick = () => adjustFont(readSize + 10);
  $("resetFont").onclick = () => adjustFont(100);
  for (let n of many("button[data-flow]"))
    n.onclick = () => {
      let old = saveView();
      flow = n.dataset.flow;
      realign(old);
    };
  let beforeDepth = null;
  document.addEventListener(
    "pointerdown",
    (e) => {
      if (e.target.closest(".seg,.more,.local")) beforeDepth = saveView();
    },
    { capture: true },
  );
  document.addEventListener("change", (e) => {
    if (!e.target.matches('[name="depth"],.local')) return;
    let place = beforeDepth || viewRef || saveView();
    beforeDepth = null;
    if (e.target.matches(".local")) {
      const n = e.target.closest(".panel");
      place = { ...place, id: n.id, k: keyOf(n), rel: 0, atTop: false };
    }
    if (pan[place.k]) {
      place = { ...place, id: "item-" + place.k, rel: 0 };
    }
    realign(place);
  });

  const viewer = $("lightbox"),
    pad = $("pictureSpace"),
    surface = $("zoomSurface");
  let showKey = "",
    startKey = "",
    photo = null,
    iw = 0,
    ih = 0,
    scale = 1,
    minFit = 1,
    px = 0,
    py = 0,
    points = new Map(),
    drag = null,
    tap = null,
    pair = null;
  let pickMode = false,
    pendingPick = null;
  const pickBtn = btn("选子图", "zoom-choose");
  pickBtn.title = "打开后，可点整图中的子图进入解读";
  pickBtn.prepend(ico("chart"));
  one(".light-tools").append(pickBtn);
  function drawMark() {
    for (const n of many(".light-mark", surface)) n.remove();
    if (!fig[showKey]) return;
    const prev = pan[startKey] ? startKey : memories[showKey];
    if (!prev) return;
    const regions = many(".zone", $("item-" + showKey)).filter((z) => z.dataset.target === prev);
    for (let z of regions) {
      const mark = text("div", null, "light-mark");
      mark.style.cssText = z.style.cssText;
      if (!z.classList.contains("extra-piece")) mark.append(text("b", pan[prev].label));
      surface.append(mark);
    }
  }
  function pickOn(v) {
    pickMode = v;
    pickBtn.setAttribute("aria-pressed", String(v));
    pad.classList.toggle("pick-mode", v);
    $("lightHint").textContent = v
      ? "点选子图进入解读，拖动可平移"
      : matchMedia("(pointer:coarse)").matches
        ? "双指缩放 · 拖动平移 · 双击还原"
        : "滚轮缩放 · 拖动平移 · 双击还原";
  }
  pickBtn.onclick = () => pickOn(!pickMode);
  function pickAt(p) {
    let x = ((p.x - px) / scale / iw) * 100,
      y = ((p.y - py) / scale / ih) * 100;
    let candidate = many(".zone", $("item-" + showKey)).find((z) => {
      const l = parseFloat(z.style.left),
        t = parseFloat(z.style.top);
      return x >= l && x < l + parseFloat(z.style.width) && y >= t && y < t + parseFloat(z.style.height);
    });
    if (candidate) hop(candidate.dataset.target);
  }
  function paint() {
    const bx = pad.clientWidth,
      by = pad.clientHeight;
    px = iw * scale <= bx ? (bx - iw * scale) / 2 : clamp(px, bx - iw * scale, 0);
    py = ih * scale <= by ? (by - ih * scale) / 2 : clamp(py, by - ih * scale, 0);
    surface.style.transform = "translate3d(" + px + "px," + py + "px,0) scale(" + scale + ")";
    $("actual").textContent = Math.round(scale * 100) + "%";
    $("shrink").disabled = scale <= Math.min(minFit, 0.95) + 0.00001;
    $("enlarge").disabled = scale >= 4;
    surface.style.setProperty("--line-width", 2 / scale + "px");
    surface.style.setProperty("--invscale", String(1 / scale));
    $("imagePos").textContent = iw + " × " + ih + " px";
  }
  function centerImage() {
    if (!photo || !iw) return;
    minFit = Math.min((pad.clientWidth - 22) / iw, (pad.clientHeight - 22) / ih, 1);
    scale = minFit;
    px = 0;
    py = 0;
    paint();
  }
  function changeZoom(to, x = pad.clientWidth / 2, y = pad.clientHeight / 2) {
    const n = clamp(to, Math.min(minFit, 0.95), 4);
    px = x - ((x - px) * n) / scale;
    py = y - ((y - py) * n) / scale;
    scale = n;
    paint();
  }
  function displayPhoto(im, k) {
    showKey = k;
    let g = groupOf(k);
    let isWhole = !!fig[k];
    const w = Number(im.getAttribute("width")),
      h = Number(im.getAttribute("height"));
    iw = w;
    ih = h;
    const clone = im.cloneNode(false);
    clone.removeAttribute("data-panel-image");
    clone.removeAttribute("data-shared");
    clone.draggable = false;
    clone.style.width = w + "px";
    clone.style.height = h + "px";
    surface.replaceChildren(clone);
    $("lightname").textContent = isWhole
      ? fig[k].label
      : im.dataset.shared
        ? "图例 · " + short(k)
        : "图 " + short(k);
    $("lightdesc").textContent = isWhole ? fig[g].title : pan[k].question;
    $("switchimage").hidden = !pan[startKey] || fig[g].abstract;
    one("#switchimage span").textContent = isWhole ? "看子图" : "看整图";
    drawMark();
    pickBtn.hidden = !isWhole || !one(".zones", $("item-" + g));
    pickOn(false);
    centerImage();
  }
  function openImage(im, k) {
    if (!im) return;
    photo = im;
    startKey = k;
    if (!viewer.open) viewer.showModal();
    displayPhoto(im, k);
    pad.focus({ preventScroll: true });
  }
  $("switchimage").onclick = () => {
    if (!pan[startKey]) return;
    const other = showKey === startKey ? pan[startKey].fig : startKey;
    displayPhoto(other === startKey ? photo : one(".map-grid img", $("item-" + other)), other);
  };
  viewer.addEventListener("close", () => {
    if (viewer.open) return;
    pendingPick = null;
    photo = null;
    surface.replaceChildren();
    points.clear();
    pair = null;
    tap = null;
    drag = null;
    schedule();
  });
  $("fit").onclick = centerImage;
  $("shrink").onclick = () => changeZoom(scale / 1.32);
  $("enlarge").onclick = () => changeZoom(scale * 1.32);
  $("actual").onclick = () => changeZoom(1);
  function here(e) {
    let r = pad.getBoundingClientRect();
    return { x: e.clientX - r.left, y: e.clientY - r.top };
  }
  pad.addEventListener(
    "wheel",
    (e) => {
      e.preventDefault();
      let { x, y } = here(e);
      changeZoom(scale * Math.exp(-clamp(e.deltaY, -140, 140) * 0.00265), x, y);
    },
    { passive: false },
  );
  function distance() {
    const [a, b] = Array.from(points.values());
    return { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, d: Math.max(1, Math.hypot(a.x - b.x, a.y - b.y)) };
  }
  pad.addEventListener("pointerdown", (e) => {
    pendingPick = null;
    if (e.button !== 0) return;
    pad.setPointerCapture(e.pointerId);
    let p = here(e);
    points.set(e.pointerId, p);
    if (points.size === 1) drag = { ...p, px, py };
    else if (points.size === 2) {
      pair = { ...distance(), scale, px, py };
      drag = null;
      tap = null;
    }
    pad.classList.add("dragging");
  });
  pad.addEventListener("pointermove", (e) => {
    if (!points.has(e.pointerId)) return;
    const p = here(e);
    points.set(e.pointerId, p);
    if (points.size === 2 && pair) {
      let m = distance();
      scale = clamp((pair.scale * m.d) / pair.d, minFit, 4);
      px = m.x - ((pair.x - pair.px) * scale) / pair.scale;
      py = m.y - ((pair.y - pair.py) * scale) / pair.scale;
      paint();
    } else if (points.size === 1 && drag) {
      px = drag.px + p.x - drag.x;
      py = drag.py + p.y - drag.y;
      paint();
    }
  });
  pad.addEventListener("click", (e) => {
    if (pendingPick && pickMode && viewer.open) {
      const p = pendingPick;
      pendingPick = null;
      e.preventDefault();
      e.stopPropagation();
      pickAt(p);
    }
  });
  function release(e) {
    if (!points.has(e.pointerId)) return;
    let p = here(e);
    if (
      e.type === "pointerup" &&
      drag &&
      !drag.afterPair &&
      Math.hypot(p.x - drag.x, p.y - drag.y) < 6
    ) {
      if (pickMode) pendingPick = p;
      else if (tap && Date.now() - tap.time < 355 && Math.hypot(p.x - tap.x, p.y - tap.y) < 28) {
        if (scale > minFit * 1.1) centerImage();
        else changeZoom(Math.min(2, Math.max(minFit * 2.6, 1)), p.x, p.y);
        tap = null;
      } else tap = { ...p, time: Date.now() };
    }
    points.delete(e.pointerId);
    pair = null;
    drag = null;
    if (points.size === 1) drag = { ...points.values().next().value, px, py, afterPair: true };
    if (points.size === 0) pad.classList.remove("dragging");
  }
  for (let name of ["pointerup", "pointercancel", "lostpointercapture"])
    pad.addEventListener(name, release);
  document.addEventListener("keydown", (e) => {
    if (e.defaultPrevented || e.altKey || e.metaKey || e.ctrlKey || e.isComposing) return;
    if (viewer.open) {
      if (e.key === "+" || e.key === "=") {
        e.preventDefault();
        changeZoom(scale * 1.25);
      } else if (e.key === "-") {
        e.preventDefault();
        changeZoom(scale / 1.25);
      } else if (e.key === "0") {
        e.preventDefault();
        centerImage();
      } else if (e.key.toLowerCase() === "w" && !$("switchimage").hidden) {
        e.preventDefault();
        $("switchimage").click();
      } else if (e.key.startsWith("Arrow")) {
        e.preventDefault();
        if (e.key === "ArrowLeft") px += 70;
        if (e.key === "ArrowRight") px -= 70;
        if (e.key === "ArrowUp") py += 70;
        if (e.key === "ArrowDown") py -= 70;
        paint();
      }
      return;
    }
    if (
      one("dialog[open]") ||
      e.target.matches(
        "textarea,select,[contenteditable=true],input:not([type=checkbox]):not([type=radio])",
      )
    )
      return;
    if (e.key === "/") {
      e.preventDefault();
      openFinder(true);
      return;
    }
    if (!active || !group || e.shiftKey || !getSelection().isCollapsed) return;
    if (e.target.matches("input[type=radio]") && e.key.startsWith("Arrow")) return;
    if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
      e.preventDefault();
      hop(nextInFigure(active, e.key === "ArrowLeft" ? -1 : 1));
    } else if (e.key === "[" || e.key === "]") {
      const i = order.indexOf(fig[active] ? fig[active].panels[0] : active);
      e.preventDefault();
      hop(order[i + (e.key === "[" ? -1 : 1)]);
    } else if (e.key.toLowerCase() === "w") {
      e.preventDefault();
      $("toWhole").click();
    }
  });
  root.classList.add("guided");
  side(first, "");
  applyLayout();
  returnEnabled();
  window.addEventListener("scroll", schedule, { passive: true });
  let w0 = innerWidth,
    h0 = innerHeight,
    resizeTimer = null;
  window.addEventListener("resize", () => {
    if (viewer.open) {
      centerImage();
      return;
    }
    if (one("dialog[open]") && innerWidth === w0) return;
    if (innerWidth === w0 && innerHeight === h0) return;
    if (!oldView) oldView = viewRef;
    w0 = innerWidth;
    h0 = innerHeight;
    clearTimeout(resizeTimer);
    const use = oldView;
    if (use) realign(use);
    else applyLayout();
    resizeTimer = setTimeout(() => {
      if (use && !one("dialog[open]")) realign(use);
    }, 85);
  });
  new ResizeObserver(() => {
    const t = headerHeight() + "px";
    if (root.style.getPropertyValue("--bar-h") !== t) root.style.setProperty("--bar-h", t);
  }).observe(bar);
  function initial() {
    const id = safeHash();
    if (id && $(id)) navigate(id, false);
    else sync();
  }
  initial();
  const early = location.hash;
  window.addEventListener(
    "load",
    () => {
      if (!seq && location.hash === early && early) initial();
      schedule();
    },
    { once: true },
  );
  window.addEventListener("afterprint", () => {
    applyLayout();
    schedule();
  });
})();
