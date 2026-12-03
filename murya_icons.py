"""
murya_icons.py: real SVG icons for MURYA instead of emojis.

How it works (nothing else in app.py has to change):
  - Where text is shown as HTML (cards, chips, bubbles), each emoji is replaced by a small inline SVG picture.
  - Where text is shown as plain Streamlit text (captions, messages, headings), it becomes a Streamlit "Material" icon: :material/mic:
  - Buttons get the icon through their icon= setting; other widget labels simply lose the emoji.
  - Nothing is downloaded from the internet: the icons are drawn from the shapes written below.
  - To go back to emojis, set the secret or environment value  MURYA_ICONS=off  (or delete this file).

The shapes follow the design of the Lucide icon set (ISC licence, see NOTICE_ICONS.md). Each icon is 24 x 24 units, drawn with a 2-unit
round line. To use the official file for any icon, open it at lucide.dev, copy what is inside its <svg> tag, and paste it as that icon's text below.
"""
import base64
import re

# name -> (SVG shapes, Streamlit Material icon name)
ICONS = {
    "circle-check": ('<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>', "check_circle"),
    "hourglass": ('<path d="M5 22h14"/><path d="M5 2h14"/><path d="M17 22v-4.172a2 2 0 0 0-.586-1.414L12 12l-4.414 4.414A2 2 0 0 0 7 17.828V22"/>'
                  '<path d="M7 2v4.172a2 2 0 0 0 .586 1.414L12 12l4.414-4.414A2 2 0 0 0 17 6.172V2"/>', "hourglass_top"),
    "mic": ('<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" x2="12" y1="19" y2="22"/>', "mic"),
    "volume-2": ('<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/>', "volume_up"),
    "map-pin": ('<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>', "location_on"),
    "globe": ('<circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/>', "language"),
    "trash-2": ('<path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/>'
                '<line x1="10" x2="10" y1="11" y2="17"/><line x1="14" x2="14" y1="11" y2="17"/>', "delete"),
    "shield": ('<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>', "shield"),
    "type": ('<polyline points="4 7 4 4 20 4 20 7"/><line x1="9" x2="15" y1="20" y2="20"/><line x1="12" x2="12" y1="4" y2="20"/>', "text_fields"),
    "contrast": ('<circle cx="12" cy="12" r="10"/><path d="M12 18a6 6 0 0 0 0-12v12z"/>', "contrast"),
    "vote": ('<path d="m9 12 2 2 4-4"/><path d="M5 7c0-1.1.9-2 2-2h10a2 2 0 0 1 2 2v12H5V7z"/><path d="M22 19H2"/>', "how_to_vote"),
    "thumbs-up": ('<path d="M7 10v12"/><path d="M15 5.88 14 10h5.83a2 2 0 0 1 1.92 2.56l-2.33 8A2 2 0 0 1 17.5 22H4a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2h2.76a2 2 0 0 0 1.79-1.11L12 2a3.13 3.13 0 0 1 3 3.88Z"/>', "thumb_up"),
    "thumbs-down": ('<path d="M17 14V2"/><path d="M9 18.12 10 14H4.17a2 2 0 0 1-1.92-2.56l2.33-8A2 2 0 0 1 6.5 2H20a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-2.76a2 2 0 0 0-1.79 1.11L12 22a3.13 3.13 0 0 1-3-3.88Z"/>', "thumb_down"),
    "triangle-alert": ('<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>', "warning"),
    "lock": ('<rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>', "lock"),
    "check": ('<path d="M20 6 9 17l-5-5"/>', "check"),
    "save": ('<path d="M15.2 3a2 2 0 0 1 1.4.6l3.8 3.8a2 2 0 0 1 .6 1.4V19a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/>'
             '<path d="M17 21v-7a1 1 0 0 0-1-1H8a1 1 0 0 0-1 1v7"/><path d="M7 3v4a1 1 0 0 0 1 1h7"/>', "save"),
    "send": ('<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>', "send"),
    "eraser": ('<path d="m7 21-4.3-4.3c-1-1-1-2.5 0-3.4l9.6-9.6c1-1 2.5-1 3.4 0l5.6 5.6c1 1 1 2.5 0 3.4L13 21"/><path d="M22 21H7"/><path d="m5 11 9 9"/>', "cleaning_services"),
    "circle-x": ('<circle cx="12" cy="12" r="10"/><path d="m15 9-6 6"/><path d="m9 9 6 6"/>', "cancel"),
    "calendar": ('<path d="M8 2v4"/><path d="M16 2v4"/><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M3 10h18"/>', "calendar_month"),
    "refresh-cw": ('<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/>', "refresh"),
    "link": ('<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>', "link"),
    "heart": ('<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>', "favorite"),
    "pin": ('<path d="M12 17v5"/><path d="M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7a1 1 0 0 1 1-1 2 2 0 0 0 0-4H8a2 2 0 0 0 0 4 1 1 0 0 1 1 1z"/>', "push_pin"),
    "chart": ('<line x1="18" x2="18" y1="20" y2="10"/><line x1="12" x2="12" y1="20" y2="4"/><line x1="6" x2="6" y1="20" y2="14"/>', "bar_chart"),
    "phone": ('<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>', "call"),
    "pause": ('<rect x="14" y="4" width="4" height="16" rx="1"/><rect x="6" y="4" width="4" height="16" rx="1"/>', "pause"),
    "mail": ('<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>', "mail"),
    "wrench": ('<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>', "build"),
    "search": ('<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>', "search"),
    "image": ('<rect width="18" height="18" x="3" y="3" rx="2" ry="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"/>', "image"),
    "pencil": ('<path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/><path d="m15 5 4 4"/>', "edit"),
    "arrow-right": ('<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>', "arrow_forward"),
    "inbox": ('<polyline points="22 12 16 12 14 15 10 15 8 12 2 12"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>', "inbox"),
    "library": ('<path d="m16 6 4 14"/><path d="M12 6v14"/><path d="M8 8v12"/><path d="M4 4v16"/>', "local_library"),
    "flask": ('<path d="M10 2v7.527a2 2 0 0 1-.211.896L4.72 20.55a1 1 0 0 0 .9 1.45h12.76a1 1 0 0 0 .9-1.45l-5.069-10.127A2 2 0 0 1 14 9.527V2"/><path d="M8.5 2h7"/><path d="M7 16h10"/>', "science"),
    "database": ('<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5V19A9 3 0 0 0 21 19V5"/><path d="M3 12A9 3 0 0 0 21 12"/>', "database"),
    "file-text": ('<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/>', "receipt_long"),
    "message-circle": ('<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/>', "chat"),
    "bot": ('<path d="M12 8V4H8"/><rect width="16" height="12" x="4" y="8" rx="2"/><path d="M2 14h2"/><path d="M20 14h2"/><path d="M15 13v2"/><path d="M9 13v2"/>', "smart_toy"),
    "plus": ('<path d="M5 12h14"/><path d="M12 5v14"/>', "add"),
    "circle-help": ('<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>', "help"),
}

# emoji -> icon name
EMOJI = {
    "✅": "circle-check", "⏳": "hourglass", "🎤": "mic", "🎙": "mic", "🔊": "volume-2", "📍": "map-pin", "🌍": "globe",
    "🗑": "trash-2", "🛡": "shield", "🔠": "type", "◐": "contrast", "🗳": "vote", "👍": "thumbs-up", "👎": "thumbs-down",
    "⚠": "triangle-alert", "🔐": "lock", "🔒": "lock", "✓": "check", "💾": "save", "🚀": "send", "🧹": "eraser", "❌": "circle-x",
    "🗓": "calendar", "📅": "calendar", "🔄": "refresh-cw", "🔗": "link", "🙏": "heart", "📌": "pin", "📊": "chart", "📞": "phone",
    "⏸": "pause", "📨": "mail", "🛠": "wrench", "🔎": "search", "🖼": "image", "✏": "pencil", "➡": "arrow-right", "📥": "inbox",
    "📚": "library", "🧪": "flask", "🗄": "database", "🧾": "file-text", "💬": "message-circle", "🤖": "bot", "➕": "plus", "❓": "circle-help",
}
_EMOJI_RE = re.compile("(" + "|".join(sorted(map(re.escape, EMOJI), key=len, reverse=True)) + ")\uFE0F?")
_CACHE = {}

def svg_markup(name, color="#0b5d2e"):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="%s" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round">%s</svg>' % (color, ICONS[name][0]))

def html_icon(name, color="#0b5d2e"):
    """An inline picture of the icon. Decorative: hidden from screen readers (the words beside it carry the meaning)."""
    key = (name, color)
    if key not in _CACHE:
        uri = "data:image/svg+xml;base64," + base64.b64encode(svg_markup(name, color).encode()).decode()
        _CACHE[key] = f'<img class="ic" src="{uri}" alt="" aria-hidden="true">'
    return _CACHE[key]

def iconify_html(text):
    return _EMOJI_RE.sub(lambda m: html_icon(EMOJI[m.group(1)]), text)

def iconify_md(text):
    return _EMOJI_RE.sub(lambda m: ":material/%s:" % ICONS[EMOJI[m.group(1)]][1], text)

def strip_emoji(text):
    return re.sub(r"\s{2,}", " ", _EMOJI_RE.sub("", text)).strip()

def leading_icon(label):
    """(material icon name, rest of label) when the label starts with a known emoji, else (None, label)."""
    m = _EMOJI_RE.match(label.lstrip())
    return (ICONS[EMOJI[m.group(1)]][1], label.lstrip()[m.end():].strip()) if m else (None, label)

CSS = ("<style>img.ic{height:1.15em;width:1.15em;vertical-align:-0.2em;margin-right:.25em;}"
       ".hc-on img.ic, .stApp[data-hc='1'] img.ic{filter:brightness(0);}</style>")

def install(st, enabled=True):
    """Wrap the Streamlit functions MURYA uses so emojis become icons. Safe to call once per page run."""
    if not enabled or getattr(st, "_murya_icons", False):
        return False
    orig = {n: getattr(st, n) for n in ("markdown", "caption", "info", "success", "warning", "error", "button", "link_button",
                                        "download_button", "checkbox", "toggle", "radio", "expander", "tabs", "audio_input")
            if hasattr(st, n)}

    def md(body, *a, **k):
        if isinstance(body, str):
            body = iconify_html(body) if k.get("unsafe_allow_html") else iconify_md(body)
        return orig["markdown"](body, *a, **k)

    def text_fn(n):
        def w(body, *a, **k):
            return orig[n](iconify_md(body) if isinstance(body, str) else body, *a, **k)
        return w

    def button_fn(n):
        def w(label, *a, **k):
            if isinstance(label, str):
                name, rest = leading_icon(label)
                if name and "icon" not in k:
                    try:
                        return orig[n](rest, *a, icon=":material/%s:" % name, **k)
                    except TypeError:
                        pass
                label = strip_emoji(label)
            return orig[n](label, *a, **k)
        return w

    def label_fn(n):
        def w(label, *a, **k):
            return orig[n](strip_emoji(label) if isinstance(label, str) else label, *a, **k)
        return w

    def tabs_fn(labels, *a, **k):
        return orig["tabs"]([strip_emoji(x) if isinstance(x, str) else x for x in labels], *a, **k)

    st.markdown = md
    for n in ("caption", "info", "success", "warning", "error"):
        if n in orig: setattr(st, n, text_fn(n))
    for n in ("button", "link_button", "download_button"):
        if n in orig: setattr(st, n, button_fn(n))
    for n in ("checkbox", "toggle", "radio", "expander", "audio_input"):
        if n in orig: setattr(st, n, label_fn(n))
    if "tabs" in orig: st.tabs = tabs_fn
    st._murya_icons = True
    orig["markdown"](CSS, unsafe_allow_html=True)
    return True
