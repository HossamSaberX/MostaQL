---
name: تنبيهات مستقل
colors:
  paper: "#FAF7EF"
  surface: "#FFFEF9"
  ink: "#133B34"
  accent: "#B63A22"
  muted: "#50655E"
  dark-paper: "#10231F"
  dark-surface: "#1A342E"
  dark-ink: "#FAF3E2"
  dark-accent: "#FF9378"
typography:
  headline:
    fontFamily: "Noto Naskh Arabic"
    fontWeight: 700
  body:
    fontFamily: "Readex Pro"
    fontWeight: 400
---

# تنبيهات مستقل

An alert is a short letter about a project worth opening. Put the title and the reason it reached the reader together. Use that same order in the example, browser, email and Telegram.

## Identity

The folded letter has two diamond dots from ت. Use the vector in `backend/static/letter.svg` beside the Arabic name, the small PNG for browser icons, `mail-mark.png` for email and the wide `share.png` only on the public homepage. The postmark belongs on the sample alert. The wordmark stays legible when images are unavailable.

The header uses a double rule. The form uses thin dividers and rows. Reserve the layered paper and envelope for the example. Status pages keep the header, a clear outcome and the action that resolves it. An existing subscriber can reach management directly.

## Reading and interaction

* Keep the page Arabic and RTL. Use Noto Naskh Arabic for the masthead, page titles and project headlines. Use Readex Pro for instructions, facts, labels and controls. The WOFF2 files and their licenses live in `backend/static/fonts/`. Email uses available Arabic fallback fonts.
* Use warm paper and deep green ink by day. Dark mode keeps a green ground and ivory text. Vermilion indicates an action, the reason a project matched or a selected control. Pair any status color with text. Keep visible native keyboard focus and honor reduced motion and forced colors.
* On desktop the choices sit on the right and a sample on the left. On a phone show choices first. Allow the reader to skip the example, and keep the sample useful if they stay. When a category changes, describe the most recent choice. Label the example clearly, keep it local and never put a person's email in it.
* The main settings form saves on request. Client and connection changes happen separately. Show outstanding edits after changing account status. A selected delivery method is ready only when its prerequisites are met and alerts are running.
* Keep project titles intact. Isolate Latin names, email, URLs, percentage values and whole budget ranges. Preserve zero amounts and omit unavailable facts. A followed client's project takes priority. Explain that exception before the reader saves the client.

## Status and overlays

Use deep green for success and a separate red for destructive actions. The pause dialog uses a dark green backdrop at 60% opacity. Keep cancel first in the focus order.

## Shared sources

Use `backend/services/messages.py` for the name, actions, counts, fact labels and match reasons. The Jinja environment exposes those helpers to the web. The renderer for email pairs HTML with plain text. Telegram uses text and links in the same order. Keep the sender recognizable without relying on an icon.

For input rules, delivery windows and status transitions, see the [data map](docs/work/2026-12-12-identity/data-map.md). When a static asset changes, bump `ASSET_VERSION` in `backend/templating.py`.
