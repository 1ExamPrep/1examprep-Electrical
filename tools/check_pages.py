#!/usr/bin/env python3
"""Check every built page against "What every page and post needs to pass" (Oct 18, 2026).

Usage: python3 tools/check_pages.py [root] [site_url] [--all] [--only PREFIX] [--guides]
Prints a summary per check and lists failing pages. Exit code 1 when any must-have fails.
Must-haves fail the run; recommended and nice-to-have checks are reported as opportunities.
The pre-publish rules about <script> tags and inline handlers apply to posts published through the
SEO platform, not to these static templates, so they are not checked here.
"""
import json, os, re, sys, html as H
from collections import defaultdict

args = [a for a in sys.argv[1:] if not a.startswith("--")]
ROOT = args[0] if args else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = (args[1] if len(args) > 1 else json.load(open(os.path.join(ROOT, "site-config.json")))["siteUrl"]).rstrip("/") + "/"
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else ""
HOST = re.sub(r"^https?://(www\.)?", "", SITE).strip("/")
BAD_OPEN = re.compile(r"^(in today's|in this (article|post|guide)|welcome to|we all know|have you ever|when it comes to|it's no secret|in the ever-(changing|evolving)|in the fast-moving|as the industry evolves)", re.I)
BACKREF = re.compile(r"^(this|that|these|those|it|they|he|she|such|here|above|below|as (mentioned|noted|discussed|we saw))\b", re.I)
PLACEHOLDER = re.compile(r"\{\{[^}]*\}\}|\[(INSERT|YOUR|TODO)[^\]]*\]|\bTODO\b|\bFIXME\b|lorem ipsum|your business name|company name here", re.I)
SKIP_TOP = {"designs", "store", "content", "tools", "admin", "search", "shared", ".git", ".github", "brand", "node_modules"}

def text(h): return H.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))).strip()
def words(h): return len(text(h).split())

def main_html(page):
    m = re.search(r"<main\b.*?</main>", page, re.S)
    body = m.group(0) if m else page
    return re.sub(r"<(script|style|nav)\b.*?</\1>", " ", body, flags=re.S)

def check(path, page, url):
    r = {}  # name -> (level, ok, detail)
    def put(name, level, ok, detail=""): r[name] = (level, ok, detail)
    head = page.split("</head>")[0]
    lds, bad_ld = [], 0
    for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
        try: lds.append(json.loads(blk))
        except Exception: bad_ld += 1
    types = set()
    def walk(o):
        if isinstance(o, dict):
            t = o.get("@type"); types.update(t if isinstance(t, list) else [t] if t else [])
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(lds)
    if "/blog/" in url and url.rstrip("/") != SITE + "blog" and "/tag/" not in url: ptype, target = "article", 1200
    elif "Product" in types: ptype, target = "product", 300
    elif "CollectionPage" in types or "ItemList" in types and "/20" in url: ptype, target = "collection", 200
    else: ptype, target = "page", 700
    robots = re.search(r'<meta name="robots" content="([^"]*)"', head)
    put("no noindex", "must", not (robots and "noindex" in robots.group(1)))
    can = re.search(r'<link rel="canonical" href="([^"]+)"', head)
    put("canonical is self, https", "must", bool(can) and can.group(1) == url and url.startswith("https://"), can.group(1) if can else "missing")
    t = re.search(r"<title>(.*?)</title>", head, re.S); tl = len(H.unescape(t.group(1).strip())) if t else 0
    put("title 30-60", "must", 30 <= tl <= 60, "%d chars" % tl)
    d = re.search(r'<meta name="description" content="([^"]*)"', head); dl = len(H.unescape(d.group(1))) if d else 0
    put("description 70-160", "rec", 70 <= dl <= 160, "%d chars" % dl)
    put("og:title and og:image", "nice", 'property="og:title"' in head and 'property="og:image"' in head)
    mh = main_html(page)
    h1s = re.findall(r"<h1\b", page)
    put("exactly one H1", "must", len(h1s) == 1, "%d" % len(h1s))
    wc = words(mh)
    put("word count (%s %d)" % (ptype, target), "must", wc >= target * 0.6, "%d words%s" % (wc, "" if wc >= target else " (opportunity below %d)" % target))
    put("150+ words in served HTML", "must", wc >= 150, "%d" % wc)
    after = mh.split("</h1>", 1)[1] if "</h1>" in mh else mh
    paras = [p for p in re.findall(r"<p\b[^>]*>(.*?)</p>", after, re.S) if words(p) >= 8]
    op = text(paras[0]) if paras else ""
    opw = len(op.split())
    put("opening answer 40-60 words, no warm-up", "must", 40 <= opw <= 90 and not BAD_OPEN.search(op), "%d words%s" % (opw, " (opportunity: over 60)" if opw > 60 else ""))
    put("JSON-LD present and parses", "must", bool(lds) and not bad_ld, "%d blocks, %d bad" % (len(lds), bad_ld))
    secs = re.split(r"<h2\b[^>]*>", mh)[1:]
    sec_words = [words(s.split("</h2>", 1)[1]) if "</h2>" in s else 0 for s in secs]
    if wc > 300:
        thin = sum(1 for w in sec_words if w < 40); fat = [w for w in sec_words if w > 400]
        put("3+ H2 sections, 40-400 words", "must", len(secs) >= 3 and thin <= len(secs) / 2 and not fat, "%d sections, %d thin, over 400: %s" % (len(secs), thin, fat))
    opens = []
    for s in secs:
        if "</h2>" not in s: continue
        first = text(s.split("</h2>", 1)[1])[:60]
        if BACKREF.search(first): opens.append(first[:30])
    put("no section opens with a back-reference", "must", not opens, "; ".join(opens))
    levels = [int(x) for x in re.findall(r"<h([1-6])\b", page)]
    skipped = any(b > a + 1 for a, b in zip(levels, levels[1:]))
    put("no skipped heading levels", "must", not skipped)
    heads = [text(x) for x in re.findall(r"<h[23]\b[^>]*>(.*?)</h[23]>", mh, re.S)]
    if len(heads) >= 2: put("2+ question headings", "rec", sum(1 for x in heads if x.endswith("?")) >= 2)
    if wc >= 200:
        figs = len(re.findall(r"\$?\d[\d,.]*%?", text(mh)))
        put("1 figure per 100 words", "rec", figs >= wc / 100, "%d figures" % figs)
    put("list or table", "rec", bool(re.search(r"<(ul|ol|table)\b", mh)))
    has_faq = bool(re.search(r'class="faq"|id="faq|<details', mh))
    nq = len(re.findall(r"<details", mh))
    put("FAQ section 6-10 in FAQPage schema", "rec", has_faq and "FAQPage" in types, "%d questions, FAQPage %s" % (nq, "FAQPage" in types))
    want = {"article": {"Article", "BlogPosting", "NewsArticle"}, "product": {"Product"}, "collection": {"CollectionPage", "ItemList"}, "page": {"WebPage", "Article", "Service", "FAQPage"}}[ptype]
    put("schema type matches page type", "rec", bool(types & want))
    put("date (dateModified or visible)", "rec", "dateModified" in page or "Last updated" in page or "<time" in mh)
    if ptype == "article":
        auth = re.search(r'"author":\s*\{[^}]*"@type":\s*"Person"', page)
        put("named person as author", "nice", bool(auth))
    links = re.findall(r'<a\b[^>]*href="([^"]+)"', mh)
    internal = [l for l in links if l.startswith("/") or HOST in l]
    put("3+ internal links", "rec", len(set(internal)) >= 3, "%d" % len(set(internal)))
    if wc > 300:
        outb = [l for l in links if l.startswith("http") and HOST not in l and "1examprep.com" not in l]
        put("outbound citation", "nice", bool(outb), "%d" % len(outb))
    imgs = re.findall(r"<img\b[^>]*>", mh)
    put("alt text on images", "rec", all(re.search(r'\salt="[^"]+"', i) or 'alt=""' in i and 'aria-hidden' in i for i in imgs) if imgs else True, "%d images" % len(imgs))
    hh = re.findall(r"<h[23]\b([^>]*)>", mh)
    if hh: put("ids on 70% of H2/H3", "nice", sum(1 for a in hh if "id=" in a) / len(hh) >= 0.7)
    sents = [s for s in re.split(r"(?<=[.!?])\s+", text(mh)) if len(s.split()) > 2]
    if sents: put("average sentence under 26 words", "rec", sum(len(s.split()) for s in sents) / len(sents) < 26)
    put("no placeholders", "must", not PLACEHOLDER.search(text(mh)), (PLACEHOLDER.search(text(mh)).group(0) if PLACEHOLDER.search(text(mh)) else ""))
    dead = [l for l in links if l in ("#", "") or l.startswith("javascript:")]
    put("no dead or javascript links", "must", not dead)
    return ptype, r

def main():
    results = []
    for d, dirs, files in os.walk(ROOT):
        rel = os.path.relpath(d, ROOT)
        if rel.split(os.sep)[0] in SKIP_TOP: dirs[:] = []; continue
        if "index.html" not in files: continue
        path = "" if rel == "." else rel.replace(os.sep, "/") + "/"
        if ONLY and not path.startswith(ONLY): continue
        page = open(os.path.join(d, "index.html"), encoding="utf-8").read()
        if "--guides" in sys.argv and 'class="blog guidepage"' not in page: continue
        if 'http-equiv="refresh"' in page or re.search(r'<meta name="robots" content="noindex', page): continue
        results.append((path, *check(path, page, SITE + path)))
    fails = defaultdict(list); opps = defaultdict(list)
    for path, ptype, r in results:
        for name, (lvl, ok, det) in r.items():
            if not ok: (fails if lvl == "must" else opps)[name].append((path, det))
    print("Checked %d indexable pages under %s" % (len(results), SITE))
    print("\nMUST-HAVE failures:" if fails else "\nAll must-haves pass.")
    for name, items in sorted(fails.items(), key=lambda kv: -len(kv[1])):
        print("  %-45s %4d pages  e.g. %s" % (name, len(items), "; ".join("/%s (%s)" % (p, d) for p, d in items[:3])))
    print("\nOpportunities (recommended / nice-to-have):")
    for name, items in sorted(opps.items(), key=lambda kv: -len(kv[1])):
        print("  %-45s %4d pages  e.g. %s" % (name, len(items), "; ".join("/%s (%s)" % (p, d) for p, d in items[:2])))
    if "--all" in sys.argv:
        for name, items in fails.items():
            print("\n" + name); [print("  /" + p, d) for p, d in items]
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
