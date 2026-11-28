// Controller: connects page events to the core modules and the view.
// The password only ever lives in the input field and in local variables.
// It is never stored (no localStorage, cookies or IndexedDB) and never sent anywhere.
import { analyze, MAX_LENGTH } from "./core/analyzer.js";
import { generatePassword } from "./core/generator.js";
import { els, renderResult, showNotice, setVisible } from "./ui/view.js";

export const IDLE_CLEAR_MS = 2 * 60 * 1000; // clear the field after 2 minutes without activity
export const CLIPBOARD_CLEAR_MS = 30 * 1000; // try to wipe a copied password after 30 seconds

let idleTimer;
let clipboardTimer;

function update() {
  if (els.input.value.length > MAX_LENGTH) els.input.value = els.input.value.slice(0, MAX_LENGTH);
  renderResult(analyze(els.input.value));
  resetIdle();
}

function clearAll(message) {
  els.input.value = "";
  setVisible(false);
  update();
  if (message) showNotice(message, 5000);
}

function resetIdle() {
  clearTimeout(idleTimer);
  if (els.input.value) idleTimer = setTimeout(() => clearAll("Cleared after 2 minutes of inactivity."), IDLE_CLEAR_MS);
}

function chosenSets() {
  const opts = {};
  els.opts.forEach((box) => (opts[box.dataset.set] = box.checked));
  return opts;
}

els.input.maxLength = MAX_LENGTH;
// Pressing Enter must never submit the password anywhere
document.getElementById("pw-form").addEventListener("submit", (e) => e.preventDefault());
els.input.addEventListener("input", update);
els.toggle.addEventListener("click", () => setVisible(els.input.type === "password"));
els.clearBtn.addEventListener("click", () => clearAll("Cleared."));

els.genLength.addEventListener("input", () => (els.genLengthOut.textContent = els.genLength.value));
els.genBtn.addEventListener("click", () => {
  try {
    els.input.value = generatePassword(Number(els.genLength.value), chosenSets());
    setVisible(true);
    update();
  } catch (err) {
    showNotice(err.message, 4000);
  }
});

els.copyBtn.addEventListener("click", async () => {
  const value = els.input.value;
  if (!value) return showNotice("Nothing to copy yet.", 3000);
  try {
    await navigator.clipboard.writeText(value);
    showNotice("Copied. The clipboard will be cleared in 30 seconds.", 5000);
    clearTimeout(clipboardTimer);
    clipboardTimer = setTimeout(() => navigator.clipboard.writeText("").catch(() => {}), CLIPBOARD_CLEAR_MS);
  } catch {
    showNotice("Copy was blocked by the browser. Select the text and copy it yourself.", 5000);
  }
});

// Wipe the field when the tab is hidden for a while or the page is being left
window.addEventListener("pagehide", () => (els.input.value = ""));

update();
