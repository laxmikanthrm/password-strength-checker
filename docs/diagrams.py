"""Draws the context, component and deployment views (run: python3 docs/diagrams.py)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

BLUE, GREEN, GREY, RED, INK = "#dbeafe", "#dcfce7", "#f1f5f9", "#fee2e2", "#1f2937"


def box(ax, x, y, w, h, text, color=BLUE, dashed=False, size=10, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=color, ec=INK, lw=1.2, ls="--" if dashed else "-"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size,
            fontweight="bold" if bold else "normal", color=INK, wrap=True)


def arrow(ax, a, b, label="", color=INK, ls="-", off=(0, 0.12)):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14, color=color, lw=1.3, ls=ls))
    if label:
        ax.text((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], label, ha="center",
                fontsize=8.5, color=color, bbox=dict(fc="white", ec="none", pad=1))


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    return fig, ax


# Context view
fig, ax = canvas(9, 4.2)
box(ax, 0.3, 1.6, 1.8, 1.0, "User\n(checks or creates\na password)", GREY)
box(ax, 3.4, 1.3, 2.6, 1.6, "Password Strength\nChecker\n(runs in the browser)", BLUE, size=11, bold=True)
box(ax, 7.0, 2.6, 1.8, 1.0, "GitHub Pages\n(static host)", GREY)
box(ax, 6.85, 0.5, 2.1, 1.1, "Attacker\n(network sniffing,\nXSS, shoulder surfing)", RED, dashed=True)
arrow(ax, (2.1, 2.25), (3.4, 2.25), "types / pastes")
arrow(ax, (3.4, 1.85), (2.1, 1.85), "strength, tips", off=(0, -0.3))
arrow(ax, (7.0, 3.1), (6.0, 2.6), "HTML, CSS, JS\n(once, HTTPS)", off=(0.1, 0.2))
arrow(ax, (6.85, 1.05), (6.0, 1.6), "blocked by CSP,\nno data to steal", "#b91c1c", "--", off=(-0.75, -0.6))
ax.text(4.4, 0.05, "No back-end, no API, no storage: the password never leaves this box.",
        ha="center", fontsize=9, style="italic")
fig.savefig("docs/img/context.png", bbox_inches="tight"); plt.close(fig)

# Component view
fig, ax = canvas(9, 5.2)
ax.add_patch(FancyBboxPatch((0.2, 0.2), 8.6, 4.8, boxstyle="round,pad=0.02", fc="white", ec=INK, lw=1, ls="--"))
ax.text(0.4, 4.75, "Browser tab (Content-Security-Policy: self only, connect-src 'none')", fontsize=9, style="italic")
box(ax, 0.5, 3.2, 2.2, 1.1, "index.html + style.css\n(page, form, meter)", GREY)
box(ax, 3.4, 3.2, 2.2, 1.1, "ui/view.js\nView layer\n(textContent only)", BLUE)
box(ax, 6.3, 3.2, 2.2, 1.1, "main.js\nController\n(events, timers)", BLUE)
box(ax, 0.5, 0.6, 2.4, 1.3, "core/analyzer.js\nentropy, patterns,\nscore, crack time", GREEN)
box(ax, 3.3, 0.6, 2.4, 1.3, "core/blocklist.js\ncommon & breached\npasswords (bundled)", GREEN)
box(ax, 6.1, 0.6, 2.4, 1.3, "core/generator.js\ncrypto.getRandomValues\n(rejection sampling)", GREEN)
arrow(ax, (6.3, 3.75), (5.6, 3.75), "renderResult()")
arrow(ax, (3.4, 3.75), (2.7, 3.75), "updates DOM")
arrow(ax, (6.9, 3.2), (1.9, 1.9), "analyze(pw)", off=(0.6, 0.15))
arrow(ax, (7.3, 3.2), (7.3, 1.9), "generatePassword()", off=(0.75, 0))
arrow(ax, (2.9, 1.25), (3.3, 1.25))
ax.text(1.0, 2.35, "Core layer: pure functions,\nno DOM, network or storage", fontsize=8.5, color="#166534")
fig.savefig("docs/img/component.png", bbox_inches="tight"); plt.close(fig)

# Deployment view
fig, ax = canvas(9, 3.6)
box(ax, 0.2, 1.0, 2.2, 1.6, "Developer laptop\nVS Code, Git,\nnode --test,\nPlaywright", GREY)
box(ax, 3.2, 1.0, 2.4, 1.6, "GitHub\nrepo: main branch\n→ GitHub Pages\n(static files, HTTPS)", BLUE)
box(ax, 6.5, 1.0, 2.3, 1.6, "User device\nany modern browser\n(desktop or phone)\nall logic runs here", GREEN)
arrow(ax, (2.4, 1.8), (3.2, 1.8), "git push")
arrow(ax, (5.6, 1.8), (6.5, 1.8), "HTTPS GET\n7 static files")
ax.text(4.5, 0.4, "No server code, database or third-party scripts are deployed.", ha="center", fontsize=9, style="italic")
fig.savefig("docs/img/deployment.png", bbox_inches="tight"); plt.close(fig)
print("done")
