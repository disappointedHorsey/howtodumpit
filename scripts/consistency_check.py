#!/usr/bin/env python3
"""Unified comms & rationality check for the built site (public/).

Run after ./build.sh:   python3 scripts/consistency_check.py [public_dir]
Exits 1 if any page has a problem. Rules come from
/workspace/company/rules/comms-consistency.md (the glossary below must match it).

What it checks on every built page (redirect stubs skipped):
  dup-href      same link target twice in one content section (h2 to next h2)
  dup-text      same link text twice on a page (header nav, breadcrumbs and footer excluded)
  dup-heading   the same heading text twice on a page
  near-dup      two near-identical sentences in the page content
  term          banned or non-canonical terms (see GLOSSARY / BANNED)
  spelling      British spellings (colour, centre, tyre, specialise, ...)
  date          day-first dates (27/10/2026, 27 October 2026) on site pages
  self-link     a content link to the page itself (nav/footer self links must carry aria-current="page")
  dead-link     internal link to a page or #anchor that doesn't exist
  city-seo      city guides: title <= 60, description <= 160, visible
                breadcrumb, BreadcrumbList JSON-LD, Nearby Cities (3+ links);
                home page <a> links to every city guide; partner tel: and
                paid website links carry data-goatcounter-click; free compact
                "Not verified" rows never show a website
Stdlib only, so it runs anywhere (CI, nightly routines, pre-push).
"""
import difflib, html, pathlib, re, sys, urllib.parse
from html.parser import HTMLParser

SITE_HOST = "howtodumpit.com"

# ---- Canonical terms (keep in sync with company/rules/comms-consistency.md) ----
# (regex, message). Matched case-sensitively against visible text, <title> and meta description.
BANNED = [
    (r"\b(?!HowToDumpIt\b)[Hh]ow[ -]?[Tt]o[ -]?[Dd]ump[ -]?[Ii]t\b(?!\.com|@)", 'brand name is "HowToDumpIt"'),
    (r"(?i)\bhaul-away\b", 'say "paid junk removal" (not "haul-away")'),
    (r"(?i)\bjunk-removal\b", 'write "junk removal" (no hyphen)'),
    (r"(?i)\bmattress disposal by city\b", 'the hub is "Junk Removal" (it covers every item, not just mattresses)'),
    (r"(?i)\bjunk pickup\b(?!.{0,40}san jos)", None),  # placeholder, filtered below
    # Adam 20/12/2026: the ban on the words "we haul" is deleted (a hauler is named "You Call We Haul").
    (r"(?i)\b(our crews?|our trucks?) (will )?(haul|pick up|remove)s?\b(?! anything)", 'we are info-only: we never haul, pick up or remove anything'),
    (r"(?i)\bguarantee[ds]?\b", "never overpromise: no guarantees"),
    (r"(?i)\bper lead\b", 'pricing is "per call or email" (a tracked call of 30 seconds or more, or an email)'),
    (r"(?i)\bpremium (partner|listing)\b", 'partner tiers are "Basic Listing", "Verified Partner", "Recommended Partner"'),
    (r"(?i)\bfeatured partner\b", 'top tier is "Recommended", not "Featured Partner"'),
    (r"(?i)\bfeatured spot\b", 'say "Recommended spot"'),
    (r"(?i)\bbecome a featured partner\b", 'the partner CTA is "Become a Recommended Partner"'),
    (r"(?i)\bmonthly cap\b", "never mention a monthly or spending cap (Adam 10/11/2026)"),
    (r"(?i)\bspending cap\b", "never mention a monthly or spending cap (Adam 10/11/2026)"),
]

BANNED = [b for b in BANNED if b[1]]
# Official program names that legitimately contain an otherwise-banned phrase.
ALLOW_PHRASES = ["We Haul LLC"]  # business name (Tallahassee listing, 12/09/2026), not a claim that HowToDumpIt hauls

BRITISH = re.compile(r"(?i)\b(colour(s|ed|ful|ing)?|centres?|tyres?|specialis(e|ed|es|ing|t|ts)|analys(e|ed|ing)|favourites?|favourite|organis(e|ed|es|ing|ation|ations)|cancell(ed|ing)|labour|behaviour|licence|metres?|litres?|recognis(e|ed|es|ing)|apologis(e|ed|es|ing)|neighbour(s|hood|hoods)?|catalogue|travell(ed|ing)|modell(ed|ing)|fulfil(?!l))\b")

MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DATE_DMY_NUM = re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{2,4})\b")
DATE_DMY_TXT = re.compile(rf"\b\d{{1,2}}(st|nd|rd|th)? (of )?({MONTHS}),? \d{{4}}\b")

# Link texts that may repeat on a page because each one cites a different official page.
REPEAT_OK_TEXT = {"source", "official page", "call now"}  # partner Call Now buttons may repeat per card

BLOCK_TAGS = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "td", "th", "dd", "dt", "blockquote", "figcaption", "summary"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []          # (tag, attrs, region)
        self.links = []          # dict(href, text, region, section, attrs)
        self.blocks = []         # (region, tag, text)
        self.headings = []       # (tag, text)
        self.ids = set()
        self.title = ""
        self.meta_desc = ""
        self.refresh = False
        self.section = 0
        self._a = None
        self._blk = []           # stack of [tag, region, textparts]
        self._skip = 0
        self._in_title = False

    def region(self):
        return self.stack[-1][2] if self.stack else "head"

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"): self.ids.add(a["id"])
        if tag == "meta":
            if a.get("name") == "description": self.meta_desc = a.get("content", "")
            if (a.get("http-equiv") or "").lower() == "refresh": self.refresh = True
        if tag in ("script", "style"): self._skip += 1
        if tag == "title": self._in_title = True
        cls = (a.get("class") or "").split()
        reg = self.region()
        if tag == "header": reg = "header"
        elif tag == "footer": reg = "footer"
        elif tag == "nav" and "crumbs" in cls: reg = "crumbs"
        elif tag == "nav": reg = "nav"
        elif tag == "main" and reg not in ("header", "footer"): reg = "main"
        elif tag == "section" and "hero" in cls: reg = "hero"
        elif tag == "body" and reg == "head": reg = "body"
        if tag in ("h1", "h2") and reg == "main": self.section += 1
        if tag not in VOID:
            self.stack.append((tag, a, reg))
        if tag == "a":
            self._a = {"href": a.get("href", ""), "text": [], "region": reg, "section": self.section, "attrs": a}
        if tag in BLOCK_TAGS:
            self._blk.append([tag, reg, []])

    def handle_endtag(self, tag):
        if tag in ("script", "style"): self._skip = max(0, self._skip - 1)
        if tag == "title": self._in_title = False
        if tag == "a" and self._a is not None:
            self._a["text"] = norm("".join(self._a["text"]))
            self.links.append(self._a); self._a = None
        if tag in BLOCK_TAGS and self._blk and self._blk[-1][0] == tag:
            t, reg, parts = self._blk.pop()
            text = norm("".join(parts))
            if text:
                self.blocks.append((reg, t, text))
                if t.startswith("h"): self.headings.append((t, text, reg))
                if self._blk: self._blk[-1][2].append(" ")
        # pop to matching tag
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]; break

    def handle_data(self, d):
        if self._skip: return
        if self._in_title: self.title += d; return
        if self._a is not None: self._a["text"].append(d)
        if self._blk: self._blk[-1][2].append(d)
        elif d.strip() and self.region() in ("main", "hero", "footer", "header", "nav", "crumbs", "body"):
            self.blocks.append((self.region(), "text", norm(d)))


# HARD RULE (Adam, 13/11/2026): generic, national or big commercial businesses
# may appear only in the bottom small-print "Other options" block.
GENERIC_BRANDS = [(b, re.compile(rx, re.I if ci else 0)) for b, rx, ci in [
    ("1-800-GOT-JUNK", r"GOT-?\s?JUNK", True), ("LoadUp", r"\bLoadUp\b", True),
    ("Junk King", r"\bJunk King\b", True), ("College Hunks", r"College Hunks", True),
    ("JunkLuggers", r"Junk ?Luggers", True), ("Angi", r"\bAngi\b|HomeAdvisor", False),
    ("Thumbtack", r"\bThumbtack\b", True), ("TaskRabbit", r"TaskRabbit", True),
    ("Bagster", r"\bBagster\b", True), ("Best Buy", r"\bBest Buy\b", True),
    ("Home Depot", r"Home Depot", True), ("Lowe's", r"\bLowe[’']?s\b", False),
    ("Staples", r"\bStaples\b", False), ("Dell Reconnect", r"Dell Reconnect", True),
    ("Mattress Firm", r"Mattress Firm", True), ("Bye Bye Mattress", r"Bye ?Bye ?Mattress", True),
    ("Mattress Recycling Council", r"Mattress Recycling Council", True),
    ("Earth911", r"Earth ?911", True), ("Call2Recycle", r"Call2Recycle", True),
    ("Craigslist", r"Craigslist", True), ("Facebook Marketplace", r"Facebook Marketplace", True),
    ("Nextdoor", r"\bNext ?Door\b", True), ("OfferUp", r"\bOfferUp\b", True),
    ("Donation Town", r"Donation Town", True),
    ("Waste Management", r"(?<!Solid )(?<!Hazardous )\bWaste Management\b(?! (?:Department|Division|Policies|customer service|Plan|Amendment))|\bWM\b", False),
    ("Republic Services", r"Republic Services", True), ("Waste Connections", r"Waste Connections", True),
    ("Allied Waste", r"Allied Waste", True), ("GFL", r"\bGFL\b", False),
    ("Texas Disposal Systems", r"Texas Disposal Systems", True), ("Recology", r"\bRecology\b", True),
    ("Waste Pro", r"\bWaste Pro\b", True), ("Priority Waste", r"Priority Waste", True),
    ("Westech", r"Westech", True),
    ("SA Recycling", r"\bSA Recycling\b", False), ("Urban Recycling", r"Urban Recycling", True),
    ("Galvanize Recycling", r"Galvanize Recycling", True), ("EDCO Recycling", r"EDCO Recycling and Transfer Station", True),
    ("ACE Recycling", r"\bACE Recycling\b", True),
]]
# The city's or county's own contracted (franchise) collector is the official
# public route, so it may be named in the guide text, never as a card title.
FRANCHISE_ALLOW = {
    "oakland-ca": {"Waste Management", "Republic Services"},
    "detroit-mi": {"Waste Management", "Priority Waste"},
    "las-vegas-nv": {"Republic Services"},
    "san-francisco-ca": {"Recology"},
    "fresno-ca": {"Republic Services", "Allied Waste"},
    "jacksonville-fl": {"Waste Pro"},
    "colorado-springs-co": {"Republic Services"},
    "albuquerque-nm": {"Waste Management"},
    "boise-id": {"Republic Services"},
    "providence-ri": {"Waste Management"},
}

def norm(s):
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def page_url(path, root):
    rel = path.relative_to(root).parent.as_posix()
    return "/" if rel == "." else f"/{rel}/"


def resolve(href, here):
    """Return (path, fragment) for an internal link, or None for external/mailto."""
    if not href or href.startswith(("mailto:", "tel:", "javascript:")): return None
    u = urllib.parse.urlparse(urllib.parse.urljoin("https://" + SITE_HOST + here, href))
    if u.netloc and u.netloc.lower().removeprefix("www.") != SITE_HOST: return None
    return (u.path or "/"), u.fragment


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"(])", text) if s.strip()]


def key(s):
    return re.sub(r"[^a-z0-9$ ]+", "", s.lower()).split()


def check_page(path, root, pages_ids):
    raw = path.read_text(encoding="utf-8")
    p = Page(); p.feed(raw)
    if p.refresh: return []
    here = page_url(path, root)
    probs = []
    add = lambda kind, msg: probs.append(f"{here}  [{kind}] {msg}")

    content_links = [l for l in p.links if l["region"] in ("main", "hero")]
    # dup-href per content section
    seen = {}
    for l in content_links:
        h = l["href"].rstrip("/") or "/"
        if h.startswith("#"): h = here + h
        k = (l["section"], h)
        if k in seen:
            add("dup-href", f'"{l["text"]}" and "{seen[k]}" both link to {l["href"]} in the same section')
        else:
            seen[k] = l["text"]
    # dup-text across the page content.
    #  - the same text pointing to different places is always a problem (except citation markers);
    #  - internal page links and CTA buttons (class btn / rel sponsored) may appear only once per page;
    #  - an external official source or the contact email may be cited again in a later item section
    #    (each item section answers on its own); repeats inside one section are caught by dup-href.
    cnt = {}
    for l in content_links:
        t = l["text"].lower().rstrip(" →").strip()
        if not t: continue
        cnt.setdefault(t, []).append(l)
    for t, ls in cnt.items():
        if len(ls) < 2: continue
        hrefs = sorted({l["href"] for l in ls})
        if len(hrefs) > 1:
            if t not in REPEAT_OK_TEXT:
                add("dup-text", f'link text "{t}" is used for {len(hrefs)} different targets ({", ".join(hrefs)})')
            continue
        l0 = ls[0]
        is_cta = "btn" in (l0["attrs"].get("class") or "") or "sponsored" in (l0["attrs"].get("rel") or "")
        if is_cta or resolve(l0["href"], here) is not None:
            add("dup-text", f'{"CTA" if is_cta else "internal link"} "{t}" appears {len(ls)} times (-> {l0["href"]})')
    # dup headings
    hs = {}
    for tag, text, reg in p.headings:
        if reg not in ("main", "hero"): continue
        hs[text.lower()] = hs.get(text.lower(), 0) + 1
    for t, n in hs.items():
        if n > 1: add("dup-heading", f'heading "{t}" appears {n} times')
    # near-duplicate sentences in content
    sents = []
    for reg, tag, text in p.blocks:
        if reg not in ("main", "hero") or tag in ("td", "th") or tag.startswith("h"): continue
        for s in sentences(text):
            k = key(s)
            # skip pure citations "(Source name)" and listing fact lines "Cost: ... Type: ..."
            if s.startswith("(") and s.rstrip(".").endswith(")") or s.startswith("Cost:"): continue
            if len(k) >= 6: sents.append((s, k))
    uniq = {}
    for s, k in sents: uniq.setdefault(" ".join(k), (s, k))
    items = list(uniq.values())
    for (s, k), n in ((it, sum(1 for x in sents if x[1] == it[1])) for it in items):
        if n > 1: add("near-dup", f'sentence repeated {n} times: "{s[:110]}"')
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i][1], items[j][1]
            if abs(len(a) - len(b)) > max(len(a), len(b)) * 0.3: continue
            sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
            if sm.ratio() < 0.85: continue
            # parallel lines that differ only in a number ("$8 per call" / "$14.99 per call") are fine
            diff = [w for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal" for w in a[i1:i2] + b[j1:j2]]
            if diff and all(re.fullmatch(r"\$?[0-9][0-9,.]*", w) for w in diff): continue
            if True:
                add("near-dup", f'near-identical sentences: "{items[i][0][:90]}" / "{items[j][0][:90]}"')
    # text checks: visible text + title + description
    texts = [t for _, _, t in p.blocks] + [p.title, p.meta_desc]
    # only leaf blocks are needed, but duplicates of nested text are harmless for regex checks
    blob = "\n".join(dict.fromkeys(texts))
    for rx, msg in BANNED:
        for m in re.finditer(rx, blob):
            ctx = blob[max(0, m.start() - 40): m.end() + 40].replace("\n", " ")
            if any(a in ctx for a in ALLOW_PHRASES): continue
            add("term", f'"{m.group(0)}": {msg}  (…{ctx}…)')
    for m in BRITISH.finditer(blob):
        add("spelling", f'British spelling "{m.group(0)}" (use American spelling)')
    for m in DATE_DMY_NUM.finditer(blob):
        d, mo = int(m.group(1)), int(m.group(2))
        if d > 12 and mo <= 12:
            add("date", f'day-first date "{m.group(0)}": US pages use MM/DD/YYYY or "October 27, 2026"')
    for m in DATE_DMY_TXT.finditer(blob):
        add("date", f'day-first date "{m.group(0)}": write "Month D, YYYY"')
    # self links and dead links
    for l in p.links:
        r = resolve(l["href"], here)
        if not r: continue
        tpath, frag = r
        if not tpath.endswith("/") and "." not in tpath.rsplit("/", 1)[-1]: tpath += "/"
        if tpath == here and not frag and not l["href"].startswith("#"):
            if l["region"] in ("main", "hero", "crumbs"):
                add("self-link", f'"{l["text"]}" links to this page itself')
            elif l["attrs"].get("aria-current") != "page" and "brand" not in (l["attrs"].get("class") or ""):
                add("self-link", f'{l["region"]} link "{l["text"]}" points to this page but lacks aria-current="page"')
        if tpath.endswith("/"):
            if tpath not in pages_ids:
                add("dead-link", f'"{l["text"]}" -> {l["href"]} (no such page)')
            elif frag and frag not in pages_ids[tpath]:
                add("dead-link", f'"{l["text"]}" -> {l["href"]} (no #{frag} on that page)')
        else:
            if not (root / tpath.lstrip("/")).exists():
                add("dead-link", f'"{l["text"]}" -> {l["href"]} (missing file)')
    # C019: free Basic Listings show "Not verified"; Recommended has a nearby paid-placement disclosure.
    if re.search(r'class="[^"]*\bpartner-basic\b', raw):
        if "Not verified" not in raw:
            add("term", 'a free Basic Listing is missing the "Not verified" label')
    # Adam 11/11/2026 (company 1c7ae6d): unreplied / free compact rows show only
    # name, phone and "Not verified" — no website, not even as plain text.
    for m in re.finditer(r'<li class="[^"]*\bpartner-basic\b[^"]*"[^>]*>.*?</li>', raw, re.S):
        row = m.group(0)
        if re.search(r'class="[^"]*\bpartner-web\b', row) or re.search(r'https?://|www\.', row, re.I):
            add("term", "a free Basic Listing must not show a website, even as plain text")
        if re.search(r'<a\b(?![^>]*href=["\']tel:)', row):
            add("term", "a free Basic Listing may only link the phone number")
    if re.search(r'class="[^"]*\bpartner-recommended\b', raw):
        if "Recommended" not in raw:
            add("term", 'a Recommended listing is missing the "Recommended" label')
        if "Paid placement" not in raw or "We receive referral fees from this partner." not in raw:
            add("term", "a Recommended listing is missing the nearby paid-placement disclosure")
    # Audit 11/11/2026: titles, descriptions, breadcrumbs, JSON-LD, click events.
    is_city = 'class="nearby-cities"' in raw or 'id="nearby-h"' in raw
    if is_city:
        if len(p.title) > 60:
            add("city-seo", f'city <title> is {len(p.title)} characters (max 60): "{p.title}"')
        if len(p.meta_desc) > 160:
            add("city-seo", f"city meta description is {len(p.meta_desc)} characters (max 160)")
        if 'aria-label="Breadcrumb"' not in raw and "aria-label='Breadcrumb'" not in raw:
            add("city-seo", "city guide is missing a visible breadcrumb")
        if "BreadcrumbList" not in raw or "application/ld+json" not in raw:
            add("city-seo", "city guide is missing BreadcrumbList JSON-LD")
        m = re.search(r'<aside class="nearby-cities"[^>]*>.*?</aside>', raw, re.S)
        n_near = len(re.findall(r"<a\b", m.group(0))) if m else 0
        if n_near < 3:
            add("city-seo", f"Nearby Cities has {n_near} links (need 3–6)")
        # Adam 11/11/2026: no national haul-away booking box or link on city
        # guides unless he has approved a tracked affiliate link. A single small
        # plain-text line may mention 1-800-GOT-JUNK and LoadUp after the local
        # partners and the guide content, never above them, and never as a
        # button, box, heading or link.
        # Adam 13/11/2026: local partners sit at the very top (after the intro,
        # before Quick Answer). Official listings may be public/government or
        # nonprofit options only. Commercial generic or national companies must
        # not appear as listing cards. The mattress section must point haul-away
        # to the local partners listed above, never to a generic paid box.
        if re.search(r"1800gotjunk\.com|goloadup\.com", raw, re.I):
            add("city-seo", "city guide has a national haul-away booking link (1800gotjunk or goloadup)")
        if "Book Paid Junk Removal" in raw or 'class="cta"' in raw or "cta-btns" in raw:
            add("city-seo", 'city guide still has the "Book Paid Junk Removal" box')
        if re.search(r"see the box above", raw, re.I):
            add("city-seo", 'city guide still says "see the box above" (stale national-box reference)')
        if re.search(r"Paid options will be added once they.re verified", raw, re.I):
            add("city-seo", "city guide still has a stale 'paid options will be added' line")
        partner_at = raw.find('id="partners-h"')
        if partner_at < 0:
            partner_at = raw.find('class="partners"')
        qa_at = raw.find('id="quick-answer-by-item"')
        main_at = raw.find('id="mattresses"')
        if partner_at >= 0 and qa_at >= 0 and partner_at > qa_at:
            add("city-seo", "the Local Junk Removal & Donation Partners section must appear at the top, before Quick Answer")
        elif partner_at >= 0 and main_at >= 0 and partner_at > main_at:
            add("city-seo", "the Local Junk Removal & Donation Partners section must appear before the main guide content")
        # Official listing cards must not feature generic/national commercial companies.
        banned_listing = re.compile(
            r"1-800-GOT-JUNK|GOT-JUNK|LoadUp|Junk King|College Hunks|"
            r"Private Mattress Recycling Haulers",
            re.I,
        )
        for lm in re.finditer(r'<li class="listing">\s*<h3>([^<]*)</h3>', raw):
            if banned_listing.search(lm.group(1)):
                add("city-seo", f'official listing card features a generic or national company: "{lm.group(1)}"')
        if partner_at >= 0 and main_at >= 0:
            if 'class="hauler-pointer"' not in raw and "local junk removal companies listed above" not in raw:
                add("city-seo", "mattress section must point haul-away to the local junk removal companies listed above")
        # Adam 11/11/2026: every live city page must have at least 4 listings.
        # Adam 15/12/2026: a city with 3 haulers may go live; Adam 18/12/2026: check set to 3.
        # (compact free "Not verified" rows plus paid cards).
        n_listings = len(re.findall(r'<li class="[^"]*\bpartner\b', raw))
        if n_listings < 3:
            add("partners", f"city page has {n_listings} listing(s) (need at least 3)")
        # HARD RULE (Adam, 13/11/2026): our haulers are always featured and
        # must look fantastic; generic/national/big commercial businesses only
        # in ONE small-print "Other options" block at the very bottom; free
        # listings smaller than Recommended.
        blocks = re.findall(r'<aside class="other-options"[^>]*>.*?</aside>', raw, re.S)
        if len(blocks) != 1:
            add("haulers-first", f'city guide must have exactly one small-print "Other options" block (found {len(blocks)})')
        else:
            blk = blocks[0]
            if re.search(r"<(a|strong|b|h[1-6]|button|img|table)\b|class=\"[^\"]*(btn|cta|card|listing|partner)", blk, re.I):
                add("haulers-first", 'the "Other options" block must be plain small text: no links, buttons, bold, headings or cards')
            tail = raw[raw.index(blk) + len(blk):]
            if re.search(r"<(p|ul|ol|aside|section|h[1-6]|div)\b", tail.split("</article>")[0], re.I):
                add("haulers-first", 'the "Other options" block must be the last thing in the guide')
            if partner_at >= 0 and raw.index(blk) < partner_at:
                add("haulers-first", 'the "Other options" block must come after the local partners')
        outside = re.sub(r'<aside class="other-options"[^>]*>.*?</aside>', " ", raw, flags=re.S)
        outside = re.sub(r"<(script|style)\b.*?</\1>", " ", outside, flags=re.S | re.I)
        outside_text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r'href="[^"]*"', "", outside)))
        city_slug = page_url(path, root).strip("/")
        allowed = FRANCHISE_ALLOW.get(city_slug, set())
        for brand, rx in GENERIC_BRANDS:
            if brand in allowed:
                continue
            m = rx.search(outside_text)
            if m:
                add("haulers-first", f'generic/national business "{m.group(0)}" appears outside the small-print Other options block')
        for lm in re.finditer(r'<li class="listing">\s*<h3>([^<]*)</h3>', raw):
            for brand, rx in GENERIC_BRANDS:
                if rx.search(html.unescape(lm.group(1))):
                    add("haulers-first", f'listing card is named after a generic/national business: "{lm.group(1)}"')
        if re.search(r'<li class="[^"]*\bpartner\b[^"]*"[^>]*>(?:(?!</li>).)*?(' + "|".join(rx.pattern for _, rx in GENERIC_BRANDS) + ')', raw, re.S):
            add("haulers-first", "a generic/national business is styled as a partner card")
        sec = re.search(r'<section class="partners".*?</section>', raw, re.S)
        if sec:
            if not re.search(r'<h2 id="partners-h">Local Junk Removal Pros in [^<]+</h2>', sec.group(0)):
                add("haulers-first", 'partner section heading must be "Local Junk Removal Pros in [City]"')
            for fm in re.finditer(r'<li class="partner partner-basic">(.*?)</li>', sec.group(0), re.S):
                row = fm.group(1)
                if re.search(r'class="btn|partner-web|rel="sponsored|partner-recommended|partner-exclusive|Recommended|Verified Partner', row):
                    add("haulers-first", "a free Basic listing is dressed like a paid listing (button, website, Recommended or Verified wording)")
                if "Not verified" not in row:
                    add("haulers-first", 'a free Basic listing is missing the "Not verified" label')
                if 'href="tel:' not in row:
                    add("haulers-first", "a free Basic listing has no tap-to-call link")
        note_m = re.search(r'<li class="national-note">([^<]*)</li>', raw)
        expected_note = "Prefer a national company? 1-800-GOT-JUNK and LoadUp also serve this area."
        if not note_m:
            add("city-seo", "city guide is missing the small plain-text national company line")
        else:
            if note_m.group(1) != expected_note:
                add("city-seo", "the national company line does not use the approved plain-text wording")
            if re.search(r"<a\b|btn|cta", note_m.group(0), re.I) or not re.search(r'<aside class="other-options"[^>]*>(?:(?!</aside>).)*class="national-note"', raw, re.S):
                add("city-seo", "the national company line must be plain text with no link or button")
            note_at = note_m.start()
            if partner_at >= 0 and note_at < partner_at:
                add("city-seo", "the national company line must appear after the local partners section")
            if main_at >= 0 and note_at < main_at:
                add("city-seo", "the national company line must appear after the main guide content")
    # Item x city pages (e.g. /new-york-ny/christmas-tree-disposal/; Adam,
    # 11/16/2026): local haulers in the top spot before the first section,
    # exactly one small-print Other options block at the very bottom, no
    # generic/national brands outside it, SEO limits, and FAQPage schema
    # whenever a visible FAQ exists.
    is_item = (not is_city) and '<section class="partners"' in raw
    if is_item:
        if len(p.title) > 60:
            add("item-seo", f'item page <title> is {len(p.title)} characters (max 60): "{p.title}"')
        if len(p.meta_desc) > 160:
            add("item-seo", f"item page meta description is {len(p.meta_desc)} characters (max 160)")
        if "BreadcrumbList" not in raw:
            add("item-seo", "item page is missing BreadcrumbList JSON-LD")
        if re.search(r"<h2[^>]*>\s*(Frequently Asked Questions|FAQ)\s*</h2>", raw) and '"FAQPage"' not in raw:
            add("item-seo", "item page has a visible FAQ but no FAQPage JSON-LD")
        part_at = raw.find('<section class="partners"')
        m_h2 = re.search(r'<h2(?![^>]*id="partners-h")', raw[max(raw.find("<article"), 0):])
        first_h2 = (max(raw.find("<article"), 0) + m_h2.start()) if m_h2 else len(raw)
        if part_at > first_h2:
            add("haulers-first", "item page: local haulers must come before the first section")
        if "Last verified" not in raw:
            add("item-seo", "item page is missing a Last verified date")
        blocks = re.findall(r'<aside class="other-options"[^>]*>.*?</aside>', raw, re.S)
        if len(blocks) != 1:
            add("haulers-first", f'item page must have exactly one small-print "Other options" block (found {len(blocks)})')
        outside = re.sub(r'<aside class="other-options"[^>]*>.*?</aside>', " ", raw, flags=re.S)
        outside = re.sub(r"<(script|style)\b.*?</\1>", " ", outside, flags=re.S | re.I)
        outside_text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r'href="[^"]*"', "", outside)))
        allowed = FRANCHISE_ALLOW.get(page_url(path, root).strip("/").split("/")[0], set())
        for brand, rx in GENERIC_BRANDS:
            if brand not in allowed and rx.search(outside_text):
                add("haulers-first", f'generic/national business "{brand}" appears outside the small-print Other options block')
    # Partner tel: and website links must be GoatCounter click events.
    for l in p.links:
        href = l.get("href") or ""
        if href.startswith("tel:") and not l["attrs"].get("data-goatcounter-click"):
            add("city-seo", f"missing data-goatcounter-click on {href}")
    for m in re.finditer(r'<p class="partner-web"><a\b([^>]*)>', raw):
        if "data-goatcounter-click=" not in m.group(1):
            add("city-seo", "a paid partner website link is missing data-goatcounter-click")
    return probs


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / "public")
    files = sorted(root.rglob("index.html"))
    if not files:
        print(f"consistency_check: no pages in {root}; run ./build.sh first"); return 2
    pages_ids = {}
    for f in files:
        pp = Page(); pp.feed(f.read_text(encoding="utf-8"))
        pages_ids[page_url(f, root)] = pp.ids
    probs = []
    for f in files:
        probs += check_page(f, root, pages_ids)
    # Home page must expose a plain <a> link to every city guide.
    home = root / "index.html"
    city_urls = []
    for f in files:
        raw = f.read_text(encoding="utf-8")
        if 'class="nearby-cities"' in raw or 'id="nearby-h"' in raw:
            city_urls.append(page_url(f, root))
    if home.exists() and city_urls:
        home_raw = home.read_text(encoding="utf-8")
        missing = [u for u in city_urls if f'href="{u}"' not in home_raw]
        for u in missing:
            probs.append(f'/  [city-seo] home page has no <a> link to {u}')
    for x in probs: print("FAIL", x)
    print(f"consistency_check: {len(files)} pages, {len(probs)} problem(s)")
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main())
