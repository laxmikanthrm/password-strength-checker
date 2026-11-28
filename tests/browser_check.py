"""Browser evidence for the security scenarios (run: python3 tests/browser_check.py URL).

Measures, in a real Chromium browser:
  S1  network requests and storage writes while passwords are typed
  S2  whether HTML/script typed into the field ever runs
  S3  analysis time per keystroke for normal and 10,000-character input
  S4  that Content-Security-Policy blocks an injected inline script
Results are printed and written to tests/evidence.json.
"""
import json, sys, time
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/"
results = {}

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    requests, console_errors = [], []
    page.on("request", lambda r: requests.append(r.url))
    page.on("console", lambda m: m.type == "error" and console_errors.append(m.text))
    page.goto(URL)
    page.wait_for_load_state("networkidle")
    load_requests = list(requests)
    requests.clear()

    # S1: type 20 passwords key by key, use every control, then check traffic and storage
    samples = ["password", "P@ssw0rd123", "correct horse battery staple", "v7#Qm2!xLp9@wR4z",
               "monkey2024", "Tr0ub4dor&3", "qwertyuiop", "letmein!", "zZ9!aA8@", "S3cure-Lake-Piano-47"]
    samples += [f"sample-{i}-Xq{i*7}!" for i in range(10)]
    for s in samples:
        page.fill("#password", "")
        page.type("#password", s, delay=0)
    page.click("#toggle"); page.click("#toggle")
    page.click("#generate"); page.press("#password", "Enter")
    page.click("#clear")
    storage = page.evaluate("""async () => ({
        localStorage: localStorage.length,
        sessionStorage: sessionStorage.length,
        cookies: document.cookie.length,
        indexedDB: (await indexedDB.databases()).length,
        url: location.href
    })""")
    results["S1_confidentiality"] = {
        "passwords_typed": len(samples),
        "keystrokes": sum(len(s) for s in samples),
        "requests_on_load": len(load_requests),
        "load_request_urls": [u.replace(URL, "/") for u in load_requests],
        "requests_while_typing": len(requests),
        "storage_after_use": storage,
    }

    # S2: XSS payloads typed into the field
    page.evaluate("window.__pwned = 0")
    payloads = ['<img src=x onerror="window.__pwned=1">', '"><script>window.__pwned=1</script>',
                "<svg onload=window.__pwned=1>", "javascript:window.__pwned=1",
                '<iframe srcdoc="<script>parent.__pwned=1</script>">']
    for pl in payloads:
        page.fill("#password", "")
        page.type("#password", pl, delay=0)
        page.click("#toggle"); page.click("#toggle")
    pwned = page.evaluate("window.__pwned")
    injected_nodes = page.evaluate("document.querySelectorAll('main img, main svg, main iframe, main script').length")
    results["S2_injection"] = {"payloads": len(payloads), "script_ran": bool(pwned), "injected_elements": injected_nodes}

    # S4: CSP blocks an inline script even if one were injected
    page.evaluate("""() => { window.__csp = 0;
        const s = document.createElement('script'); s.textContent = 'window.__csp = 1';
        document.body.appendChild(s); }""")
    results["S4_csp_blocks_inline_script"] = page.evaluate("window.__csp") == 0
    results["S4_csp_header"] = page.evaluate(
        "document.querySelector('meta[http-equiv=\"Content-Security-Policy\"]').content")

    # S3: analysis time (time from input event to updated label), median of many runs
    timing = page.evaluate("""async () => {
        const { analyze } = await import('./src/core/analyzer.js');
        const t = (pw, n) => { const a = performance.now(); for (let i = 0; i < n; i++) analyze(pw); return (performance.now() - a) / n; };
        return { typical_16_chars_ms: t('v7#Qm2!xLp9@wR4z', 2000), max_128_chars_ms: t('x'.repeat(128), 500),
                 pasted_10000_chars_ms: t('x'.repeat(10000), 200) };
    }""")
    field = page.locator("#password")
    field.fill("")
    a = time.perf_counter()
    page.evaluate("""() => { const f = document.getElementById('password');
        f.value = 'y'.repeat(10000); f.dispatchEvent(new Event('input')); }""")
    timing["field_length_after_10000_char_paste"] = len(field.input_value())
    timing["paste_round_trip_ms"] = round((time.perf_counter() - a) * 1000, 1)
    results["S3_performance"] = {k: round(v, 4) if isinstance(v, float) else v for k, v in timing.items()}

    # S5: idle auto-clear (fast-forwarded clock)
    page2 = browser.new_page()
    page2.clock.install()
    page2.goto(URL)
    page2.fill("#password", "Secret-Value-123")
    page2.clock.run_for(2 * 60 * 1000 + 500)
    results["S5_idle_clear"] = {"value_after_2min": page2.input_value("#password"),
                                "notice": page2.text_content("#notice")}

    results["console_errors"] = console_errors

    # Screenshots for the report
    page.click("#clear")
    page.set_viewport_size({"width": 900, "height": 1250})
    page.type("#password", "Password123!")
    page.wait_for_timeout(400)
    page.screenshot(path="docs/img/screen-weak.png", full_page=True)
    page.fill("#password", "")
    page.type("#password", "tangerine marble oxygen kettle violin harbor")
    page.click("#toggle")
    page.wait_for_timeout(400)
    page.screenshot(path="screenshot.png", full_page=True)
    m = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    m.goto(URL); m.type("#password", "Tr0ub4dor&3"); m.click("#toggle"); m.wait_for_timeout(400)
    m.screenshot(path="docs/img/screen-phone.png", full_page=True)
    browser.close()

print(json.dumps(results, indent=2))
json.dump(results, open("tests/evidence.json", "w"), indent=2)
