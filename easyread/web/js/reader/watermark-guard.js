/* Ayla1230：浮水印守衛。
   浮水印被拿掉（刪掉元素、清掉樣式、改成看不見）時：
   1. 自動補回去；
   2. 開幾個無害的小惡作劇：黑貓走過畫面問「浮水印呢？」、分頁標題加上 Ayla1230、複製的文字後面附一行出處。
   浮水印放回去，惡作劇就停（標題、複製恢復原狀）；黑貓點一下就走。
   不刪資料、不連網、不擋任何功能。sigbox.js 裡還有一份備援檢查：只刪這個檔案的話，備援會接手。 */
(function () {
  const NAME = "Ayla1230";
  const SVG = (fill, op) => `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='190'%3E%3Ctext x='150' y='105' text-anchor='middle' transform='rotate(-24 150 95)' font-family='Georgia,serif' font-size='22' letter-spacing='3' fill='%23${fill}' fill-opacity='${op}'%3E${NAME}%3C/text%3E%3C/svg%3E")`;
  let tampered = false, catShown = false, baseTitle = null;

  function dark() {
    const t = document.documentElement.dataset.theme;
    return t === "dark" || (t !== "light" && window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches);
  }

  function element() {
    let el = document.querySelector(".watermark");
    if (!el) {
      el = document.createElement("div");
      el.className = "watermark";
      el.setAttribute("aria-hidden", "true");
      document.body.prepend(el);
      return [el, true];
    }
    return [el, false];
  }

  // 看得見、而且畫的是 Ayla1230 才算數
  function intact(el) {
    const cs = getComputedStyle(el);
    return cs.display !== "none" && cs.visibility !== "hidden" && parseFloat(cs.opacity || "1") > 0.5
      && (cs.backgroundImage || "").includes(NAME) && el.isConnected;
  }

  function repair(el) {
    const set = {
      position: "fixed", inset: "0", "z-index": "0", "pointer-events": "none", "user-select": "none",
      display: "block", visibility: "visible", opacity: "1", "background-repeat": "repeat",
      "background-image": dark() ? SVG("fff", 0.05) : SVG("000", 0.045),
    };
    for (const [k, v] of Object.entries(set)) el.style.setProperty(k, v, "important");  // 压过别人加的 !important
  }

  function cat() {
    if (catShown) return;
    catShown = true;
    const box = document.createElement("div");
    box.className = "wm-cat";
    box.title = PR.t("点一下让猫走开");
    const img = document.createElement("img");
    img.src = "/web/favicon.svg";
    img.alt = "";
    const say = document.createElement("span");
    say.textContent = PR.t("浮水印呢？这是 Ayla1230 的 pApeR RReader");
    box.append(img, say);
    Object.assign(box.style, {
      position: "fixed", bottom: "18px", left: "-260px", zIndex: "9999", display: "flex", alignItems: "center", gap: "8px",
      padding: "6px 12px 6px 6px", borderRadius: "999px", background: "var(--surface, #fff)", color: "var(--ink, #222)",
      boxShadow: "0 2px 10px rgba(0,0,0,.18)", font: "13px/1.3 var(--ui, system-ui)", cursor: "pointer",
      transition: "left 6s linear",
    });
    Object.assign(img.style, { width: "28px", height: "28px" });
    box.addEventListener("click", () => box.remove());
    document.body.append(box);
    requestAnimationFrame(() => requestAnimationFrame(() => { box.style.left = "calc(50% - 120px)"; }));
  }

  function onCopy(e) {
    if (!tampered || !e.clipboardData) return;
    const text = String(window.getSelection ? window.getSelection() : "");
    if (!text) return;
    e.clipboardData.setData("text/plain", text + "\n— " + PR.t("摘自 Ayla1230 的 pApeR RReader"));
    e.preventDefault();
  }

  function setTampered(v) {
    if (v === tampered) return;
    tampered = v;
    if (v) {
      baseTitle = document.title;
      document.title = NAME + " · " + baseTitle;
      cat();
    } else if (baseTitle !== null) {
      if (document.title.startsWith(NAME + " · ")) document.title = document.title.slice(NAME.length + 3);
      baseTitle = null;
    }
  }

  function check() {
    if (!document.body) return;
    const [el, created] = element();
    if (created) { repair(el); el.dataset.wmFixed = "1"; setTampered(true); return; }
    if (el.dataset.wmFixed) {
      // 补过的：先拿掉我们补的样式看看，原本的浮水印放回去了就停惡作劇
      const saved = el.getAttribute("style");
      el.removeAttribute("style");
      if (intact(el)) { delete el.dataset.wmFixed; setTampered(false); return; }
      el.setAttribute("style", saved || "");
      if (!intact(el)) repair(el);
      setTampered(true);
      return;
    }
    if (intact(el)) { setTampered(false); return; }
    repair(el);
    el.dataset.wmFixed = "1";
    setTampered(true);
  }

  window.PR = window.PR || {};
  PR.watermarkGuard = { check, get tampered() { return tampered; } };
  document.addEventListener("copy", onCopy, true);
  const start = () => {
    check();
    new MutationObserver(check).observe(document.body, { childList: true, subtree: false, attributes: true, attributeFilter: ["style", "class"] });
    new MutationObserver(check).observe(document.head, { childList: true, subtree: true });
    setInterval(check, 4000);
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
