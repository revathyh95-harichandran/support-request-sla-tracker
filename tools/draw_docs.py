"""Draw docs/architecture.png and docs/screenshots/before-after.png.

Usage: python tools/draw_docs.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.image import imread
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
NAVY, INK, GREY, LINE = "#1F3A5F", "#1B1F24", "#5B6575", "#C9D1DC"
FILL = {"in": "#EAF1FB", "flow": "#FFF4E5", "data": "#EAF6EE", "use": "#F3EDF9"}


def box(ax, x, y, w, h, title, sub="", kind="flow"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=FILL[kind], ec=LINE, lw=1.2))
    ax.text(x + w / 2, y + h / 2 + (0.13 if sub else 0), title, ha="center", va="center",
            fontsize=10.5, color=INK, weight="bold")
    if sub:
        ax.text(x + w / 2, y + h / 2 - 0.2, sub, ha="center", va="center", fontsize=8.5, color=GREY)


def arrow(ax, a, b, text="", rad=0.0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=12, lw=1.2, color=GREY,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=2, shrinkB=2))
    if text:
        ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.12, text, ha="center", fontsize=8, color=GREY)


def architecture() -> None:
    fig, ax = plt.subplots(figsize=(12, 6.2), dpi=160)
    ax.set_xlim(0, 12); ax.set_ylim(0, 6.2); ax.axis("off")
    ax.text(0.2, 5.9, "Support Request SLA Tracker", fontsize=15, weight="bold", color=NAVY)
    ax.text(0.2, 5.6, "Microsoft Power Platform · SharePoint lists · standard connectors only",
            fontsize=9.5, color=GREY)

    box(ax, 0.2, 3.9, 2.2, 0.9, "Intake mailbox", "email with [Support]", "in")
    box(ax, 3.0, 3.9, 2.6, 0.9, "Flow 1 · Intake", "routing rules → category, priority", "flow")
    box(ax, 3.0, 2.55, 2.6, 0.9, "Config lists", "RoutingRules · SlaMatrix ·\nCategoryOwners · Settings", "data")
    box(ax, 6.3, 3.9, 2.3, 0.9, "Tickets list", "SharePoint", "data")
    box(ax, 9.3, 4.65, 2.5, 0.75, "Flow 2 · Assignment", "email to owner", "flow")
    box(ax, 9.3, 3.7, 2.5, 0.75, "Flow 3 · Hourly", "reminder 75 % · escalation", "flow")
    box(ax, 9.3, 2.75, 2.5, 0.75, "Flow 4 · On change", "first response · close", "flow")
    box(ax, 5.2, 0.6, 2.6, 0.95, "My tickets app", "Power Apps canvas", "use")
    box(ax, 8.6, 0.6, 3.2, 0.95, "Weekly status", "Power BI · refresh daily 07:00", "use")

    arrow(ax, (2.4, 4.35), (3.0, 4.35))
    arrow(ax, (4.3, 3.45), (4.3, 3.9), "", 0)
    arrow(ax, (5.6, 4.35), (6.3, 4.35), "ticket +\nowner + due")
    arrow(ax, (8.6, 4.55), (9.3, 5.0))
    arrow(ax, (8.6, 4.35), (9.3, 4.07))
    arrow(ax, (8.6, 4.15), (9.3, 3.15))
    arrow(ax, (7.0, 3.9), (6.5, 1.55), "status, notes")
    arrow(ax, (7.9, 3.9), (9.6, 1.55), "read")
    ax.text(0.2, 0.25, "Business hours Mon–Fri 09–17 Europe/Berlin · SLA High 4 h, Medium 8 h, Low 24 h "
            "(business hours) · reminder at 75 %", fontsize=8.5, color=GREY)
    out = ROOT / "docs" / "architecture.png"
    fig.savefig(out, bbox_inches="tight", facecolor="white"); plt.close(fig)
    print(out)


def before_after() -> None:
    fig = plt.figure(figsize=(14, 4.6), dpi=150)
    left = fig.add_axes([0.0, 0.0, 0.29, 1.0]); left.axis("off")
    left.set_xlim(0, 10); left.set_ylim(0, 10)
    left.text(0.4, 9.3, "Before", fontsize=16, weight="bold", color="#9A3B3B")
    left.text(0.4, 8.7, "shared inbox + weekly Excel by hand", fontsize=10, color=GREY)
    mails = [("Price for M8 bolts?", "3 days ago"), ("RE: RE: order change", "2 days ago"),
             ("Certificate missing!!", "yesterday"), ("Where is SO-41005?", "today"),
             ("Invoice wrong", "today")]
    for i, (s, t) in enumerate(mails):
        y = 7.7 - i * 0.75
        left.add_patch(FancyBboxPatch((0.4, y - 0.25), 9.0, 0.6, boxstyle="round,pad=0.02", fc="#F7F7F7", ec=LINE))
        left.text(0.7, y + 0.05, s, fontsize=9.5, color=INK, va="center")
        left.text(9.1, y + 0.05, t, fontsize=8.5, color=GREY, va="center", ha="right")
    left.text(0.4, 3.3, "Who owns it?  How old is it?  Is a promise\nabout to be broken?  Nobody can see.",
              fontsize=10, color=INK)
    left.text(0.4, 1.6, "Weekly status: 11 manual steps in Excel", fontsize=10.5, weight="bold", color="#9A3B3B")
    left.text(0.4, 1.0, "(docs/weekly_status.md)", fontsize=8.5, color=GREY)

    arr = fig.add_axes([0.29, 0.0, 0.03, 1.0]); arr.axis("off")
    arr.text(0.5, 0.5, "→", fontsize=34, ha="center", va="center", color=NAVY)

    right = fig.add_axes([0.32, 0.0, 0.68, 1.0]); right.axis("off")
    right.set_xlim(0, 10); right.set_ylim(0, 10)
    right.text(0.2, 9.3, "After", fontsize=16, weight="bold", color="#2F6B45")
    right.text(0.2, 8.7, "tickets with owner, priority and due time + live dashboard", fontsize=10, color=GREY)
    right.text(0.2, 0.35, "Weekly status: 0 manual steps, refreshed every morning", fontsize=10.5,
               weight="bold", color="#2F6B45")
    app = imread(ROOT / "app" / "screenshots" / "my-tickets.png")
    dash = imread(ROOT / "docs" / "screenshots" / "powerbi-dashboard.png")
    a1 = fig.add_axes([0.325, 0.1, 0.32, 0.72]); a1.imshow(app); a1.axis("off")
    a2 = fig.add_axes([0.66, 0.1, 0.335, 0.72]); a2.imshow(dash); a2.axis("off")
    out = ROOT / "docs" / "screenshots" / "before-after.png"
    fig.savefig(out, facecolor="white"); plt.close(fig)
    print(out)


if __name__ == "__main__":
    architecture()
    before_after()
