// View layer: the only module that touches the page. It turns an analysis result
// into DOM updates. All text is set with textContent, never innerHTML, so nothing
// a user types can be run as HTML or script.

const $ = (id) => document.getElementById(id);

export const els = {
  input: $("password"),
  toggle: $("toggle"),
  meter: $("meter"),
  meterBar: $("meter-bar"),
  label: $("strength-label"),
  bits: $("bits"),
  online: $("online-time"),
  offline: $("offline-time"),
  checks: $("checks"),
  problems: $("problems"),
  tips: $("tips"),
  notice: $("notice"),
  genLength: $("gen-length"),
  genLengthOut: $("gen-length-out"),
  genBtn: $("generate"),
  copyBtn: $("copy"),
  clearBtn: $("clear"),
  opts: document.querySelectorAll("[data-set]"),
};

function fillList(ul, items) {
  ul.replaceChildren(
    ...items.map((text) => {
      const li = document.createElement("li");
      li.textContent = text;
      return li;
    })
  );
}

export function renderResult(r) {
  const empty = r.length === 0;
  els.meter.dataset.score = empty ? "none" : String(r.score);
  els.meterBar.style.width = empty ? "0%" : `${(r.score + 1) * 20}%`;
  els.meter.setAttribute("aria-valuenow", empty ? "0" : String(r.score + 1));
  els.meter.setAttribute("aria-valuetext", empty ? "No password" : r.label);
  els.label.textContent = empty ? "Type a password to check it" : r.label;
  els.bits.textContent = empty ? "–" : `${r.bits} bits`;
  els.online.textContent = empty ? "–" : r.onlineTime;
  els.offline.textContent = empty ? "–" : r.offlineTime;

  els.checks.replaceChildren(
    ...r.checks.map((c) => {
      const li = document.createElement("li");
      li.className = c.passed ? "pass" : "fail";
      const mark = document.createElement("span");
      mark.className = "mark";
      mark.setAttribute("aria-hidden", "true");
      mark.textContent = c.passed ? "✓" : "✗";
      const text = document.createElement("span");
      text.textContent = c.label;
      const sr = document.createElement("span");
      sr.className = "visually-hidden";
      sr.textContent = c.passed ? " (met)" : " (not met)";
      li.append(mark, text, sr);
      return li;
    })
  );

  fillList(els.problems, r.problems);
  els.problems.hidden = r.problems.length === 0;
  fillList(els.tips, r.tips);
  showNotice(r.truncated ? "Only the first 128 characters are checked." : "");
}

let noticeTimer;
export function showNotice(text, ms = 0) {
  clearTimeout(noticeTimer);
  els.notice.textContent = text;
  if (ms && text) noticeTimer = setTimeout(() => (els.notice.textContent = ""), ms);
}

export function setVisible(visible) {
  els.input.type = visible ? "text" : "password";
  els.toggle.textContent = visible ? "Hide" : "Show";
  els.toggle.setAttribute("aria-pressed", String(visible));
}
