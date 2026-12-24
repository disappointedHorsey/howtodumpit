"""City-guide page furniture (12/24/2026):
contents index, split title, section icons, quick-answer cards and the
drop-off map section. build.py calls city_ux() on each city guide's body.

Facts shown in the drop-off section come only from the guide's own
front matter `places:` list. A place with no `lat`/`lon` is listed without a
map pin; nothing is ever placed on the map by guesswork.
"""
import html, json, re, urllib.parse

# 24x24 line icons, drawn for this site. Stroke only, so they take the text color.
ICONS = {
    "truck": '<path d="M2 6h11v10H2z"/><path d="M13 9h4.5L21 12.5V16h-8z"/><circle cx="6.5" cy="17.5" r="2"/><circle cx="17" cy="17.5" r="2"/>',
    "bolt": '<path d="M13 2 5 13h6l-1 9 8-11h-6z"/>',
    "pin": '<path d="M12 22s7-6.2 7-12a7 7 0 1 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/>',
    "bed": '<path d="M3 19V6"/><path d="M3 15h18v4"/><path d="M21 15v-2a3 3 0 0 0-3-3h-7v5"/><circle cx="7" cy="11.5" r="1.8"/>',
    "couch": '<path d="M6 11V8a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v3"/><path d="M3 12.5a1.5 1.5 0 0 1 3 0V15h12v-2.5a1.5 1.5 0 0 1 3 0V18H3z"/><path d="M6 18v2M18 18v2"/>',
    "fridge": '<rect x="6" y="2" width="12" height="20" rx="2"/><path d="M6 10h12"/><path d="M9.5 5.5v1.5M9.5 13v3"/>',
    "tv": '<rect x="3" y="5" width="18" height="12" rx="2"/><path d="M8 21h8M12 17v4"/>',
    "paint": '<path d="M5 9v9a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V9"/><ellipse cx="12" cy="8.5" rx="7" ry="2.5"/><path d="M5 8c0-6.5 14-6.5 14 0"/>',
    "tree": '<path d="M12 2 7.5 8.5H10L6 14h3.5L7 18h10l-2.5-4H18l-4-5.5h2.5z"/><path d="M12 18v4"/>',
    "faq": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.4-1 1-1 1.7"/><path d="M12 17h.01"/>',
    "leaf": '<path d="M5 19c0-9 5-14 15-14 0 10-5 15-14 15"/><path d="M5 19 14 10"/>',
    "list": '<path d="M8 6h13M8 12h13M8 18h13"/><path d="M3.5 6h.01M3.5 12h.01M3.5 18h.01"/>',
}


def icon(name, cls="ico"):
    # Presentation attributes are on the element itself so the icons draw the
    # same everywhere, even where the stylesheet has not loaded.
    return (f'<svg class="{cls}" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{ICONS[name]}</svg>')


# Section id -> (short contents label, icon, tile?). Tiles are the item
# sections a visitor is hunting for; the rest are small pills under them.
SECTIONS = {
    "mattresses": ("Mattress", "bed", True),
    "furniture": ("Furniture", "couch", True),
    "appliances": ("Appliances", "fridge", True),
    "electronics": ("Electronics", "tv", True),
    "hazardous": ("Paint & Chemicals", "paint", True),
    "christmas-trees": ("Christmas Tree", "tree", True),
    "yard-waste": ("Leaves & Brush", "leaf", True),
    "partners-h": ("Local Haulers", "truck", False),
    "drop-off-sites": ("Drop-Off Map", "pin", False),
    "quick-answer-by-item": ("Quick Answers", "bolt", False),
    "faq": ("FAQ", "faq", False),
}
PILL_ORDER = ["partners-h", "drop-off-sites", "quick-answer-by-item", "faq"]

H1_RE = re.compile(r"<h1([^>]*)>(.*?)</h1>", re.S)
H2_RE = re.compile(r'<h2 id="([^"]+)"([^>]*)>(.*?)</h2>', re.S)


def split_h1(body_html, solo=True):
    """Same H1 words as before. The item list after the colon is wrapped so
    the page can show the city line big and the item list small."""
    m = H1_RE.search(body_html)
    if not m:
        return body_html
    attrs, text = m.group(1), m.group(2)
    if ": " in text and "<" not in text:
        head, sub = text.split(": ", 1)
        text = (f'{head}<span class="h1-colon">: </span>'
                f'<span class="h1-sub">{sub}</span>')
    cls = "city-head solo" if solo else "city-head"
    block = f'<header class="{cls}"><h1{attrs}>{text}</h1></header>'
    return body_html[:m.start()] + block + body_html[m.end():]


def mark_sections(body_html):
    """Icon in front of each known section heading; class on the quick-answer table."""
    def fix(m):
        sid, attrs, text = m.groups()
        # The hauler panel and FAQ headings stay exactly as they are (hard rule on
        # the panel; build.py reads the plain FAQ heading for its FAQ markup).
        if sid not in SECTIONS or sid in ("partners-h", "faq") or 'class="' in attrs:
            return m.group(0)
        _, ico, _ = SECTIONS[sid]
        return (f'<h2 id="{sid}"{attrs} class="sec"><span class="h2-ico">{icon(ico)}</span>'
                f'<span class="h2-t">{text}</span></h2>')
    body_html = H2_RE.sub(fix, body_html)
    i = body_html.find('<h2 id="quick-answer-by-item"')
    if i >= 0:
        j = body_html.find('<div class="table-wrap"', i)
        nxt = body_html.find("<h2", i + 4)
        if j >= 0 and (nxt < 0 or j < nxt):
            body_html = body_html[:j] + '<div class="table-wrap quick"' + body_html[j + len('<div class="table-wrap"'):]
    return body_html


def toc_html(body_html):
    """Contents index built from the section headings the page really has."""
    ids = [m.group(1) for m in H2_RE.finditer(body_html)]
    tiles = [i for i in ids if i in SECTIONS and SECTIONS[i][2]]
    pills = [i for i in PILL_ORDER if i in ids]
    if len(tiles) + len(pills) < 3:
        return ""
    def li(i, cls):
        label, ico, _ = SECTIONS[i]
        return (f'<li><a class="{cls}" href="#{i}">{icon(ico)}'
                f'<span>{html.escape(label)}</span></a></li>')
    out = ['<nav class="toc" id="contents" aria-label="On this page">',
           '<p class="toc-h">Jump to</p><div class="toc-lists">']
    if tiles:
        out.append('<ul class="toc-items">' + "".join(li(i, "toc-tile") for i in tiles) + "</ul>")
    if pills:
        out.append('<ul class="toc-more">' + "".join(li(i, "toc-pill") for i in pills) + "</ul>")
    out.append("</div></nav>")
    return "".join(out)


def _directions_href(address):
    # Google "Maps URLs" link (no key, opens the Maps app on phones).
    return "https://www.google.com/maps/dir/?api=1&destination=" + urllib.parse.quote_plus(address)


def places_html(places, city_name=""):
    """Drop-off sites: finder row, map box and one card per site."""
    if not places:
        return ""
    cards, pins, seen_src, n_pin = [], [], set(), 0
    for idx, pl in enumerate(places, 1):
        name = str(pl.get("name", "")).strip()
        addr = str(pl.get("address", "")).strip()
        has_pin = pl.get("lat") is not None and pl.get("lon") is not None
        attrs = ""
        if has_pin:
            n_pin += 1
            lat, lon = float(pl["lat"]), float(pl["lon"])
            attrs = f' data-lat="{lat:.6f}" data-lon="{lon:.6f}"'
            pins.append({"n": idx, "name": name, "lat": round(lat, 6), "lon": round(lon, 6)})
        chips = "".join(f'<span class="chip">{html.escape(str(t))}</span>' for t in (pl.get("takes") or []))
        if pl.get("not_taken"):
            chips += f'<span class="chip chip-no">{html.escape(str(pl["not_taken"]))}</span>'
        facts = [str(pl[k]).strip() for k in ("cost", "who", "hours") if pl.get(k)]
        src = str(pl.get("source") or "").strip()
        src_html = ""
        if src and src not in seen_src:
            seen_src.add(src)
            src_html = f' <a class="src" href="{html.escape(src, quote=True)}" rel="nofollow">source</a>'
        badge = (f'<span class="place-n">{idx}</span>' if has_pin
                 else f'<span class="place-n no-pin" title="Not on the map">{idx}</span>')
        bits = [f'<li class="place" id="place-{idx}"{attrs}>{badge}<div class="place-body">',
                f'<div class="place-name">{html.escape(name)}</div>']
        if chips:
            bits.append(f'<div class="chips">{chips}</div>')
        if facts:
            bits.append('<div class="place-facts">' + " &middot; ".join(html.escape(f) for f in facts) + src_html + "</div>")
        if addr:
            bits.append(f'<div class="place-addr">{html.escape(addr)}</div>')
        bits.append('<div class="place-dist" hidden></div>')
        if addr:
            bits.append(f'<div class="place-actions"><a class="btn btn-sm" href="{html.escape(_directions_href(addr), quote=True)}" '
                        f'rel="nofollow noopener" target="_blank">Directions<span class="sr"> to {html.escape(name)}</span></a></div>')
        bits.append("</div></li>")
        cards.append("".join(bits))
    where = f" in {html.escape(str(city_name))}" if city_name else ""
    pins_json = html.escape(json.dumps(pins, separators=(",", ":")), quote=True)
    map_box = ""
    if n_pin:
        map_box = (f'<div class="map-box" id="map-box" data-pins="{pins_json}">'
                   '<button type="button" class="btn map-load" id="map-load">Show the Map</button></div>'
                   '<p class="map-credit" id="map-credit" hidden></p>')
    return (
        '<section class="places" aria-labelledby="drop-off-sites">'
        f'<h2 id="drop-off-sites" class="sec"><span class="h2-ico">{icon("pin")}</span>'
        f'<span class="h2-t">Where to Drop It Off{where}</span></h2>'
        '<p class="places-lede">Official drop-off sites named in this guide. '
        'Junk removal companies come to you, so they are not on the map.</p>'
        '<div class="near" id="near">'
        '<button type="button" class="btn near-loc" id="near-loc">Use My Location</button>'
        '<form class="near-form" id="near-form" action="#drop-off-sites">'
        '<label for="near-q">Or type your ZIP code or address</label>'
        '<div class="near-row"><input id="near-q" name="q" type="text" autocomplete="postal-code" '
        'enterkeyhint="search" placeholder="ZIP code or address">'
        '<button class="btn btn-alt" type="submit">Find</button></div></form>'
        '<p class="near-status" id="near-status" role="status" aria-live="polite"></p>'
        '</div>'
        + map_box +
        '<ol class="place-list" id="place-list">' + "".join(cards) + "</ol>"
        "</section>"
    )


def city_ux(body_html, meta):
    """Apply every piece to one city guide's body. Order matters: the map
    section must exist before the contents index is built."""
    block = places_html(meta.get("places") or [], meta.get("city", ""))
    if block:
        i = body_html.find('<h2 id="mattresses"')
        if i < 0:
            i = len(body_html)
        body_html = body_html[:i] + block + body_html[i:]
    body_html = mark_sections(body_html)
    body_html = split_h1(body_html)
    toc = toc_html(body_html)
    if toc:
        i = body_html.find("</header>")
        if i >= 0:
            i += len("</header>")
            body_html = body_html[:i] + toc + body_html[i:]
            body_html = body_html.replace('<header class="city-head solo">', '<header class="city-head">', 1)
    return body_html


# ---- Item x city pages (Christmas tree, mattress, furniture ...) and other pages ----
# Short labels for the section ids those pages use; anything else falls back to
# the heading's own words.
ITEM_LABELS = {
    "partners-h": "Local Haulers", "curbside": "Free Pickup", "drop-off": "Drop It Off",
    "donate": "Donate It", "compare": "Compare Options", "christmas-week": "Christmas Week",
    "artificial": "Artificial Trees", "special": "Special Cases", "outside": "Apartments & Outside City",
    "bed-bugs": "Bed Bugs or Stains", "faq": "FAQ",
}
ITEM_ICONS = {"partners-h": "truck", "drop-off": "pin", "faq": "faq", "compare": "list", "curbside": "bolt"}


def _item_label(sid, text):
    if sid in ITEM_LABELS:
        return ITEM_LABELS[sid]
    t = html.unescape(re.sub(r"<[^>]+>", "", text)).strip()
    head = t.split(": ", 1)[0]
    if ": " in t and len(head.split()) >= 3:
        t = head
    return t


def item_toc_html(body_html):
    rows = []
    for m in H2_RE.finditer(body_html):
        sid, _, text = m.groups()
        label = _item_label(sid, text)
        ico = icon(ITEM_ICONS[sid]) if sid in ITEM_ICONS else ""
        rows.append(f'<li><a class="toc-pill" href="#{sid}">{ico}<span>{html.escape(label)}</span></a></li>')
    if len(rows) < 4:
        return ""
    return ('<nav class="toc toc-text" id="contents" aria-label="On this page"><p class="toc-h">Jump to</p>'
            '<div class="toc-lists"><ul class="toc-more">' + "".join(rows) + "</ul></div></nav>")


def item_ux(body_html):
    """Item pages: title band plus a text contents index from the page's own headings."""
    body_html = split_h1(body_html).replace('<header class="city-head solo">', '<header class="city-head item solo">', 1)
    toc = item_toc_html(body_html)
    i = body_html.find("</header>")
    if toc and i >= 0:
        i += len("</header>")
        body_html = body_html[:i] + toc + body_html[i:]
        body_html = body_html.replace('<header class="city-head item solo">', '<header class="city-head item">', 1)
    return body_html, bool(toc)


# Floating button back to the contents index; sits outside <main>.
TO_CONTENTS = ('<a class="to-contents" id="to-contents" href="#contents" hidden>'
               + icon("list") + "<span>Contents</span></a>")
