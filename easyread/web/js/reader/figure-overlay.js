/* 翻译版的图：每个译文标签的字级照它在图上的框调整（框的高度，直排的看宽度），太长就缩到放得下。
   图片载入、版面变宽变窄时重算。 */
(function (PR) {
  "use strict";
  function fit(span, cap = 28) {
    // 先回到原本的框（上次为了放下字撑大过）
    if (span.dataset.h === undefined) { span.dataset.h = span.style.height; span.dataset.w = span.style.width; }
    span.style.height = span.dataset.h; span.style.width = span.dataset.w; span.style.margin = "";
    const w = span.clientWidth, h = span.clientHeight;
    if (!w || !h) return;
    const tall = span.classList.contains("tall");
    // 原文排成好几行的标签（框比较高）：译文也可以换行；量的时候先靠左，左右两边超出才量得到
    const multi = !tall && h > w * 0.3 && h > 26;
    span.style.whiteSpace = multi ? "normal" : "";
    span.style.justifyContent = "flex-start";
    const fits = () => tall ? span.scrollHeight <= h + 1 : span.scrollWidth <= w + 1 && (!multi || span.scrollHeight <= h + 1);
    let lo = 9, hi = Math.max(9, Math.min(cap, (tall ? w : multi ? h / 1.3 : h) * 0.85));
    span.style.fontSize = hi + "px";
    if (!fits()) {
      for (let i = 0; i < 7; i++) {
        const mid = (lo + hi) / 2;
        span.style.fontSize = mid + "px";
        if (fits()) lo = mid; else hi = mid;
      }
      span.style.fontSize = lo + "px";
    }
    span.style.justifyContent = "";
    // 中文字比原本的英文框高（或直排时宽）就把白底撑开、置中盖住，不切掉字
    if (!tall && span.scrollHeight > h) { const d = span.scrollHeight - h + 2; span.style.height = h + d + "px"; span.style.marginTop = -d / 2 + "px"; }
    if (tall && span.scrollWidth > w) { const d = span.scrollWidth - w + 2; span.style.width = w + d + "px"; span.style.marginLeft = -d / 2 + "px"; }
  }
  // 同一张图的标签用同一个字级（原图的标签通常一样大）：先各自量，再全部用最小的那个
  function fitAll(box) {
    const spans = [...box.querySelectorAll(".fl-ov")];
    spans.forEach((s) => fit(s));
    const sizes = spans.map((s) => parseFloat(s.style.fontSize)).filter((v) => v > 0);
    if (sizes.length > 1) spans.forEach((s) => fit(s, Math.min(...sizes)));
  }
  const observer = window.ResizeObserver ? new ResizeObserver((entries) => entries.forEach((e) => fitAll(e.target))) : null;
  function scan() {
    PR.$$(".fig-tr-in").forEach((box) => {
      if (box.dataset.fit) return;
      box.dataset.fit = "1";
      if (observer) observer.observe(box);
      const img = box.querySelector("img");
      const go = () => fitAll(box);
      if (img && !img.complete) img.addEventListener("load", go, { once: true }); else go();
    });
  }
  const later = PR.debounce ? PR.debounce(scan, 50) : scan;
  PR.on("rendered", later);
  PR.on("block-rendered", later);
})(window.PR);
