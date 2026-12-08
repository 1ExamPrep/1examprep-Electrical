"""Topical authority layer: state pillars, level guides and national pillar pages.

build.py runs this file in its own namespace (exec), so every helper defined there (page helpers, schema helpers,
STATES, STATE_FAQS, products_for, urls ...) is available here. Two entry points:

  link_posts_to_pillars()  before the blog is built: adds a "part of the X guide" link to every post
  build_guides()           after the FAQ data exists: writes
        /electrician-license/                  national pillar (how licensing works, all 50 states table)
        /nec-code-book/, /electrician-exam-calculations/, /how-to-pass-the-electrician-exam/   topic pillars
        /<state>/                              state pillar (journeyman and master side by side)
        /<state>/<journeyman|master>/          level guide (requirements, exam, code book, study, packages, FAQ)
   and turns the old /faq/<state>/<level>/ pages into redirects to the level guide, which now carries those answers.

State facts come from the FAQ answers in the Shopify product descriptions (STATE_FAQS). Board names and websites
are in BOARDS below; each URL was opened and checked on 2026-12-07. Fix a wrong fact in Shopify, fix a board here.
"""

BOARDS_CHECKED = "2026-12-07"
NFPA_URL = "https://www.nfpa.org/codes-and-standards/nfpa-70-standard-development/70"
# state: (licensing authority, website). None = licensed locally, no single state board.
BOARDS = {
    "Alabama": ("Alabama Electrical Contractors Board", "https://aecb.alabama.gov/"),
    "Alaska": ("Alaska Department of Labor and Workforce Development", "https://labor.alaska.gov/"),
    "Arizona": ("Arizona Registrar of Contractors", "https://roc.az.gov/"),
    "Arkansas": ("Arkansas Board of Electrical Examiners", "https://labor.arkansas.gov/labor/code-enforcement/electrical-inspection-and-licensing/"),
    "California": ("California Department of Industrial Relations, Electrician Certification Unit", "https://www.dir.ca.gov/dlse/ecu/electricaltop.html"),
    "Colorado": ("Colorado State Electrical Board", "https://dpo.colorado.gov/Electrical"),
    "Connecticut": ("Connecticut Department of Consumer Protection", "https://portal.ct.gov/DCP/License-Services-Division/All-License-Applications/Electrical-License"),
    "Delaware": ("Delaware Board of Electrical Examiners", "https://dpr.delaware.gov/boards/electrician/"),
    "Florida": ("Florida Electrical Contractors' Licensing Board (DBPR)", "https://www2.myfloridalicense.com/electrical-contractors/"),
    "Georgia": ("Georgia State Board of Electrical Contractors (Secretary of State)", "https://sos.ga.gov/"),
    "Hawaii": ("Hawaii Board of Electricians and Plumbers", "https://cca.hawaii.gov/pvl/boards/electrician/"),
    "Idaho": ("Idaho Division of Occupational and Professional Licenses", "https://dopl.idaho.gov/"),
    "Illinois": ("your city or county licensing office", None),
    "Indiana": ("your city or county licensing office", None),
    "Iowa": ("Iowa Electrical Examining Board (DIAL)", "https://dial.iowa.gov/"),
    "Kansas": ("your city or county licensing office", None),
    "Kentucky": ("Kentucky Department of Housing, Buildings and Construction", "https://dhbc.ky.gov/"),
    "Louisiana": ("Louisiana State Licensing Board for Contractors", "https://lslbc.gov/"),
    "Maine": ("Maine Electricians' Examining Board", "https://www.maine.gov/pfr/professionallicensing/professions/electricians/licensing"),
    "Maryland": ("Maryland State Board of Electricians", "https://www.labor.maryland.gov/license/elec/"),
    "Massachusetts": ("Massachusetts Board of State Examiners of Electricians", "https://www.mass.gov/orgs/board-of-state-examiners-of-electricians"),
    "Michigan": ("Michigan Bureau of Construction Codes (LARA)", "https://www.michigan.gov/lara/bureau-list/bcc"),
    "Minnesota": ("Minnesota Department of Labor and Industry", "https://www.dli.mn.gov/"),
    "Mississippi": ("Mississippi State Board of Contractors", "https://www.msboc.us/"),
    "Missouri": ("Missouri Office of Statewide Electrical Contractors", "https://pr.mo.gov/"),
    "Montana": ("Montana State Electrical Board", "https://boards.bsd.dli.mt.gov/electrical"),
    "Nebraska": ("Nebraska State Electrical Division", "https://electrical.nebraska.gov/"),
    "Nevada": ("Nevada State Contractors Board", "https://www.nvcontractorsboard.com/"),
    "New Hampshire": ("New Hampshire Board of Electricians", "https://www.oplc.nh.gov/electricians-board"),
    "New Jersey": ("New Jersey Board of Examiners of Electrical Contractors", "https://www.njconsumeraffairs.gov/elec/"),
    "New Mexico": ("New Mexico Construction Industries Division", "https://www.rld.nm.gov/construction-industries/"),
    "New York": ("local licensing offices (in New York City, the Department of Buildings)", "https://www.nyc.gov/site/buildings/index.page"),
    "North Carolina": ("North Carolina State Board of Examiners of Electrical Contractors", "https://www.ncbeec.org/"),
    "North Dakota": ("North Dakota State Electrical Board", "https://www.ndseb.com/"),
    "Ohio": ("Ohio Construction Industry Licensing Board", "https://com.ohio.gov/"),
    "Oklahoma": ("Oklahoma Construction Industries Board", "https://oklahoma.gov/cib.html"),
    "Oregon": ("Oregon Building Codes Division", "https://www.oregon.gov/bcd/"),
    "Pennsylvania": ("your city or county licensing office", None),
    "Rhode Island": ("Rhode Island Department of Labor and Training", "https://dlt.ri.gov/"),
    "South Carolina": ("South Carolina Contractor's Licensing Board (LLR)", "https://llr.sc.gov/clb/"),
    "South Dakota": ("South Dakota Electrical Commission", "https://dlr.sd.gov/electrical/"),
    "Tennessee": ("Tennessee Board for Licensing Contractors", "https://www.tn.gov/commerce/regboards/contractors.html"),
    "Texas": ("Texas Department of Licensing and Regulation (TDLR)", "https://www.tdlr.texas.gov/electricians/elec.htm"),
    "Utah": ("Utah Division of Professional Licensing", "https://commerce.utah.gov/dopl/"),
    "Vermont": ("Vermont Division of Fire Safety", "https://firesafety.vermont.gov/"),
    "Virginia": ("Virginia Department of Professional and Occupational Regulation", "https://www.dpor.virginia.gov/Boards/Tradesmen"),
    "Washington": ("Washington State Department of Labor & Industries", "https://lni.wa.gov/licensing-permits/electrical/"),
    "West Virginia": ("West Virginia State Fire Marshal's Office", "https://firemarshal.wv.gov/"),
    "Wisconsin": ("Wisconsin Department of Safety and Professional Services", "https://dsps.wi.gov/"),
    "Wyoming": ("Wyoming Department of Fire Prevention and Electrical Safety", "https://wsfm.wyo.gov/"),
}

# The four national pillars. Bodies live in content/guides/<slug>.html; posts are attached by slug.
PILLARS = {
    "electrician-license": {"name": "electrician licensing", "short": "License guide"},
    "nec-code-book": {"name": "NEC code book", "short": "Code book guide"},
    "electrician-exam-calculations": {"name": "exam calculations", "short": "Calculations guide"},
    "how-to-pass-the-electrician-exam": {"name": "how to pass the exam", "short": "Exam prep guide"},
}
POST_PILLAR = {
    "from-apprentice-to-journeyman-documenting-hours-and-applying": "electrician-license",
    "moving-your-electrician-license-to-another-state-reciprocity": "electrician-license",
    "journeyman-vs-master-electrician-exam-what-changes": "electrician-license",
    "find-state-tailored-electrician-licensing-exam-study-guides": "electrician-license",
    "nec-articles-that-carry-most-exam-questions": "nec-code-book",
    "how-to-tab-your-nec-for-the-electrician-exam": "nec-code-book",
    "open-book-exam-how-to-use-the-code-book-under-a-clock": "nec-code-book",
    "electrician-exam-calculations-checklist": "electrician-exam-calculations",
    "box-fill-and-conduit-fill-step-by-step": "electrician-exam-calculations",
    "dwelling-load-calculations-standard-vs-optional": "electrician-exam-calculations",
    "voltage-drop-on-the-electrician-exam": "electrician-exam-calculations",
    "motor-circuits-on-the-exam-why-candidates-miss-them": "electrician-exam-calculations",
    "best-way-to-study-for-master-electrician-exam": "how-to-pass-the-electrician-exam",
    "how-to-study-for-the-journeyman-electrician-exam": "how-to-pass-the-electrician-exam",
    "how-the-journeyman-electrician-exam-is-structured": "how-to-pass-the-electrician-exam",
    "how-to-use-practice-exams-the-error-log-method": "how-to-pass-the-electrician-exam",
    "pacing-and-nerves-managing-the-clock-on-exam-day": "how-to-pass-the-electrician-exam",
    "what-to-expect-on-electrician-exam-day": "how-to-pass-the-electrician-exam",
    "master-electrician-exam-questions-answered": "how-to-pass-the-electrician-exam",
    "failed-the-electrician-exam-what-to-change-for-the-retake": "how-to-pass-the-electrician-exam",
}
PILLAR_TITLES = {}  # filled from content/guides/*.html front matter

def _pillar_meta():
    out = {}
    d = os.path.join(ROOT, "content", "guides")
    for slug_ in PILLARS:
        raw = open(os.path.join(d, slug_ + ".html"), encoding="utf-8").read()
        m = re.match(r"<!--\s*(\{.*?\})\s*-->\s*", raw, re.S)
        meta = json.loads(m.group(1)); meta["body"] = raw[m.end():]
        out[slug_] = meta; PILLAR_TITLES[slug_] = meta["h1"]
    return out
PILLAR_DATA = _pillar_meta()

def link_posts_to_pillars():
    """Put a link up to the post's pillar right after its opening paragraph (the opening answer stays first)."""
    for q in POSTS:
        pl = POST_PILLAR.get(q["slug"])
        if not pl or 'class="pillar-link"' in q["html"]: continue
        line = '<p class="pillar-link">Part of our <a href="../../%s/">%s guide</a>, which links every article on the topic.</p>' % (pl, html.escape(PILLARS[pl]["name"]))
        i = q["html"].find("</p>")
        q["html"] = (q["html"][:i + 4] + "\n" + line + q["html"][i + 4:]) if i > -1 else line + q["html"]

# ---------------------------------------------------------------- text helpers
def _wc(s): return len(re.sub(r"<[^>]+>", " ", s).split())
def _sentences(a): return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", a.strip()) if s.strip()]
def _short(a, maxw=38):
    out = []
    for s in _sentences(a):
        if out and _wc(" ".join(out + [s])) > maxw: break
        out.append(s)
        if _wc(" ".join(out)) >= maxw * 0.6: break
    return " ".join(out)
BAD_START = re.compile(r"^(this|that|these|those|it|they|he|she|such|here|above|below|as (mentioned|noted|discussed))\b", re.I)

KEYS = [("vendor", r"administers? the .*(exam|examination)|exams? (are |is )?administered|testing (provider|vendor|agency)|exam vendor|who (gives|runs|proctors)"),
        ("questions", r"how many (questions|items)"),
        ("time", r"how much time|time (is )?allowed|time limit|how long is the"),
        ("score", r"\bscore\b|passing|pass mark"),
        ("nec", r"nec edition|which (nec|code)|code edition|edition of the|\d{4} n(ec|ational)"),
        ("open", r"open[- ]book|closed[- ]book|\bbring\b|reference|highlight|tabs?\b"),
        ("reciprocity", r"reciproc|another state|other states|transfer"),
        ("renew", r"renew|continuing education"),
        ("hours", r"\bhours\b|experience|apprentic|years"),
        ("regulator", r"regulat|who (licenses|issues|oversees|handles)|administers? .*(licens|certif)|licens\w* (is )?(handled|administered|overseen)|statewide|single state|one state"),
        ("contractor", r"contractor"),
        ("topics", r"topics|what (should i|to) study|covered")]
def classify(items):
    out = {k: [] for k, _ in KEYS}; out["other"] = []
    for it in items:
        q, a = it["q"], it["a"]
        for k, rx in KEYS:
            if re.search(rx, q, re.I): out[k].append((q, a)); break
        else: out["other"].append((q, a))
    return out

LEVEL_FALLBACK = {
    "hours": {"Journeyman": "Most states ask for about 8,000 hours of supervised electrical work, roughly four years full time, before a candidate may sit the journeyman exam. Some accept trade school or registered apprenticeship hours toward part of that total.",
              "Master": "Master and contractor licenses usually require 12,000 hours or more of experience, or several years as a licensed journeyman, and many boards want part of it in a supervisory role."},
    "exam": "Electrician licensing exams are timed and multiple choice, typically 80 to 110 questions over 4 to 5 hours, with a pass mark between 70 and 75 percent on most state programs.",
    "open": "Most electrician exams allow the National Electrical Code in the exam room, usually with permanent tabs and highlighting but no loose notes. The candidate bulletin lists the exact edition and every book that is permitted.",
}

def _board(state):
    nm, url = BOARDS.get(state, ("the state licensing authority", None))
    return nm, url
def _the(nm): return nm if re.match(r"^(your|local|the)\b", nm) else "the " + nm
def _a(word): return ("an " if word[:1].upper() in "AEIOU" else "a ") + word
def _board_link(state):
    nm, url = _board(state)
    pre = "" if re.match(r"^(your|local|the)\b", nm) else "the "
    return (pre + '<a href="%s" rel="noopener">%s</a>' % (html.escape(url), html.escape(nm))) if url else html.escape(nm)
def _p(t): return "<p>%s</p>" % t
def _esc_ans(a): return html.escape(re.sub(r"\s+", " ", a).strip())

def _sec(sid, heading, body, min_words=45, filler=""):
    if _wc(body) < min_words and filler: body += _p(filler)
    return {"id": sid, "h": heading, "body": body}

def _render_sections(secs):
    return "\n".join('<section aria-labelledby="%s"><h2 id="%s">%s</h2>\n%s</section>' % (s["id"], s["id"], html.escape(s["h"]), s["body"]) for s in secs)

def _toc(secs): return '<ol>%s</ol>' % "".join('<li><a href="#%s">%s</a></li>' % (s["id"], html.escape(s["h"])) for s in secs)

SHOWN = []  # answers already on the current page, to skip near-duplicates
def _same(a, b):
    wa, wb = set(re.findall(r"[a-z0-9,]+", a.lower())), set(re.findall(r"[a-z0-9,]+", b.lower()))
    return len(wa & wb) / (len(wa | wb) or 1) > 0.45
def _answers_html(pairs, n=3, maxw=110):
    """Answers as paragraphs, near-duplicates skipped, capped so a section never runs past the 400-word limit."""
    out, used = [], []
    for q, a in pairs:
        if len(out) >= n: break
        a = _strip_lead_in(a)
        if any(_same(a, x) for x in SHOWN): used.append((q, a)); continue
        if sum(_wc(x) for x in out) + _wc(a) > 300: break
        SHOWN.append(a)
        a2 = a if _wc(a) <= maxw else _short(a, maxw)
        out.append(_p(_esc_ans(a2))); used.append((q, a))
    return "".join(out), used

def _faq_block(pairs, sid="faq", heading=None):
    out, total = [], 0
    for q, a in pairs:
        a2 = _short(a, 40)
        if len(out) >= 8 or total + _wc(q) + _wc(a2) > 330: break
        out.append((q, a2)); total += _wc(q) + _wc(a2)
    body = '<div class="faq">%s</div>' % "".join('<details%s><summary>%s</summary><p>%s</p></details>' % (" open" if i == 0 else "", html.escape(q), _esc_ans(a)) for i, (q, a) in enumerate(out))
    return out, body

def _sources(state, extra=()):
    items = []
    nm, url = _board(state) if state else (None, None)
    if url: items.append('<li><a href="%s" rel="noopener">%s</a>: licensing rules, applications and fees.</li>' % (html.escape(url), html.escape(nm)))
    items.append('<li><a href="%s" rel="noopener">NFPA 70, National Electrical Code</a>: the code the exam questions are written to.</li>' % NFPA_URL)
    items += list(extra)
    return ('<p>Exam facts on this page come from the candidate information summarized in our %s product research; board websites were checked on %s. Rules, fees and code editions change, so confirm with %s before you apply.</p><ul>%s</ul>'
            % (html.escape(state) if state else "state", nice_day(BOARDS_CHECKED), html.escape(_the(nm)) if state else "your state board", "".join(items)))

def _price_range(state, level):
    ps = products_for(state, level, years[0])
    if not ps: return None, None, []
    return min(float(p["price"]) for p in ps), max(float(p["price"]) for p in ps), ps

def _posts_for(level, k=3):
    lv = level.lower()
    pick = [q for q in POSTS if lv in [t.lower() for t in q["tags"]]] or POSTS
    return pick[:k]

# ---------------------------------------------------------------- page writer
gtpl = open(os.path.join(ROOT, "store", "guide.html"), encoding="utf-8").read()
def guide_page(parts, title, desc, h1, lead, takeaways, secs, faq_pairs, crumbs, cta, related_html, extra_ld=()):
    rel = "../" * len(parts); path = "/".join(parts) + "/"
    lds = [crumbs_ld(crumbs)] + ([faq_ld(faq_pairs)] if faq_pairs else []) + list(extra_ld)
    body = _render_sections(secs)
    words_n = _wc(lead) + _wc(body) + sum(_wc(t) for t in takeaways)
    crumb_html = "".join(('<a href="%s">%s</a><span>/</span>' % (rel + cp if cp else (rel or "./"), html.escape(cn))) if i < len(crumbs) - 1 else html.escape(cn) for i, (cn, cp) in enumerate(crumbs))
    desc = trim_desc(desc)
    out = (gtpl.replace("{{TITLE}}", html.escape(title)).replace("{{DESC}}", html.escape(desc)).replace("{{BRAND}}", html.escape(BRAND))
           .replace("{{CANONICAL}}", ('<link rel="canonical" href="%s">\n' % absurl(path)) if SITE else "")
           .replace("{{OGIMAGE}}", ('<meta property="og:image" content="%s">\n' % html.escape(CFG.get("logo"))) if CFG.get("logo") else "")
           .replace("{{HEAD_EXTRA}}", head_extra(path, title, desc, CFG.get("logo"), rel, False, lds))
           .replace("{{ASSETS_HEAD}}", '<link rel="stylesheet" href="%sshared/base.css">\n<link rel="stylesheet" href="%sshared/store.css">' % (rel, rel))
           .replace("{{ASSETS_SEARCH}}", '<script src="%sshared/catalog.js" defer></script>\n<script src="%sshared/search.js" defer></script>\n<script src="%sshared/track.js" defer></script>' % (rel, rel, rel))
           .replace("{{NAV_TOOLS}}", nav_tools('<a class="btn btn-buy" href="%s#packs">Pick my package</a>' % rel)).replace("{{FOOTER}}", footer(rel, years[0]))
           .replace("{{ROUTE}}", json.dumps({"depth": len(parts), "guide": True})).replace("{{REL}}", rel).replace("{{HOME}}", rel or "./")
           .replace("{{CRUMB_HTML}}", crumb_html).replace("{{H1}}", html.escape(h1)).replace("{{LEAD}}", html.escape(lead))
           .replace("{{UPDATED}}", TODAY).replace("{{UPDATED_NICE}}", nice_day(TODAY)).replace("{{READ_MIN}}", str(max(1, round(words_n / 220))))
           .replace("{{TAKEAWAYS_HTML}}", takeaways_html(takeaways)).replace("{{TOC_HTML}}", '<p class="toc-h">On this page</p>' + _toc(secs)).replace("{{BODY_HTML}}", body)
           .replace("{{CTA_KICKER}}", html.escape(cta[0])).replace("{{CTA_TITLE}}", html.escape(cta[1])).replace("{{CTA_TEXT}}", html.escape(cta[2])).replace("{{CTA_URL}}", cta[3]).replace("{{CTA_LABEL}}", html.escape(cta[4]))
           .replace("{{RELATED_HTML}}", related_html))
    d = os.path.join(ROOT, *parts); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(anchor_ids(out))
    if SITE: urls.append(absurl(path))
    return path

def _related(cols):
    inner = "".join("<div><h3>%s</h3><ul>%s</ul></div>" % (html.escape(h), "".join('<li><a href="%s">%s</a></li>' % (u, html.escape(t)) for t, u in items)) for h, items in cols if items)
    return '<section class="related-pages" style="background:transparent;padding:0;margin-top:2.5rem"><div class="wrap" style="padding:0"><h2 id="related-pages" style="font-size:1.3rem;text-transform:none">Related pages</h2><div class="rp-cols">%s</div></div></section>' % inner

def _lead(parts, lo=40, hi=60, filler=""):
    """Join sentences into a 40 to 60 word opening answer."""
    out = []
    for s in [x for x in parts if x]:
        if out and _wc(" ".join(out + [s])) > hi: continue
        out.append(s)
    txt = " ".join(out)
    fillers = filler if isinstance(filler, (list, tuple)) else [filler]
    for fl in fillers:
        if _wc(txt) >= lo or not fl: break
        if _wc(txt + " " + fl) <= hi: txt = (txt + " " + fl).strip()
    if _wc(txt) > hi:  # cut at the last sentence that fits
        ss, acc = _sentences(txt), []
        for s in ss:
            if _wc(" ".join(acc + [s])) > hi: break
            acc.append(s)
        txt = " ".join(acc) if _wc(" ".join(acc)) >= lo else " ".join(txt.split()[:hi]).rstrip(",;:") + "."
    return txt

def _strip_lead_in(a):
    a = re.sub(r"^(Yes|No)[.,]\s*", "", a.strip())
    return a[0].upper() + a[1:] if a else a

# ---------------------------------------------------------------- level guide
def level_guide(state, level):
    sl = slug(state); lv = level.lower(); other = "Master" if level == "Journeyman" else "Journeyman"
    items = STATE_FAQS.get((state, level), [])
    c = classify(items); SHOWN.clear()
    nm, url = _board(state)
    lo, hi, ps = _price_range(state, level)
    yr = years[0]
    used = set()
    def take(key, n=3):
        pairs = [p for p in c.get(key, []) if p not in used][:n]
        h, u = _answers_html(pairs, n)
        used.update(u); return h, u

    # facts table (first sentence of each answer)
    def fact(key):
        return _short(_strip_lead_in(c[key][0][1]), 34) if c.get(key) else ""
    rows = [("Licensing authority", re.sub(r"^the ", "", _board_link(state))),
            ("Experience", html.escape(fact("hours") or ("About 8,000 hours in most states; confirm with the board." if level == "Journeyman" else "Usually 12,000 hours or years as a journeyman; confirm with the board."))),
            ("Exam vendor", html.escape(fact("vendor") or "Named in the candidate bulletin")),
            ("Questions", html.escape(fact("questions") or "Listed in the candidate bulletin")),
            ("Time allowed", html.escape(fact("time") or "Listed in the candidate bulletin")),
            ("Passing score", html.escape(fact("score") or "Usually 70 to 75 percent")),
            ("Code book", html.escape(fact("nec") or fact("open") or "Open book on most programs; check the edition in the bulletin")),
            ("Prep packages", ("%d packages, %s to %s, built on the %s NEC" % (len(ps), money(lo), money(hi), yr)) if ps else "See the packages page")]
    table = '<table><caption>%s %s electrician license at a glance</caption><tbody>%s</tbody></table>' % (html.escape(state), lv, "".join("<tr><th scope=\"row\">%s</th><td>%s</td></tr>" % (k, v) for k, v in rows))

    secs = []
    secs.append(_sec("at-a-glance", "%s %s electrician license at a glance" % (state, lv),
                     _p("The table below pulls together the %s %s electrician facts candidates ask about most, from experience hours to the pass mark. Every row is explained in its own section further down the page." % (html.escape(state), lv)) + table))
    h, _ = take("regulator", 2)
    secs.append(_sec("who-issues", "Who issues the %s %s electrician license?" % (state, lv),
                     _p("%s %s electrician licensing runs through %s." % (html.escape(state), lv, _board_link(state))) + h,
                     filler="Applications, experience verification, exam approval and license issuance all go through that authority. Check its website for the current application form and fee before you schedule anything."))
    h, _ = take("hours", 3)
    secs.append(_sec("experience", "How much experience do you need for the %s %s license?" % (state, lv),
                     _p("Experience is the first gate for any %s %s electrician applicant." % (html.escape(state), lv)) + (h or _p(LEVEL_FALLBACK["hours"][level])),
                     filler="Keep pay stubs, employer letters and apprenticeship records as you go. Boards verify hours, and a missing employer signature is the most common reason an application is sent back. Our guide to documenting hours walks through it."))
    vendor_name = ""
    if c.get("vendor"):
        m = re.search(r"\b(PSI|Prov|Pearson VUE|Prometric|ICC|NASCLA|Experior)\b", c["vendor"][0][1])
        vendor_name = m.group(1) if m else ""
    steps = ["Confirm the exact license you need with %s, since some states split journeyman, master and contractor credentials across different offices." % _board_link(state),
             "Document your experience hours with employer letters or apprenticeship records, matching the form the board publishes.",
             "Submit the application and fee, then wait for approval to test.",
             "Schedule the exam with %s once the approval notice arrives." % (html.escape(vendor_name) if vendor_name else "the testing vendor named in your approval"),
             "Study the NEC edition named in your candidate bulletin, then sit the exam.",
             "Pass, pay any license fee and note the renewal date and continuing education rules."]
    secs.append(_sec("how-to-apply", "How do you get approved to take the %s %s exam?" % (state, lv),
                     _p("Getting from application to exam seat in %s follows six steps for most %s candidates." % (html.escape(state), lv)) + "<ol>%s</ol>" % "".join("<li>%s</li>" % s for s in steps)))
    ex = []
    for k in ("vendor", "questions", "time", "score"):
        h, _ = take(k, 1); ex.append(h)
    exam_html = "".join(ex)
    secs.append(_sec("the-exam", "What is on the %s %s electrician exam?" % (state, lv),
                     _p("The %s %s exam tests the National Electrical Code, theory and calculations under a time limit." % (html.escape(state), lv)) + (exam_html or _p(LEVEL_FALLBACK["exam"])),
                     filler="Expect questions on branch circuits, feeders, services, grounding and bonding, wiring methods, box and conduit fill, motors and load calculations. %s" % ("Master candidates also see services, transformers and contractor responsibilities." if level == "Master" else "Calculations usually make up a fifth to a third of the questions.")))
    h1_, _ = take("nec", 1); h2_, _ = take("open", 2)
    secs.append(_sec("code-book", "Can you bring the code book into the %s exam?" % state,
                     _p("Code book rules decide how you should study for the %s %s exam." % (html.escape(state), lv)) + (h1_ + h2_ or _p(LEVEL_FALLBACK["open"])),
                     filler="Practise with the same edition you will carry into the exam room, tabbed the same way, so finding an article under the clock is automatic. Our guide on tabbing the NEC shows a layout that works."))
    posts = _posts_for(level)
    study = ("<p>Six to eight weeks at about 90 minutes a day is enough for most %s %s candidates. Split the time three ways:</p><ul>"
             "<li>Code navigation: find any article in under 60 seconds.</li><li>Calculations: work load, voltage drop and box fill problems until they are routine.</li>"
             "<li>Timed practice: sit at least 2 full-length practice exams in the last 2 weeks.</li></ul>"
             "<p>Start with <a href=\"../../how-to-pass-the-electrician-exam/\">how to pass the electrician exam</a>, then read %s.</p>") % (html.escape(state), lv, ", ".join('<a href="../../blog/%s/">%s</a>' % (q["slug"], html.escape(q["title"])) for q in posts[:2]))
    secs.append(_sec("study-plan", "How should you study for the %s %s exam?" % (state, lv), study))
    if ps:
        pk = "<ul>%s</ul>" % "".join('<li><a href="%s/%s/">%s</a>: %s</li>' % (yr, p["tierSlug"], html.escape(p["tierName"]), money(p["price"])) for p in ps)
        secs.append(_sec("packages", "Which %s %s prep package fits?" % (state, lv),
                         _p("Every %s %s package below includes the %s study guide with 12 practice exams and 2 full-length final exams, built on the %s National Electrical Code. Higher tiers add the code book, tabs, a calculations guide, flash cards and online practice." % (html.escape(state), lv, yr, yr)) + pk
                         + _p('Compare them side by side on the <a href="%s/">%s %s packages page</a>.' % (yr, html.escape(state), lv))))
    rest = [(it["q"], it["a"]) for it in items if (it["q"], it["a"]) not in used]
    faq_pairs = []
    if len(rest) >= 3:
        faq_pairs, fbody = _faq_block(rest)
        secs.append(_sec("faq", "%s %s electrician FAQ" % (state, level), _p("Other questions %s %s candidates ask often, answered briefly from the same sources as the rest of this guide." % (html.escape(state), lv)) + fbody))
    secs.append(_sec("sources", "Sources for this %s guide" % state, _sources(state)))

    hours_s = _short(_strip_lead_in(c["hours"][0][1]), 30) if c.get("hours") else LEVEL_FALLBACK["hours"][level].split(". ")[0] + "."
    reg_s = _short(c["regulator"][0][1], 30) if c.get("regulator") else ""
    lead = _lead(["To become a %s electrician in %s, you apply through %s." % (lv, state, _the(re.sub(r"\s*\(.*?\)", "", nm))), hours_s,
                  (_short(c["score"][0][1], 20) if c.get("score") else ""), reg_s],
                 filler=["This guide covers eligibility, the exam format, the code book rules and the prep packages built for the %s NEC." % yr, "The exam is timed and built on the National Electrical Code.", "Details follow below."])
    tk = [_short(s, 30) for s in [fact("hours"), fact("questions"), fact("score"),
                      ("Prep packages from %s to %s, all built on the %s NEC." % (money(lo), money(hi), yr)) if ps else ""] if s][:4]
    title = "%s %s Electrician License: Requirements & Exam" % (state, level)
    if len(title) > 60: title = "%s %s Electrician License Requirements" % (state, level)
    if len(title) > 60: title = "%s %s Electrician License" % (state, level)
    desc = "How to get a %s %s electrician license: %s experience, the exam format, code book rules and prep packages for the %s NEC." % (state, lv, "required" if not c.get("hours") else "the", yr)
    crumbs = [("Home", ""), ("Electrician license", "electrician-license/"), (state, "%s/" % sl), (level, "%s/%s/" % (sl, lv))]
    cta = ("%s %s exam" % (state, lv), "Ready to study for the %s %s exam?" % (state, lv), "Packages built on the %s NEC, from the study guide alone to the Ultimate Combo." % yr, "%s/" % yr, "See %s %s packages" % (state, lv))
    nb = NEIGHBORS.get(state, [])[:4]
    related = _related([("%s guides" % state, [("%s electrician license overview" % state, "../"), ("%s %s license guide" % (state, other.lower()), "../%s/" % other.lower()), ("%s %s packages" % (state, lv), "%s/" % yr)]),
                        ("Nearby states", [("%s %s license" % (x, lv), "../../%s/%s/" % (slug(x), lv)) for x in nb]),
                        ("National guides", [(PILLAR_TITLES[k], "../../%s/" % k) for k in PILLARS])])
    return guide_page([sl, lv], title, desc, "%s %s electrician license: requirements and exam" % (state, lv), lead, tk, secs, faq_pairs, crumbs, cta, related)

# ---------------------------------------------------------------- state pillar
def state_pillar(state):
    sl = slug(state)
    cj = classify(STATE_FAQS.get((state, "Journeyman"), [])); cm = classify(STATE_FAQS.get((state, "Master"), [])); SHOWN.clear()
    nm, url = _board(state)
    def f(c, k, w=26): return _short(_strip_lead_in(c[k][0][1]), w) if c.get(k) else ""
    lj, hj, pj = _price_range(state, "Journeyman"); lm, hm, pm = _price_range(state, "Master")
    rows = [("Experience", f(cj, "hours") or "About 8,000 hours in most states", f(cm, "hours") or "Usually 12,000 hours or years as a journeyman"),
            ("Exam vendor", f(cj, "vendor") or "In the candidate bulletin", f(cm, "vendor") or "In the candidate bulletin"),
            ("Questions and time", " ".join(x for x in (f(cj, "questions", 18), f(cj, "time", 18)) if x) or "In the candidate bulletin", " ".join(x for x in (f(cm, "questions", 18), f(cm, "time", 18)) if x) or "In the candidate bulletin"),
            ("Passing score", f(cj, "score", 18) or "Usually 70 to 75 percent", f(cm, "score", 18) or "Usually 70 to 75 percent"),
            ("Prep packages", ("%s to %s" % (money(lj), money(hj))) if pj else "None listed", ("%s to %s" % (money(lm), money(hm))) if pm else "None listed")]
    table = ('<table><caption>%s journeyman and master electrician licenses compared</caption><thead><tr><th scope="col">Topic</th><th scope="col"><a href="journeyman/">Journeyman</a></th><th scope="col"><a href="master/">Master</a></th></tr></thead><tbody>%s</tbody></table>'
             % (html.escape(state), "".join("<tr><th scope=\"row\">%s</th><td>%s</td><td>%s</td></tr>" % (html.escape(a), html.escape(b), html.escape(c_)) for a, b, c_ in rows)))
    secs = []
    secs.append(_sec("compare", "%s journeyman vs master electrician license" % state,
                     _p("%s candidates usually earn the journeyman license first and the master license several years later. The table compares both at a glance; each column links to the full guide." % html.escape(state)) + table))
    reg = [p for p in (cj.get("regulator", []) + cm.get("regulator", []))][:2]
    rh, _ = _answers_html(reg, 2)
    secs.append(_sec("who-regulates", "Who regulates electricians in %s?" % state,
                     _p("Electrician licensing in %s is handled by %s." % (html.escape(state), _board_link(state))) + rh,
                     filler="That authority sets the experience rules, approves candidates to test and issues the license. Contractor licenses, where a state has them, can sit with a different office, so check which one covers the work you plan to do."))
    for lv, c, other_short in (("Journeyman", cj, "journeyman"), ("Master", cm, "master")):
        bits = [f(c, "hours", 40), " ".join(x for x in (f(c, "questions", 25), f(c, "time", 25)) if x), f(c, "score", 25)]
        body = _p("The %s %s license is the %s step." % (html.escape(state), lv.lower(), "first licensed" if lv == "Journeyman" else "senior")) + "".join(_p(html.escape(b)) for b in bits if b)
        body += _p('Read the full <a href="%s/">%s %s electrician license guide</a> for the application steps, the code book rules and a study plan.' % (lv.lower(), html.escape(state), lv.lower()))
        secs.append(_sec(lv.lower(), "How do you become a %s electrician in %s?" % (lv.lower(), state), body,
                         filler=LEVEL_FALLBACK["hours"][lv]))
    nec = (cj.get("nec") or cm.get("nec") or [])[:1]; op = (cj.get("open") or cm.get("open") or [])[:1]
    nh, _ = _answers_html(nec + op, 2)
    secs.append(_sec("nec-edition", "Which NEC edition does the %s exam use?" % state,
                     _p("The code edition on the %s exam is set by the board and printed in the candidate bulletin." % html.escape(state)) + (nh or _p(LEVEL_FALLBACK["open"])),
                     filler="States adopt new NEC editions on their own schedule, so the edition you study must match the bulletin rather than the newest printing. Our prep packages are built on the %s NEC, and our fulfillment center also carries earlier editions." % years[0]))
    rc = (cj.get("reciprocity") or cm.get("reciprocity") or [])[:1]
    rch, _ = _answers_html(rc, 1)
    nb = NEIGHBORS.get(state, [])[:5]
    secs.append(_sec("reciprocity", "Can you use %s electrician license in another state?" % _a(state),
                     _p("Moving %s license depends on agreements between boards, and they change." % _a(html.escape(state))) + rch
                     + _p('Licenses do not transfer automatically; each board decides which states it recognizes and usually still wants proof of hours and a clean record. Neighboring guides: %s. Our article on <a href="../blog/moving-your-electrician-license-to-another-state-reciprocity/">electrician license reciprocity</a> explains how the process works.' % ", ".join('<a href="../%s/">%s</a>' % (slug(x), html.escape(x)) for x in nb))))
    pk = []
    for lv, ps in (("Journeyman", pj), ("Master", pm)):
        if ps: pk.append('<li><a href="%s/%s/">%s %s packages</a>: %d options from %s to %s.</li>' % (lv.lower(), years[0], html.escape(state), lv.lower(), len(ps), money(min(float(p["price"]) for p in ps)), money(max(float(p["price"]) for p in ps))))
    secs.append(_sec("exam-prep", "%s electrician exam prep" % state,
                     _p("Every %s package includes the %s state study guide with 12 practice exams and 2 full-length final exams, built on the %s National Electrical Code." % (html.escape(state), years[0], years[0])) + "<ul>%s</ul>" % "".join(pk)))
    seen = set(); rest = []
    for c in (cj, cm):
        for k in ("other", "contractor", "renew", "topics", "regulator", "hours"):
            for q, a in c.get(k, [])[1:] if k in ("regulator", "hours") else c.get(k, []):
                kk = qkey(q)
                if kk in seen: continue
                seen.add(kk); rest.append((q, a))
    faq_pairs = []
    if len(rest) >= 3:
        faq_pairs, fbody = _faq_block(rest)
        secs.append(_sec("faq", "%s electrician license FAQ" % state, _p("More questions %s electricians ask about licensing, answered briefly. The level guides carry the full detail." % html.escape(state)) + fbody))
    secs.append(_sec("sources", "Sources for this %s guide" % state, _sources(state)))
    lead = _lead(["Electrician licenses in %s are issued through %s." % (state, _the(re.sub(r"\s*\(.*?\)", "", nm))),
                  ("Journeyman: " + f(cj, "hours", 22)[:1].lower() + f(cj, "hours", 22)[1:]) if f(cj, "hours") else "", ("Master: " + f(cm, "hours", 22)[:1].lower() + f(cm, "hours", 22)[1:]) if f(cm, "hours") else "",
                  f(cj, "regulator", 30)],
                 filler=["This guide compares both levels and links to the full requirements, exam facts and prep packages for each.", "Both levels are compared below.", "Details follow below."])
    tk = [x for x in ["Licensing authority: %s." % re.sub(r"\s*\(.*?\)", "", nm), f(cj, "hours", 30), f(cm, "hours", 30),
                      ("Prep packages from %s, built on the %s NEC." % (money(min(lj or 1e9, lm or 1e9)), years[0])) if (pj or pm) else ""] if x][:4]
    title = "%s Electrician License: Journeyman & Master Guide" % state
    if len(title) > 60: title = "%s Electrician License Guide" % state
    desc = "How to get an electrician license in %s: who issues it, journeyman and master experience, exam format, NEC edition, reciprocity and prep." % state
    crumbs = [("Home", ""), ("Electrician license", "electrician-license/"), (state, "%s/" % sl)]
    cta = ("%s exam prep" % state, "Studying for a %s electrician exam?" % state, "Journeyman and master packages built on the %s NEC, from the study guide alone to the Ultimate Combo." % years[0], "journeyman/%s/" % years[0], "See %s packages" % state)
    related = _related([("%s guides" % state, [("%s journeyman license" % state, "journeyman/"), ("%s master license" % state, "master/"), ("%s journeyman packages" % state, "journeyman/%s/" % years[0]), ("%s master packages" % state, "master/%s/" % years[0])]),
                        ("Nearby states", [("%s electrician license" % x, "../%s/" % slug(x)) for x in nb]),
                        ("National guides", [(PILLAR_TITLES[k], "../%s/" % k) for k in PILLARS])])
    return guide_page([sl], title, desc, "%s electrician license: journeyman and master" % state, lead, tk, secs, faq_pairs, crumbs, cta, related)

# ---------------------------------------------------------------- national pillars
REGIONS = {"Northeast": ["Connecticut", "Maine", "Massachusetts", "New Hampshire", "Rhode Island", "Vermont", "New Jersey", "New York", "Pennsylvania"],
           "Midwest": ["Illinois", "Indiana", "Michigan", "Ohio", "Wisconsin", "Iowa", "Kansas", "Minnesota", "Missouri", "Nebraska", "North Dakota", "South Dakota"],
           "South": ["Delaware", "Florida", "Georgia", "Maryland", "North Carolina", "South Carolina", "Virginia", "West Virginia", "Alabama", "Kentucky", "Mississippi", "Tennessee", "Arkansas", "Louisiana", "Oklahoma", "Texas"],
           "West": ["Arizona", "Colorado", "Idaho", "Montana", "Nevada", "New Mexico", "Utah", "Wyoming", "Alaska", "California", "Hawaii", "Oregon", "Washington"]}
def _hours_short(c):
    """A short experience figure for the national table: the first hours or years number in the answer."""
    for q, a in c.get("hours", []):
        m = re.search(r"(\d{1,2},\d{3})\s+hours", a)
        if m: return "%s hours" % m.group(1)
    for q, a in c.get("hours", []):
        m = re.search(r"\b(two|three|four|five|\d)\s+years", a, re.I)
        if m: return "%s years" % m.group(1).lower()
    return "Set locally; see the state guide"

def pillar_page(slug_):
    m = PILLAR_DATA[slug_]
    body = m["body"]
    for region, members in REGIONS.items():
        tag = "{{STATES_TABLE:%s}}" % region
        if tag not in body: continue
        rows = []
        for st in [x for x in STATES if x in members]:
            cj = classify(STATE_FAQS.get((st, "Journeyman"), []))
            rows.append('<tr><th scope="row"><a href="../%s/">%s</a></th><td>%s</td><td>%s</td></tr>' % (slug(st), html.escape(st), re.sub(r"^the ", "", _board_link(st)), html.escape(_hours_short(cj))))
        body = body.replace(tag, '<table><caption>Electrician licensing in the %s</caption><thead><tr><th scope="col">State</th><th scope="col">Licensing authority</th><th scope="col">Journeyman experience</th></tr></thead><tbody>%s</tbody></table>' % (region, "".join(rows)))
    posts = [q for q in POSTS if POST_PILLAR.get(q["slug"]) == slug_]
    body = body.replace("{{ARTICLES}}", "<ul>%s</ul>" % "".join('<li><a href="../blog/%s/">%s</a>: %s</li>' % (q["slug"], html.escape(q["title"]), html.escape(_short(q["excerpt"], 24))) for q in posts))
    body = body.replace("{{YEAR}}", years[0]).replace("{{NFPA}}", NFPA_URL)
    parts = re.split(r'(?=<h2 id=")', body)
    lead_html, secs = parts[0], []
    for chunk in parts[1:]:
        mm = re.match(r'<h2 id="([^"]+)">(.*?)</h2>\s*', chunk, re.S)
        secs.append({"id": mm.group(1), "h": html.unescape(mm.group(2)), "body": chunk[mm.end():]})
    faq_pairs = []
    for s in secs:
        if s["id"] == "faq":
            faq_pairs = [(html.unescape(re.sub(r"<[^>]+>", "", q)), html.unescape(re.sub(r"<[^>]+>", "", a))) for q, a in re.findall(r"<summary>(.*?)</summary>\s*<p>(.*?)</p>", s["body"], re.S)]
    others = [(PILLAR_TITLES[k], "../%s/" % k) for k in PILLARS if k != slug_]
    related = _related([("Other guides", others), ("Popular states", [("%s electrician license" % s, "../%s/" % slug(s)) for s in ("Texas", "Florida", "California", "Georgia", "North Carolina")]), ("Shop", [("Compare the five packages", "../#compare"), ("Every state and level", "../#states"), ("Electrician exam FAQ", "../faq/")])])
    cta = ("Exam prep", "Pick your state and level", "Every package starts with the state study guide, 12 practice exams and 2 full-length finals, built on the %s NEC." % years[0], "../#packs", "Pick my package")
    lead = html.unescape(re.sub(r"<[^>]+>", "", lead_html)).strip()
    return guide_page([slug_], m["title"], m["description"], m["h1"], lead, m["takeaways"], secs, faq_pairs, [("Home", ""), (m["crumb"], slug_ + "/")], cta, related)

# ---------------------------------------------------------------- run
def build_guides():
    for s in PILLARS:
        shutil.rmtree(os.path.join(ROOT, s), ignore_errors=True)
        pillar_page(s)
    n = len(PILLARS)
    for st in STATES:
        if not os.path.isdir(os.path.join(ROOT, slug(st))): continue
        state_pillar(st); n += 1
        for lv in ("Journeyman", "Master"):
            if (st, lv) in STATE_FAQS or products_for(st, lv, years[0]):
                level_guide(st, lv); n += 1
    print("Guides: %d pages (4 national pillars, state pillars, level guides)" % n)
    return n

def faq_redirect(st, lv):
    """The old /faq/<state>/<level>/ page: its answers now live in the level guide."""
    target = absurl("%s/%s/" % (slug(st), lv.lower()))
    d = os.path.join(ROOT, "faq", slug(st), lv.lower()); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Moved</title><meta name="robots" content="noindex"><link rel="canonical" href="%s"><meta http-equiv="refresh" content="0; url=%s#faq"><script>location.replace(%s)</script></head><body><p>This page has moved to <a href="%s">%s</a>.</p></body></html>'
                                                                  % (html.escape(target), html.escape(target), json.dumps(target + "#faq"), html.escape(target), html.escape(target)))
