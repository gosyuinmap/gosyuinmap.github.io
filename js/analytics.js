// Visit counts for this website, sent to TelemetryDeck (the same service and
// App ID as the app; every signal type here starts with "web.").
// Signals and their values: docs/specs/analytics.md, "The website".
// Disclosed in privacy.html, section 7 "This Website".
//
//   web.pageview        every page: path, referrer host (never the full
//                       address), ct / utm_source / utm_campaign if present,
//                       browser language, device and source (below).
//   web.appstore_click  an App Store link pressed: page, button, source.
//   web.android_tester_click  the Android tester group link pressed: page,
//                       button, the arrival ct, source.
//   web.experience_click  a GetYourGuide (affiliate) link pressed: page,
//                       button, the arrival ct, source.
//
// device is on every signal too: iphone, ipad, android, computer or other. The
// app is for iPhone, so this says how many readers could use it at all.
//
// source is where the visit came from. It is on every signal and never empty,
// so no visit is left as plain "direct":
//   link_<ct>       a tagged link of ours (link_yt_1224)
//   utm_<source>    a link tagged by someone else (utm_chatgpt.com)
//   site_<host>     another site (site_www.google.com)
//   app_<name>      no tag and no site, opened inside an app (app_instagram)
//   automated       a program, not a person: the browser says so itself
//   internal        from this site, in a new tab, first source not known
//   reopened        an old tab loaded again
//   unknown         none of the above: address typed, a bookmark, or an app
//                   or mail that does not say where the link was
// It is kept for the tab, so later pages and presses carry the first source.
//
// No cookies, no localStorage. A random id, the ct and the source live in
// sessionStorage only, so they are gone when the tab is closed. Of the browser
// name (user agent) only the app name, "automated" and the kind of device are sent, never the text
// itself: no fingerprinting, no IP handling by us.
//
// It also carries the campaign: a visitor who arrived with ?ct=x (a bio link,
// a post, the QR code of a shared picture) has that ct put on every App Store
// link, so App Store Connect credits the download to it. pt and mt stay.
// Apple takes at most 30 characters of ct, so longer ones are cut there.
//
// The SDK is TelemetryDeck's JavaScript SDK 2.0.4 (@telemetrydeck/sdk, MIT,
// js/telemetrydeck-LICENSE.txt), copied unchanged from the npm package
// (dist/telemetrydeck.js, sha256 aae317a2...0f) so the site loads nothing
// from anywhere else.

import TelemetryDeck from "./telemetrydeck-2.0.4.js";

const APP_ID = "01F18CC4-00BC-48FE-ACD5-BDFD01DF7A9C";
const CT = /^[a-z0-9_]{1,40}$/;
const TAG = /^[A-Za-z0-9_.-]{1,60}$/;

function session(key, make) {
  try {
    let value = sessionStorage.getItem(key);
    if (!value) {
      value = make();
      if (value) sessionStorage.setItem(key, value);
    }
    return value;
  } catch (e) {
    return make();
  }
}

function randomId() {
  if (crypto.randomUUID) return crypto.randomUUID();
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  return Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
}

const params = new URLSearchParams(location.search);
const pageCt = CT.test(params.get("ct") || "") ? params.get("ct") : "";

// The campaign the visitor arrived with: this page's ct, else the first one
// seen in this tab (a visitor who came to the top page with ?ct=x and then
// read a guide still carries x).
const arrivalCt = pageCt
  ? (() => { try { sessionStorage.setItem("td.ct", pageCt); } catch (e) {} return pageCt; })()
  : session("td.ct", () => "");

// Test mode: a local copy, or ?td_test=1 (kept for the rest of the tab, so
// a tester can click through the live site).
if (params.get("td_test") === "1") {
  try { sessionStorage.setItem("td.test", "1"); } catch (e) {}
}
const host = location.hostname;
const testMode =
  location.protocol === "file:" ||
  host === "localhost" || host === "127.0.0.1" || host === "[::1]" ||
  params.get("td_test") === "1" ||
  session("td.test", () => "") === "1";

// The SDK unchanged, except how its request goes out: with keepalive, so a
// signal sent as the visitor leaves for the App Store is not cut off, and as
// text/plain (the endpoint reads the same JSON), which needs no CORS
// preflight; a keepalive request with a preflight is not sent by every
// browser.
class WebTelemetryDeck extends TelemetryDeck {
  _post(body) {
    return fetch(this.target, {
      method: "POST",
      mode: "cors",
      keepalive: true,
      credentials: "omit",
      headers: { "Content-Type": "text/plain;charset=UTF-8" },
      body: JSON.stringify(body),
    });
  }
}

const visitor = session("td.visitor", randomId);
const td = new WebTelemetryDeck({ appID: APP_ID, clientUser: visitor, sessionID: visitor, testMode });

function send(type, payload) {
  return td.signal(type, payload).catch(() => {});
}

function pagePath() {
  return location.pathname.replace(/\/index\.html$/, "/") || "/";
}

function referrerHost() {
  if (!document.referrer) return "";
  try { return new URL(document.referrer).hostname; } catch (e) { return ""; }
}

function tag(name) {
  const value = params.get(name) || "";
  return TAG.test(value) ? value : "";
}

// A program says so in its user agent, or through navigator.webdriver (set by
// browsers under remote control). One that hides both is not caught here.
function isAutomated() {
  if (navigator.webdriver) return true;
  const ua = navigator.userAgent.replace(/cubot/gi, ""); // a phone maker
  return /bot\b|bot\/|crawl|spider|slurp|headless|lighthouse|phantomjs|facebookexternalhit|meta-external|inspectiontool/i.test(ua);
}

// Apps whose built-in browser puts the app's name in the user agent. Order
// matters: Messenger, Threads and Instagram also carry Facebook's marks.
const APPS = [
  ["threads", /Barcelona/],
  ["instagram", /Instagram/],
  ["messenger", /MessengerForiOS|Messenger\/|Orca-Android/],
  ["facebook", /FBAN|FBAV|FB_IAB/],
  ["tiktok", /TikTok|musical_ly|BytedanceWebview/i],
  ["x", /Twitter/],
  ["line", /\bLine\//],
  ["google_app", /\bGSA\//],
  ["pinterest", /Pinterest/],
  ["snapchat", /Snapchat/],
  ["linkedin", /LinkedInApp/],
  ["kakaotalk", /KAKAOTALK/],
  ["naver", /NAVER\(/],
  ["wechat", /MicroMessenger/],
];

function appName() {
  const found = APPS.find(([, mark]) => mark.test(navigator.userAgent));
  return found ? found[0] : "";
}

function reopened() {
  const nav = performance.getEntriesByType && performance.getEntriesByType("navigation")[0];
  return !!nav && (nav.type === "reload" || nav.type === "back_forward");
}

// One word, no model and no version. An iPad calls itself a Mac; the touch
// screen tells them apart.
function deviceKind() {
  const ua = navigator.userAgent;
  if (/iPhone|iPod/.test(ua)) return "iphone";
  if (/iPad/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1)) return "ipad";
  if (/Android/i.test(ua)) return "android";
  return /Windows NT|Macintosh|X11|CrOS|Linux/.test(ua) ? "computer" : "other";
}

function findSource() {
  if (isAutomated()) return "automated";
  if (pageCt) return "link_" + pageCt;
  if (tag("utm_source")) return "utm_" + tag("utm_source");
  const from = referrerHost();
  if (from && from !== location.hostname) return "site_" + from;
  // Nothing new on this page: the source the tab started with, if any.
  let first = "";
  try { first = sessionStorage.getItem("td.source") || ""; } catch (e) {}
  if (first) return first;
  if (appName()) return "app_" + appName();
  if (from) return "internal";
  return reopened() ? "reopened" : "unknown";
}

const source = findSource();
const device = deviceKind();
try { sessionStorage.setItem("td.source", source); } catch (e) {}

const pageview = { path: pagePath(), language: (navigator.language || "").slice(0, 12), device, source };
const ref = referrerHost();
if (ref) pageview.referrerHost = ref;
if (pageCt) pageview.ct = pageCt;
if (tag("utm_source")) pageview.utmSource = tag("utm_source");
if (tag("utm_campaign")) pageview.utmCampaign = tag("utm_campaign");
send("web.pageview", pageview);

// App Store links: put the arrival campaign on them, and count the press.

function isAppStore(a) {
  try { return new URL(a.href).hostname === "apps.apple.com"; } catch (e) { return false; }
}

const APPLE_CT_MAX = 30;

function carryCampaign(a) {
  if (!isAppStore(a)) return;
  const url = new URL(a.href);
  const now = url.searchParams.get("ct") || "";
  const ct = (arrivalCt || now).slice(0, APPLE_CT_MAX);
  if (!ct || ct === now) return;
  url.searchParams.set("ct", ct);
  a.href = url.toString();
}

function carryAll() {
  document.querySelectorAll('a[href*="apps.apple.com"]').forEach(carryCampaign);
}
carryAll();
// The top page fills its buttons' addresses in its own script; run again
// once the page has settled, in case they changed after this ran.
addEventListener("load", carryAll);

function buttonName(a) {
  const named = a.closest("[data-td-button]");
  if (named) return named.getAttribute("data-td-button");
  const box = a.closest("section, header, footer, aside, dl, div");
  return box && box.className ? String(box.className).split(" ")[0] : "link";
}

// Capture phase, so the signal leaves before the browser starts to navigate.
// The hashed id is already worked out by the page view, so the request
// starts within this click, and keepalive lets it finish after the page goes.
function isAndroidTest(a) {
  try { const u = new URL(a.href); return u.hostname === "groups.google.com" || (u.hostname === "play.google.com" && (u.pathname.startsWith("/apps/testing/") || u.searchParams.get("id") === "com.takumiyasuda.gosyuinmap")); } catch (e) { return false; }
}

function isExperience(a) {
  try { return new URL(a.href).hostname === "www.getyourguide.com"; } catch (e) { return false; }
}

document.addEventListener("click", (event) => {
  const a = event.target.closest && event.target.closest("a[href]");
  if (a && isExperience(a)) {
    const payload = { path: pagePath(), button: buttonName(a), device, source };
    if (arrivalCt) payload.ct = arrivalCt;
    send("web.experience_click", payload);
    return;
  }
  if (a && isAndroidTest(a)) {
    const payload = { path: pagePath(), button: buttonName(a), device, source };
    if (arrivalCt) payload.ct = arrivalCt;
    send("web.android_tester_click", payload);
    return;
  }
  if (!a || !isAppStore(a)) return;
  carryCampaign(a);
  const url = new URL(a.href);
  const payload = { path: pagePath(), button: buttonName(a), device, source };
  const ct = url.searchParams.get("ct");
  if (ct && CT.test(ct)) payload.ct = ct;
  send("web.appstore_click", payload);
}, true);

// The app bar, the QR card and the App Store help live in their own file. A
// failure there never stops the counting above.
import("./get-app.js").catch(() => {});
