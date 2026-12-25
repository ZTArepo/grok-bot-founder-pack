#!/usr/bin/env python3
"""render.py: turns a brand file and a content file into finished social posts (PNG). The bot writes the words; this lays them out.

  render.py check               say whether Chromium is found, and what to install if not
  render.py CONTENT.json        make every post in it, into a new folder next to it, plus a contact sheet
  render.py sheet FOLDER        make one contact sheet of every PNG in FOLDER
  render.py pdf PAGE.html NEW.pdf  print a page, as quote.py does
  render.py                     render the examples in tools/posts/examples (a quick test on a fresh clone)

CONTENT.json:  {"brand": "brand.json", "posts": [{"kind": "offer", "format": "square", "headline": "...", ...}, ...]}
brand.json:    {"name": "...", "colours": ["#0B4F8A", "#F2B705"], "phone": "...", "website": "...", "handle": "...",
                "logo": "logo.png" or null, "type": "sturdy" | "slab" | "classic", "language": "en" | "fr" | "es"}
Kinds, fields and formats are in tools/posts/README.md. Needs Chromium or Chrome and nothing else.
It only prints what it was given: it never adds a phone number, price, review, star rating or claim.
Text never sits on a photo. It never replaces a file: each run writes a new folder.
"""
import base64, colorsys, glob, html, json, os, re, shutil, subprocess, sys, tempfile
from contextlib import ExitStack
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
SIZES = {"square": (1080, 1080), "portrait": (1080, 1350), "story": (1080, 1920), "landscape": (1200, 628), "carousel": (1080, 1350)}
KINDS = {  # kind: (required fields, optional fields)
    "tip": (["title", "points"], ["end", "photo"]),
    "offer": (["headline"], ["detail", "price", "until", "photo"]),
    "before_after": (["headline", "before", "after"], ["detail"]),
    "review": (["quote", "who"], ["stars", "source"]),
    "hiring": (["role", "apply"], ["headline", "points"]),
    "hours": (["hours"], ["headline", "note"]),
    "event": (["headline", "when"], ["where", "detail", "photo"]),
    "number": (["number", "caption"], ["note"]),
    "team": (["name", "role"], ["text", "photo"]),
    "faq": (["question", "answer"], []),
    "photo": (["photo"], ["headline"]),
}
COMMON = ["kind", "format", "label", "file", "focus", "turn"]
PHOTO_FIELDS = ("photo", "before", "after")
LABELS = {
    "en": {"tip": "Tip", "offer": "Offer", "review": "What customers say", "hiring": "We're hiring", "hours": "Opening hours",
           "event": "Event", "number": "By the numbers", "team": "Meet the team", "faq": "You asked", "before": "Before", "after": "After",
           "before_after": "Before and after", "swipe": "Swipe", "end": "Need a hand?", "until": "Until", "apply": "How to apply",
           "q": "Q", "a": "A", "call": "Call", "web": "Online", "follow": "Follow", "where": "Where"},
    "fr": {"tip": "Astuce", "offer": "Offre", "review": "Ils en parlent", "hiring": "On recrute", "hours": "Horaires",
           "event": "Événement", "number": "En chiffres", "team": "L'équipe", "faq": "Vos questions", "before": "Avant", "after": "Après",
           "before_after": "Avant / après", "swipe": "Faites défiler", "end": "Une question ?", "until": "Jusqu'au", "apply": "Pour postuler",
           "q": "Q", "a": "R", "call": "Appelez", "web": "En ligne", "follow": "Suivez-nous", "where": "Où"},
    "es": {"tip": "Consejo", "offer": "Oferta", "review": "Lo que dicen", "hiring": "Buscamos personal", "hours": "Horario",
           "event": "Evento", "number": "En cifras", "team": "El equipo", "faq": "Nos preguntan", "before": "Antes", "after": "Después",
           "before_after": "Antes y después", "swipe": "Desliza", "end": "¿Te ayudamos?", "until": "Hasta el", "apply": "Cómo aplicar",
           "q": "P", "a": "R", "call": "Llama", "web": "En línea", "follow": "Síguenos", "where": "Dónde"},
}
TYPES = {"sturdy": ("Archivo", 860, "70%", "uppercase", 0.92), "slab": ("Zilla Slab", 700, "100%", "uppercase", 0.95),
         "classic": ("DM Serif Display", 400, "100%", "none", 1.0)}
CHROMES = ["chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "chrome", "headless_shell", "chrome-headless-shell"]


def fail(msg):
    sys.exit("ERROR: " + msg)


# ---------- Chromium, driven through its debugging pipe so one browser renders every image ----------

def find_chrome():
    if os.environ.get("CHROME"):  # asked for one browser: use it or say so, never quietly use another
        return shutil.which(os.environ["CHROME"]) or fail(f"CHROME is set to {os.environ['CHROME']}, which is not a program that can run. Fix the path or unset CHROME.")
    found = [shutil.which(c) or "" for c in CHROMES]
    found += sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium*/chrome-linux*/chrome")))
    return next((c for c in found if c and os.access(c, os.X_OK)), None)


class Chrome:
    def __init__(self):
        exe = find_chrome()
        if not exe:
            fail("Chromium is not installed. Run: python3 tools/posts/render.py check")
        with ExitStack() as cleanup:
            self.start(exe, cleanup)
            self.cleanup = cleanup.pop_all()

    def start(self, exe, cleanup):
        tmp = cleanup.enter_context(tempfile.TemporaryDirectory(prefix="posts-chrome-"))
        to_chrome, self.out = os.pipe()
        cleanup.callback(os.close, self.out)
        args = [exe, "--headless", "--remote-debugging-pipe", "--no-first-run", "--no-default-browser-check", "--disable-gpu",
                "--hide-scrollbars", "--mute-audio", "--disable-extensions", "--disable-dev-shm-usage", "--force-color-profile=srgb",
                "--font-render-hinting=none", f"--user-data-dir={tmp}/profile", "about:blank"]
        if os.geteuid() == 0:
            args.insert(1, "--no-sandbox")
        with ExitStack() as child:
            child.callback(os.close, to_chrome)
            self.inp, from_chrome = os.pipe()
            child.callback(os.close, from_chrome)
            cleanup.callback(os.close, self.inp)
            self.p = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                      env={**os.environ, "TMPDIR": tmp}, close_fds=False,
                                      preexec_fn=lambda: (os.dup2(to_chrome, 3), os.dup2(from_chrome, 4),
                                                          os.set_inheritable(3, True), os.set_inheritable(4, True)))
            cleanup.callback(self.stop)
        self.n, self.buf, self.events = 0, b"", []
        target = self.send("Target.createTarget", url="about:blank")["targetId"]
        self.session = self.send("Target.attachToTarget", targetId=target, flatten=True)["sessionId"]
        self.send("Page.enable", s=True)

    def read(self):
        while b"\0" not in self.buf:
            chunk = os.read(self.inp, 1 << 20)
            if not chunk:
                fail("Chromium stopped unexpectedly. Run: python3 tools/posts/render.py check")
            self.buf += chunk
        msg, self.buf = self.buf.split(b"\0", 1)
        return json.loads(msg)

    def send(self, method, s=False, **params):
        self.n += 1
        msg = {"id": self.n, "method": method, "params": params, **({"sessionId": self.session} if s else {})}
        try:
            os.write(self.out, json.dumps(msg).encode() + b"\0")
        except BrokenPipeError:
            fail("Chromium stopped unexpectedly. Run: python3 tools/posts/render.py check")
        while True:
            m = self.read()
            if m.get("id") == self.n:
                if "error" in m:
                    fail(f"Chromium refused {method}: {m['error'].get('message')}")
                return m["result"]
            self.events.append(m.get("method"))

    def load(self, path, w, h):
        self.send("Emulation.setDeviceMetricsOverride", s=True, width=w, height=h, deviceScaleFactor=1, mobile=False)
        self.events = []
        self.send("Page.navigate", s=True, url="file://" + path)
        while "Page.loadEventFired" not in self.events:
            self.events.append(self.read().get("method"))

    def run(self, js):
        r = self.send("Runtime.evaluate", s=True, expression=js, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in r:
            fail("The page script failed: " + json.dumps(r["exceptionDetails"])[:400])
        return r["result"].get("value")

    def shot(self, path, w, h):
        data = self.send("Page.captureScreenshot", s=True, format="png", clip={"x": 0, "y": 0, "width": w, "height": h, "scale": 1})["data"]
        with open(path, "xb") as f:
            f.write(base64.b64decode(data))

    def pdf(self, path):
        data = self.send("Page.printToPDF", s=True, printBackground=True, preferCSSPageSize=True)["data"]
        with open(path, "xb") as f:
            f.write(base64.b64decode(data))

    def stop(self):
        # Chrome may close its debugging pipe before replying to Browser.close.
        try:
            os.write(self.out, b'{"id":0,"method":"Browser.close"}\0')
        except BrokenPipeError:
            pass
        try:
            self.p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.p.kill()
            self.p.wait()

    def close(self):
        self.cleanup.close()


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")


def check():
    exe = find_chrome()
    if not exe:
        print("MISSING Chromium. Install one of these, then run check again:\n"
              "  Debian:         sudo apt-get install -y chromium fonts-noto-color-emoji\n"
              "  Ubuntu:         wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb\n"
              "                  sudo apt-get install -y ./google-chrome-stable_current_amd64.deb\n"
              "  Fedora:         sudo dnf install -y chromium\n"
              "  Or set CHROME=/path/to/chrome if it is installed somewhere else.")
        sys.exit(1)
    print("ok      Chromium: " + exe)
    fonts = [f for f in ("Archivo.woff2", "ZillaSlab-Bold.woff2", "DMSerifDisplay.woff2") if not os.path.exists(os.path.join(HERE, "fonts", f))]
    print(("MISSING fonts: " + ", ".join(fonts)) if fonts else "ok      fonts")
    with tempfile.TemporaryDirectory() as d:
        page = os.path.join(d, "t.html")
        open(page, "w").write("<body style='margin:0;background:#123'></body>")
        c = Chrome()
        try:
            c.load(page, 300, 200)
            c.shot(os.path.join(d, "t.png"), 300, 200)
        finally:
            c.close()
        print("ok      test render" if png_size(os.path.join(d, "t.png")) == (300, 200) else "FAIL    test render gave the wrong size")


# ---------- colour: every text colour is checked against what it sits on ----------

def rgb(hexstr, field):
    m = re.fullmatch(r"#?([0-9a-fA-F]{6}|[0-9a-fA-F]{3})", str(hexstr).strip())
    if not m:
        fail(f"brand {field} '{hexstr}' is not a colour. Write it like #1F4E79.")
    h = m.group(1) if len(m.group(1)) == 6 else "".join(ch * 2 for ch in m.group(1))
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def hexs(c):
    return "#" + "".join(f"{round(max(0, min(1, v)) * 255):02X}" for v in c)


def lum(c):
    return sum(k * (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for k, v in zip((0.2126, 0.7152, 0.0722), c))


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def palette(brand, notes):
    cols = brand["colours"] if isinstance(brand["colours"], list) else [brand["colours"]]
    if not cols:
        fail("brand file is missing 'colours'. Give one or two, like [\"#1F4E79\", \"#F2B705\"].")
    a = rgb(cols[0], "colours")
    h, l, s = colorsys.rgb_to_hls(*a)
    ink = colorsys.hls_to_rgb(h, 0.10, min(s, 0.35))
    paper = colorsys.hls_to_rgb(h, 0.955, min(s, 0.30))
    b = rgb(cols[1], "colours") if len(cols) > 1 else (paper if lum(a) < 0.18 else ink)
    if contrast(a, b) < 1.25:  # two colours too alike to tell apart as blocks
        b = paper if lum(a) < 0.18 else ink
        notes.append(f"colours {cols[0]} and {cols[1]} are too alike to block against each other, so the second block uses {hexs(b)}")
    p = {"a": a, "b": b, "ink": ink, "paper": paper}
    p["foot"] = ink if contrast(a, ink) >= 1.6 else (b if contrast(a, b) >= 1.6 else paper)

    def on(bg, want=None, need=4.5, name=""):
        """The colour for text on bg: the brand colour asked for if it is readable, otherwise ink or paper."""
        if want is not None and contrast(want, bg) >= need:
            return want
        best = max((ink, paper, (0, 0, 0), (1, 1, 1)), key=lambda c: contrast(c, bg))
        best = ink if contrast(ink, bg) >= need else paper if contrast(paper, bg) >= need else best
        if want is not None and name:
            notes.append(f"contrast: {name} {hexs(want)} on {hexs(bg)} is only {contrast(want, bg):.1f}:1, used {hexs(best)} instead")
        return best
    v = {k: hexs(c) for k, c in p.items()}
    for k in ("a", "b", "ink", "paper", "foot"):
        v["on-" + k] = hexs(on(p[k]))
    v["hi-a"] = hexs(on(a, b, 3.0, "second colour (big text) on main colour"))        # big accent text on the main block
    v["hi-paper"] = hexs(on(paper, a, 3.0, "main colour (big text) on paper"))         # big accent text on paper
    v["hi-ink"] = hexs(on(ink, b if contrast(b, ink) > contrast(a, ink) else a, 3.0))  # accent on dark
    v["hi-foot"] = hexs(on(p["foot"], b if p["foot"] != b else a, 3.0))
    v["plate"], v["on-plate"] = (v["ink"], v["paper"]) if contrast(a, ink) >= 1.6 else (v["b"], v["on-b"])
    return v


# ---------- content ----------

def fill(tpl, ctx):
    """A tiny mustache: {{x}} escaped, {{{x}}} raw, {{#x}}..{{/x}} if or for each, {{^x}}..{{/x}} if not."""
    def substitute(m):
        if m["raw"]:
            return str(ctx.get(m["raw"], ""))
        if m["text"]:
            return html.escape(glue(str(ctx.get(m["text"], ""))))
        neg, key, body = m.group(1) == "^", m.group(2), m.group(3)
        val = ctx.get(key)
        if neg:
            return "" if val else fill(body, ctx)
        if isinstance(val, list):
            return "".join(fill(body, {**ctx, **(x if isinstance(x, dict) else {".": x}), "i": f"{i + 1:02d}", "n": i + 1})
                           for i, x in enumerate(val))
        return fill(body, ctx) if val else ""
    # a one-letter word (a, à, y, o) never ends a line, nor does "in" in "in 5 minutes", and a hyphenated word in a sentence never splits
    glue = lambda t: re.sub(r"(?<=\w)-(?=\w)", "-\u2060" if " " in t else "-", re.sub(r"(?<!\S)(\w|\w{2,3}(?= \d)) ", "\\1\u00a0", t))
    tags = r"{{([#^])([\w-]+)}}(.*?){{/\2}}|{{{(?P<raw>[\w.-]+)}}}|{{(?P<text>[\w.-]+)}}"
    return re.sub(tags, substitute, tpl, flags=re.S)


def data_uri(path, what):
    if not os.path.isfile(path):
        fail(f"{what} not found: {path}")
    ext = os.path.splitext(path)[1].lower()
    mime = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp", ".svg": "image/svg+xml",
            ".gif": "image/gif", ".woff2": "font/woff2"}.get(ext)
    if not mime:
        fail(f"{what} {path} is a {ext or 'file with no extension'}. Use JPG, PNG, WEBP or SVG (convert HEIC photos to JPG first).")
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def local_path(base, name, what, allow_parent=False):
    requested = os.path.join(base, os.path.expanduser(name))
    path = os.path.realpath(requested)
    folder = os.path.dirname(path)
    common = os.path.commonpath([base, folder])
    if common == base or (allow_parent and common == folder and folder == os.path.dirname(os.path.abspath(requested))):
        return path
    fail(f"{what} must stay inside {base}.")


def check_post(n, post, base):
    where = f"post {n}"
    kind = post.get("kind")
    if kind not in KINDS:
        fail(f"{where} has kind '{kind}'. Use one of: {', '.join(KINDS)}.")
    where += f" ({kind})"
    if "file" in post:
        name = post["file"]
        if not isinstance(name, str) or name.strip() in ("", ".", "..") or re.search(r"[/\\:\x00]", name):
            fail(f"{where}: 'file' must be a plain name without a folder.")
    need, may = KINDS[kind]
    for k in need:
        v = post.get(k)
        if v is None or v == "" or v == []:
            fail(f"{where} is missing '{k}'. It needs: {', '.join(need)}. Nothing is made up to fill it.")
    extra = [k for k in post if k not in need + may + COMMON]
    if extra:
        fail(f"{where} has '{extra[0]}', which {kind} does not use. It takes: {', '.join(need + may + COMMON)}.")
    fmts = post.get("format", "square")
    fmts = fmts if isinstance(fmts, list) else [fmts]
    for f in fmts:
        if f not in SIZES:
            fail(f"{where} has format '{f}'. Use one of: {', '.join(SIZES)}.")
        if f == "carousel" and kind != "tip":
            fail(f"{where}: only tip posts can be a carousel. Use square, portrait, story or landscape.")
    for k in ("points",) if "points" in post else ():
        if not isinstance(post[k], list) or not all(isinstance(x, (str, dict)) for x in post[k]):
            fail(f"{where}: 'points' must be a list of short texts, or of {{\"head\": ..., \"text\": ...}}.")
    if kind == "tip" and "carousel" not in fmts and len(post["points"]) > 4:
        fail(f"{where} has {len(post['points'])} points. One image holds 4 at most: use \"format\": \"carousel\" or cut some.")
    if kind == "tip" and len(post["points"]) > 9:
        fail(f"{where} has {len(post['points'])} points. A carousel takes 9 at most, plus cover and last slide.")
    if kind == "hiring" and len(post.get("points") or []) > 4:
        fail(f"{where} has {len(post['points'])} points. Keep it to the 4 that matter most.")
    if kind == "hours":
        if not isinstance(post["hours"], list) or not all(isinstance(r, list) and len(r) == 2 for r in post["hours"]):
            fail(f"{where}: 'hours' must be a list of [\"days\", \"times\"] pairs, like [[\"Mon-Fri\", \"8am-6pm\"]].")
        if len(post["hours"]) > 8:
            fail(f"{where} has {len(post['hours'])} rows of hours. Group days together to make 8 or fewer.")
    if "stars" in post and post["stars"] not in (1, 2, 3, 4, 5):
        fail(f"{where}: 'stars' must be a whole number from 1 to 5, and only the rating the customer really gave.")
    if post.get("turn", 0) not in (0, 90, 180, 270):
        fail(f"{where}: 'turn' must be 90, 180 or 270 (degrees clockwise).")
    for k in PHOTO_FIELDS:
        if post.get(k):
            post[k] = data_uri(local_path(base, post[k], f"{where} {k}"), f"{where} {k}")
    return fmts


def load(content_path):
    if not os.path.isfile(content_path):
        fail(f"content file not found: {content_path}")
    try:
        content = json.load(open(content_path, encoding="utf-8"))
    except json.JSONDecodeError as e:
        fail(f"{content_path} is not valid JSON: {e}")
    base = os.path.dirname(os.path.realpath(content_path))
    if not content.get("brand"):
        fail(f"{content_path} is missing 'brand' (the path to the brand file).")
    brand_path = local_path(base, content["brand"], "brand file", allow_parent=True)
    if not os.path.isfile(brand_path):
        fail(f"brand file not found: {brand_path}")
    brand = json.load(open(brand_path, encoding="utf-8"))
    for k in ("name", "colours"):
        if not brand.get(k):
            fail(f"brand file {brand_path} is missing '{k}'.")
    # "English", "US English", "Français", "es-MX" and "en_US" are all fine. The first language named wins.
    said = str(brand.get("language") or "en").strip().lower()
    words = {"english": "en", "french": "fr", "français": "fr", "francais": "fr", "spanish": "es", "español": "es", "espanol": "es"}
    named = re.findall("|".join(words), said)
    lang = words[named[0]] if named else re.split(r"[^a-z]", said)[0]
    brand["language"], typ = lang, brand.get("type") or "sturdy"
    if brand.get("website"):
        brand["website"] = re.sub(r"^https?://(www\.)?|/$", "", str(brand["website"]).strip(), flags=re.I)
    if lang not in LABELS:
        fail(f"brand 'language' is '{lang}'. Use one of: {', '.join(LABELS)}, and write labels yourself with 'label' for others.")
    if typ not in TYPES:
        fail(f"brand 'type' is '{typ}'. Use one of: {', '.join(TYPES)}.")
    if brand.get("logo"):
        brand["logo"] = data_uri(local_path(os.path.dirname(brand_path), brand["logo"], "brand logo"), "brand logo")
    posts = content.get("posts")
    if not posts:
        fail(f"{content_path} has no 'posts'.")
    return brand, [(p, check_post(i + 1, p, base)) for i, p in enumerate(posts)], base


def pages(post, fmt):
    """Which templates make this post: a carousel is a cover, one slide per point and a last slide."""
    if fmt != "carousel":
        return [(post["kind"], {})]
    pts = post["points"]
    return ([("tip-cover", {"count": len(pts) + 2})] + [("tip-point", {"pt": p, "slide": i + 2, "count": len(pts) + 2})
            for i, p in enumerate(pts)] + [("tip-end", {"slide": len(pts) + 2, "count": len(pts) + 2})])


def context(brand, colours, post, fmt, extra):
    lab = LABELS[brand.get("language", "en")]
    ctx = {**{"L-" + k: v for k, v in lab.items()}, **post, **extra, "fmt": fmt, "brand-name": brand["name"], "logo": brand.get("logo")}
    ctx["L-open"] = {"fr": "«", "es": "«"}.get(brand.get("language"), "“")
    ctx["label"] = post.get("label") or lab.get(post["kind"], "")
    if post["kind"] in ("hiring", "hours") and not post.get("headline"):  # the label becomes the headline, not said twice
        ctx["headline"], ctx["label"] = ctx["label"], ""
    ctx["end"] = post.get("end") or lab["end"]
    ctx["points"] = [p if isinstance(p, dict) else {"text": p} for p in post.get("points") or []]
    ctx["many"] = len(ctx["points"]) > 1  # one point needs no number
    if "pt" in extra:
        pt = extra["pt"] if isinstance(extra["pt"], dict) else {"text": extra["pt"]}
        ctx.update(head=pt.get("head"), text=pt.get("text") or "", i=f"{extra['slide'] - 1:02d}")
    ctx["hours"] = [{"days": d, "times": t} for d, t in post.get("hours") or []] or None
    ctx["stars"] = [{"on": i < post["stars"]} for i in range(5)] if post.get("stars") else []
    ctx["initials"] = "".join(w[0] for w in str(post.get("name", "")).split()[:2]).upper()
    ctx["has-lower"] = any(post.get(k) for k in ("detail", "price", "until"))
    keys = ("phone", "website", "handle")
    ctx["contact"] = [{"v": brand[k], "k": k} for k in keys if brand.get(k)][:3 if fmt == "story" else 2]
    if post["kind"] == "photo":  # one short line, so the picture stays the point
        ctx["contact"] = [{"v": brand[k], "k": k} for k in ("handle", "website", "phone") if brand.get(k)][:1]
    ctx["all-contact"] = [{"v": brand[k], "k": lab[dict(zip(keys, ("call", "web", "follow")))[k]]} for k in keys if brand.get(k)]
    ctx["photo-class"] = "has-photo" if post.get("photo") else "no-photo"
    ctx["footer"] = fill(open(os.path.join(HERE, "templates", "footer.html"), encoding="utf-8").read(), ctx)
    return ctx


def page_html(brand, colours, post, fmt, tpl, extra):
    w, h = SIZES[fmt]
    font, weight, stretch, case, lh = TYPES[brand.get("type", "sturdy")]
    unit = min(w, h * 1.4) / 100  # 1% of the short side; landscape ads get a little more so their text stays readable
    fonts = "".join(f"@font-face{{font-family:'{n}';src:url({data_uri(os.path.join(HERE, 'fonts', f), 'font')}) format('woff2');{x}}}"
                    for n, f, x in [("Archivo", "Archivo.woff2", "font-weight:100 900;font-stretch:62% 125%"),
                                    ("Zilla Slab", "ZillaSlab-Bold.woff2", "font-weight:700"),
                                    ("DM Serif Display", "DMSerifDisplay.woff2", "font-weight:400")])
    css_vars = ";".join(f"--{k}:{v}" for k, v in colours.items())
    root = (f":root{{--w:{w}px;--h:{h}px;--u:{unit:.3f}px;{css_vars};--display:'{font}';--dw:{weight};--ds:{stretch};"
            f"--case:{case};--lh:{lh}}}")
    body = fill(open(os.path.join(HERE, "templates", tpl + ".html"), encoding="utf-8").read(), context(brand, colours, post, fmt, extra))
    return (f"<!doctype html><html lang='{brand.get('language', 'en')}'><head><meta charset='utf-8'><style>{fonts}{root}"
            f"{open(os.path.join(HERE, 'templates', 'style.css')).read()}</style></head>"
            f"<body class='{fmt} type-{brand.get('type', 'sturdy')}'>{body}"
            f"<script>{open(os.path.join(HERE, 'templates', 'layout.js')).read()}</script></body></html>")


def new_folder(path):
    out, n = path, 1
    while os.path.exists(out):
        n += 1
        out = f"{path}-{n}"
    os.makedirs(out)
    return out


def render(content_path, out=None):
    brand, posts, base = load(content_path)
    notes = []
    colours = palette(brand, notes)
    out = new_folder(out or os.path.join(base, os.path.splitext(os.path.basename(content_path))[0] + "-posts"))
    jobs = []
    for n, (post, fmts) in enumerate(posts, 1):
        for fmt in fmts:
            for k, (tpl, extra) in enumerate(pages(post, fmt), 1):
                stem = post.get("file") or f"{n:02d}-{post['kind'].replace('_', '-')}"
                name = f"{stem}-{fmt}" + (f"-{k}" if fmt == "carousel" else "") + ".png"
                jobs.append((f"post {n} ({post['kind']}, {fmt}" + (f", slide {k}" if fmt == "carousel" else "") + ")",
                             name, fmt, page_html(brand, colours, post, fmt, tpl, extra)))
    problems, made = [], []
    chrome, tmp = Chrome(), tempfile.mkdtemp(prefix="posts-")
    try:
        for where, name, fmt, page in jobs:
            w, h = SIZES[fmt]
            path = os.path.join(tmp, "page.html")
            open(path, "w", encoding="utf-8").write(page)
            chrome.load(path, w, h)
            r = chrome.run("layout()")
            notes += [f"{where}: {x}" for x in r["notes"]]
            if r["problems"]:
                problems += [f"{where}: {x}" for x in r["problems"]]
                continue
            chrome.shot(os.path.join(out, name), w, h)
            if png_size(os.path.join(out, name)) != (w, h):
                problems.append(f"{where}: came out {png_size(os.path.join(out, name))} instead of {w}x{h}")
            made.append(name)
    finally:
        chrome.close()
        shutil.rmtree(tmp, ignore_errors=True)
    for x in dict.fromkeys(notes):
        print("note: " + x)
    for name in made:
        print(f"made  {os.path.join(out, name)}  {'x'.join(map(str, png_size(os.path.join(out, name))))}")
    if problems:
        print(("\n".join("ERROR: " + p for p in problems)) + f"\n{len(problems)} image(s) not made. Fix the words above and run again.",
              file=sys.stderr)
        sys.exit(1)
    sheet(out)
    return out


def sheet(folder):
    folder = os.path.abspath(folder)
    files = sorted(f for f in glob.glob(os.path.join(folder, "*.png")) if not os.path.basename(f).startswith("sheet"))
    if not files:
        fail(f"no PNG files in {folder}")
    cells = "".join(f"<figure><img src='file://{html.escape(f)}'><figcaption>{html.escape(os.path.basename(f))}</figcaption></figure>"
                    for f in files)
    page = ("<!doctype html><meta charset='utf-8'><style>body{margin:0;padding:24px;background:#E9E7E2;font:14px sans-serif;"
            "display:grid;grid-template-columns:repeat(5,300px);gap:28px 20px;align-items:start;width:1628px;box-sizing:border-box}"
            "figure{margin:0}img{width:300px;display:block;box-shadow:0 1px 3px #0003}figcaption{margin-top:6px;color:#333;"
            f"word-break:break-all}}</style><body>{cells}</body>")
    out, n = os.path.join(folder, "sheet.png"), 1
    while os.path.lexists(out):
        n += 1
        out = os.path.join(folder, f"sheet-{n}.png")
    chrome, tmp = Chrome(), tempfile.mkdtemp(prefix="posts-")
    try:
        path = os.path.join(tmp, "sheet.html")
        open(path, "w", encoding="utf-8").write(page)
        chrome.load(path, 1628, 800)
        hgt = chrome.run("Promise.all([...document.images].map(i => i.decode().catch(() => 0))).then(() => document.body.scrollHeight)")
        chrome.load(path, 1628, hgt)
        chrome.run("Promise.all([...document.images].map(i => i.decode().catch(() => 0)))")
        chrome.shot(out, 1628, hgt)
    finally:
        chrome.close()
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"sheet {out}  ({len(files)} images)")


def examples():
    out = new_folder(os.path.join(os.getcwd(), "posts-examples"))
    os.rmdir(out)
    found = sorted(glob.glob(os.path.join(HERE, "examples", "*", "content.json")))
    print(f"No content file given, so rendering the {len(found)} examples into {out}")
    for c in found:
        render(c, os.path.join(out, os.path.basename(os.path.dirname(c))))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        examples()
    elif a[0] in ("-h", "--help", "help"):
        print(__doc__)
    elif a[0] == "check":
        check()
    elif a[0] == "sheet" and len(a) == 2:
        sheet(a[1])
    elif a[0] == "pdf" and len(a) == 3:
        c = Chrome()
        try:
            c.load(quote(os.path.abspath(a[1])), 816, 1056)
            c.pdf(a[2])
        finally:
            c.close()
    elif len(a) == 1 and a[0].endswith(".json"):
        render(a[0])
    else:
        sys.exit(__doc__)
