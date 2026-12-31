// The way from an article to the App Store, on every guide and place.
// Loaded by js/analytics.js, so new articles get it without any markup.
//
//   Phones     a slim bar at the bottom once the reader has scrolled a little.
//              It steps aside while an App Store button of the article is on
//              screen, and closes with its x. iPhone: App Store. Android: the
//              early test on the top page (the App Store is no use there).
//   Computers  a small card with a QR code, in the empty right margin only.
//   Instagram, Facebook and TikTok on iPhone
//              their built-in browsers have been reported to swallow App Store
//              links (developer.apple.com/forums/thread/840249). If the store
//              has not opened shortly after a press, say how to get there.
//              This part runs on the top page too.
//
// Counting stays in js/analytics.js: these are ordinary App Store links with a
// data-td-button name, and they use the article's own ct. Nothing is stored.
// The bar lies over the page, so nothing the reader is looking at moves.

const ua = navigator.userAgent;
const isAndroid = /Android/i.test(ua);
const isIos = /iPhone|iPod|iPad/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
const isArticle = /\/(guides|places)\//.test(location.pathname) && !!document.querySelector("main.doc .wrap.narrow");
const isGuide = isArticle && /\/guides\//.test(location.pathname);
const root = new URL("../", import.meta.url);
const STORE = "https://apps.apple.com/app/apple-store/id6840333999?pt=128861493&ct=site&mt=8";

const CSS = `
.ga-bar,.ga-card,.ga-help{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;color:#1d1a17;background:#fffdf9;-webkit-font-smoothing:antialiased;box-sizing:border-box}
.ga-bar *,.ga-card *,.ga-help *{box-sizing:border-box}
.ga-bar{position:fixed;left:0;right:0;bottom:0;z-index:20;display:flex;align-items:center;gap:12px;padding:10px 4px calc(10px + env(safe-area-inset-bottom)) 16px;border-top:1px solid rgba(29,26,23,.12);box-shadow:0 -6px 24px rgba(29,26,23,.1);transform:translateY(110%);visibility:hidden;transition:transform .25s ease,visibility .25s}
.ga-bar.on{transform:none;visibility:visible}
.ga-bar img{width:50px;height:50px;flex:none;border-radius:5px;box-shadow:0 1px 5px rgba(0,0,0,.22)}
.ga-text{flex:1 1 auto;min-width:0;font-size:15px;line-height:1.25;font-weight:700}
.ga-text b{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:3;overflow:hidden}
.ga-text small{display:block;margin-top:2px;font-size:13px;font-weight:500;color:#5d544a}
.ga-get{flex:none;display:inline-flex;align-items:center;min-height:44px;padding:0 20px;border-radius:999px;background:#c23b2b;color:#fff;font-size:16px;font-weight:700;text-decoration:none}
.ga-x{flex:none;width:40px;height:44px;padding:0;border:0;background:none;color:#5d544a;font-size:22px;line-height:1;cursor:pointer}
.ga-card{position:fixed;right:20px;bottom:20px;z-index:20;width:196px;padding:16px;border:1px solid rgba(29,26,23,.12);border-radius:18px;box-shadow:0 14px 34px rgba(50,32,10,.16);text-align:center;opacity:0;visibility:hidden;transition:opacity .25s ease,visibility .25s}
.ga-card.on{opacity:1;visibility:visible}
.ga-card img.stamp{width:72px;height:72px;margin:2px auto 10px;display:block;border-radius:6px;box-shadow:0 2px 8px rgba(0,0,0,.22)}
.ga-card b{display:block;font-size:15px;line-height:1.3;text-wrap:balance}
.ga-card img.qr{display:block;width:132px;height:132px;margin:10px auto 8px;border-radius:8px;background:#fff}
.ga-card small{display:block;font-size:13px;line-height:1.35;color:#5d544a}
.ga-card .ga-x{position:absolute;top:0;right:0}
.ga-help{position:fixed;left:12px;right:12px;bottom:calc(12px + env(safe-area-inset-bottom));z-index:30;max-width:460px;margin:0 auto;padding:18px 18px 16px;border-radius:18px;box-shadow:0 0 0 1px rgba(29,26,23,.1),0 18px 50px rgba(0,0,0,.35);font-size:16px;line-height:1.4}
.ga-help b{display:block;padding-right:36px;font-size:18px}
.ga-help p{margin:6px 0 14px}
.ga-help .ga-x{position:absolute;top:6px;right:6px}
.ga-help button.copy{width:100%;min-height:48px;border:0;border-radius:12px;background:#1d1a17;color:#fff;font:inherit;font-weight:700;cursor:pointer}
.ga-bar :focus-visible,.ga-card :focus-visible,.ga-help :focus-visible{outline:3px solid #1d1a17;outline-offset:2px}
.ga-near{margin:28px 0;padding:18px;border:1px solid rgba(29,26,23,.14);border-radius:18px;background:#fffdf9;color:#1d1a17;box-sizing:border-box}
.ga-near .row{display:flex;gap:8px;margin:0 0 12px}
.ga-near .row img{width:56px;height:56px;margin:0;border-radius:6px;box-shadow:0 1px 5px rgba(0,0,0,.2)}
.ga-near b{display:block;font-size:19px;line-height:1.3}
.ga-near p{margin:6px 0 14px;font-size:16px;line-height:1.5}
.ga-near .ga-get{min-height:48px}
.ga-near a.ga-get,.ga-near a.ga-get:visited{color:#fff;text-decoration:none}
.ga-near small{display:block;margin-top:8px;font-size:13px;color:#5d544a}
.ga-near a:focus-visible{outline:3px solid #1d1a17;outline-offset:2px}
@media (prefers-reduced-motion:reduce){.ga-bar,.ga-card{transition:none}}
@media print{.ga-bar,.ga-card,.ga-help,.ga-near{display:none}}
`;

function el(tag, attrs, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) node.setAttribute(k, v);
  node.append(...children);
  return node;
}

let styled = false;
function style() {
  if (styled) return;
  styled = true;
  document.head.append(el("style", {}, CSS));
}

function closeButton(onClose) {
  const x = el("button", { type: "button", class: "ga-x", "aria-label": "Close" }, "\u00d7");
  x.addEventListener("click", onClose);
  return x;
}

// What the reader gets here: the stamp of this very place, or, in a guide, the
// stamp of the first place it links to.
// The places a guide links to, each once.
function linkedPlaces() {
  return Array.from(new Set(Array.from(document.querySelectorAll('main a[href*="places/"]'))
    .map((a) => (/\/places\/([a-z0-9-]+)\.html$/.exec(new URL(a.href).pathname) || [])[1]).filter(Boolean)));
}

// What a guide offers. People come to a guide for hours, routes and dates, so
// it offers the map. Until 2026-12-31 it offered a stamp, and none of the 218
// readers of 25 to 31 December pressed it.
function guideWords(n) {
  if (n >= 3) return { title: "Which of these are near you?", text: `All ${n} places linked in this guide are on one map in GosyuinMap, an iPhone app. It shows where you are, and the way there.` };
  if (n) return { title: "What else is nearby?", text: "GosyuinMap, an iPhone app, shows the shrines and temples around you on one map, and the way there." };
  return { title: "Shrines and temples near you", text: "GosyuinMap, an iPhone app, has 1,000+ of them on one map. It shows where you are, and the way there." };
}

function offer() {
  const stamp = document.querySelector(".place-stamp img");
  const h1 = document.querySelector("main.doc h1");
  if (stamp && h1) return { image: stamp.src, title: `Collect the ${h1.textContent.replace(/\s*\(.*$/, "").trim()} stamp` };
  const place = Array.from(document.querySelectorAll('main a[href*="places/"]'))
    .map((a) => /\/places\/([a-z0-9-]+)\.html$/.exec(new URL(a.href).pathname)).find(Boolean);
  const file = place ? `places/img/${place[1]}-stamp.webp` : "images/lp/stamp-sensoji.webp";
  return { image: new URL(file, root).href, title: isGuide ? guideWords(linkedPlaces().length).title : "Each place has its own stamp" };
}

function stampImage(src, size) {
  const img = el("img", { class: "stamp", src, alt: "", width: size, height: size });
  img.addEventListener("error", () => { img.src = new URL("images/lp/stamp-sensoji.webp", root).href; }, { once: true });
  return img;
}

// Shown once the reader has started to read, hidden while the article's own
// App Store button is on screen.
function showWhileReading(node) {
  let scrolled = false, ownButton = false, closed = false;
  const update = () => node.classList.toggle("on", scrolled && !ownButton && !closed);
  const onScroll = () => { scrolled = scrollY > 300; update(); };
  addEventListener("scroll", onScroll, { passive: true });
  const own = document.querySelectorAll("main .store-badge, main .store-badge-like");
  if (own.length && "IntersectionObserver" in window) {
    const seen = new Set();
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => (e.isIntersecting ? seen.add(e.target) : seen.delete(e.target)));
      ownButton = seen.size > 0;
      update();
    });
    own.forEach((a) => io.observe(a));
  }
  onScroll();
  return () => { closed = true; update(); };
}

function addBar() {
  const { image, title } = offer();
  const own = document.querySelector('main a[href*="apps.apple.com"]');
  const get = isAndroid
    ? el("a", { class: "ga-get", "data-td-button": "article_bar_android", href: new URL("#android", root).href }, "Join")
    : el("a", { class: "ga-get", "data-td-button": "article_bar", href: own ? own.href : STORE, "aria-label": "Get GosyuinMap on the App Store" }, "Get");
  const bar = el("div", { class: "ga-bar", role: "complementary", "aria-label": "GosyuinMap app" },
    stampImage(image, 50),
    el("div", { class: "ga-text" }, el("b", {}, title), el("small", {}, isAndroid ? "Free, early Android test" : isGuide ? "See the map. Free iPhone app" : "Free iPhone app, no ads")),
    get);
  let close;
  bar.append(closeButton(() => { close(); document.body.style.paddingBottom = ""; }));
  document.body.append(bar);
  document.body.style.paddingBottom = "72px"; // so the footer can be read above the bar
  close = showWhileReading(bar);
}

function addCard() {
  const { image, title } = offer();
  const card = el("div", { class: "ga-card", role: "complementary", "aria-label": "GosyuinMap app" });
  let close;
  card.append(closeButton(() => close()));
  card.append(
    stampImage(image, 72),
    el("b", {}, title),
    el("img", { class: "qr", src: new URL("images/lp/qr-get-article.svg", root).href, alt: "QR code: get GosyuinMap on your phone", width: "132", height: "132" }),
    el("small", {}, "In the free iPhone app. Scan with your camera."));
  document.body.append(card);
  close = showWhileReading(card);
}

// The same offer inside a guide, right after its short answer. Only where it is
// still below the screen, so nothing the reader is looking at moves.
function addNear() {
  const main = document.querySelector("main.doc .wrap.narrow");
  const spots = [];
  const answer = main.querySelector(".callout");
  if (answer) spots.push(answer.nextElementSibling);
  spots.push(...Array.from(main.querySelectorAll(":scope > h2")).slice(1, 4));
  const spot = spots.find((s) => s && s.parentElement === main && s.getBoundingClientRect().top > innerHeight);
  if (!spot) return;
  const places = linkedPlaces();
  const { title, text } = guideWords(places.length);
  const own = document.querySelector('main a[href*="apps.apple.com"]');
  const box = el("aside", { class: "ga-near", "aria-label": "GosyuinMap app" });
  if (places.length) {
    const row = el("div", { class: "row", "aria-hidden": "true" });
    places.slice(0, 4).forEach((slug) => {
      const img = el("img", { src: new URL(`places/img/${slug}-stamp.webp`, root).href, alt: "", width: "56", height: "56" });
      img.addEventListener("error", () => img.remove(), { once: true });
      row.append(img);
    });
    box.append(row);
  }
  box.append(el("b", {}, title), el("p", {}, text),
    isAndroid
      ? el("a", { class: "ga-get store-badge-like", "data-td-button": "guide_near_android", href: new URL("#android", root).href }, "Join the Android test")
      : el("a", { class: "ga-get store-badge-like", "data-td-button": "guide_near", href: own ? own.href : STORE }, "Get the map app"),
    el("small", {}, isAndroid ? "Free. The Android app is in an early test." : "Free on the App Store. iPhone, iOS 26 or later."));
  spot.before(box);
}

if (isArticle) {
  if (isIos || isAndroid) { style(); if (isGuide) addNear(); addBar(); }
  // The card needs a margin of its own: the text is 720px wide at most.
  else if (matchMedia("(min-width:1180px) and (min-height:560px)").matches) { style(); addCard(); }
}

// Built-in browsers on iPhone: help when the App Store did not open.
if (isIos && /Instagram|FBAN|FBAV|TikTok|musical_ly|Bytedance/i.test(ua)) {
  document.addEventListener("click", (event) => {
    const a = event.target.closest && event.target.closest('a[href*="apps.apple.com"]');
    if (!a) return;
    let left = false;
    const leave = () => { left = true; };
    addEventListener("pagehide", leave, { once: true });
    const hidden = () => { if (document.hidden) left = true; };
    document.addEventListener("visibilitychange", hidden);
    setTimeout(() => {
      document.removeEventListener("visibilitychange", hidden);
      if (!left && !document.hidden) help(a.href);
    }, 2000);
  });
}

function help(href) {
  if (document.querySelector(".ga-help")) return;
  style();
  const copy = el("button", { type: "button", class: "copy" }, "Copy the App Store link");
  copy.addEventListener("click", () => {
    const done = () => { copy.textContent = "Copied. Paste it in Safari"; };
    if (navigator.clipboard) navigator.clipboard.writeText(href).then(done, () => { copy.textContent = href; });
    else copy.textContent = href;
  });
  const box = el("div", { class: "ga-help", role: "alert" },
    el("b", {}, "App Store didn't open?"),
    el("p", {}, "This app's browser can block it. Open the menu in the corner (\u22ef), then choose the external browser or Safari."),
    copy);
  box.append(closeButton(() => box.remove()));
  document.body.append(box);
}
