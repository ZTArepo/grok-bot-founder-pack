#!/usr/bin/env python3
"""reel.py: turns phone footage into a vertical reel. The bot decides what to keep; this does the cutting.

  reel.py ready                 say what is installed and what is missing
  reel.py words FOOTAGE [NAMES] write FOOTAGE.words.json and print the transcript with times;
                                NAMES is an optional text file of the owner's own words (business, staff,
                                places, products) and words that look like a misheard name are flagged
  reel.py cut PLAN.json         make the reel the plan describes
  reel.py check PLAN.json       test the finished reel and make a contact sheet

PLAN.json:
  {"source": "clip.mov", "out": "reel.mp4",
   "keep": [[4.2, 9.8], [12.0, 20.5]],     seconds to keep, in the order they should play
   "title": "It might not be the furnace", words on screen for the first 3 seconds (optional)
   "crop": 0.5}                            for wide footage: 0 is left, 0.5 centre, 1 right (optional)

Needs ffmpeg. Hearing words needs faster-whisper, installed with:
  python3 -m venv ~/.reel && ~/.reel/bin/pip install faster-whisper
To correct a caption, edit the word in FOOTAGE.words.json. Set it to "" to leave it out.
It never replaces a file, uploads or posts anything. The first transcription downloads a speech model.
"""
import difflib, json, os, re, shutil, subprocess, sys, tempfile, unicodedata

W, H, FPS = 1080, 1920, 30
VENV = os.path.expanduser("~/.reel/bin/python")
MODEL = os.environ.get("REEL_MODEL", "large-v3-turbo")      # 1.6 GB once; "small" is 0.5 GB but misses more words


def run(*cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{cmd[0]} failed:\n{r.stderr[-1500:]}")
    return r.stdout + r.stderr


def probe(path):
    if not os.path.exists(path):
        sys.exit(f"File not found: {path}")
    d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
                                  capture_output=True, text=True).stdout or "{}")
    kinds = {s["codec_type"]: s for s in reversed(d.get("streams", []))}
    if "video" not in kinds:
        sys.exit(f"No video in {path}")
    return float(d["format"]["duration"]), kinds["video"], kinds.get("audio")


def hear(path, names=()):
    if os.path.exists(VENV) and os.path.realpath(sys.prefix) != os.path.realpath(os.path.expanduser("~/.reel")):
        os.execv(VENV, [VENV, *sys.argv])
    try:
        import numpy
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("faster-whisper is not installed. Run: python3 -m venv ~/.reel && ~/.reel/bin/pip install faster-whisper")
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    sound = numpy.frombuffer(pcm, numpy.float32)
    segments, _ = WhisperModel(MODEL, device="cpu", compute_type="int8").transcribe(
        sound, word_timestamps=True, condition_on_previous_text=False, hotwords=", ".join(names) or None)
    out = []
    for w in (w for s in segments for w in s.words):
        if out and w.word[:1].isascii() and not w.word.startswith(" ") and w.start - out[-1]["end"] < 0.1:      # "no" + "-heat" is one word
            out[-1].update(end=round(w.end, 2), word=out[-1]["word"] + w.word)
        else:
            out.append({"t": round(w.start, 2), "end": round(w.end, 2), "word": w.word.strip()})
    return out


def words_file(source):
    return source + ".words.json"


def ready():
    filters = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout if shutil.which("ffmpeg") else ""
    for name, ok in [("ffmpeg", bool(filters)), ("captions (ass filter)", " ass " in filters), ("HDR phone video (zscale filter)", " zscale " in filters),
                     ("speech to text", os.path.exists(VENV))]:
        print(("ok      " if ok else "MISSING ") + name)


def flag(heard, names):
    """Print heard words that look like one of the owner's names but are spelled differently. Changes nothing."""
    plain = lambda s: unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().strip(".,!?'\"-").lower()
    own = {plain(n): n.strip(".,!?") for line in names for n in line.split() if n[:1].isupper() and len(plain(n)) > 3}
    for w in heard:
        said = plain(w["word"])
        like = difflib.get_close_matches(re.sub(r"('s|s)$", "", said), own, 1, 0.8)
        if len(said) > 3 and like and not {said, re.sub(r"('s|s)$", "", said)} & own.keys():
            print(f"Check {w['t']:.2f}: heard \"{w['word']}\", maybe \"{own[like[0]]}\"")


def words(source, names=None):
    source = os.path.abspath(source)
    names = [n.strip() for n in open(names) if n.strip()] if names else []
    _, _, audio = probe(source)
    if not audio:
        sys.exit("This footage has no sound, so there are no words to find.")
    if os.path.exists(words_file(source)):
        print(f"Using {words_file(source)}, with any corrections in it. To listen again, move it away first.")
        heard = json.load(open(words_file(source)))
    else:
        heard = hear(source, names)
        json.dump(heard, open(words_file(source), "x"), indent=0)
    line, last = [], None
    for w in heard + [None]:
        if line and (w is None or w["t"] - last > 0.7):
            print(f"[{line[0]['t']:.2f} - {line[-1]['end']:.2f}] " + " ".join(x["word"] for x in line))
            line = []
        if w:
            line.append(w)
            last = w["end"]
    flag(heard, names)


def load(path):
    plan = json.load(open(path))
    base = os.path.dirname(os.path.abspath(path))
    for k in ("source", "out"):
        plan[k] = os.path.join(base, os.path.expanduser(plan[k]))
    length, video, audio = probe(plan["source"])
    if not plan["keep"]:
        sys.exit("The plan keeps nothing.")
    for a, b in plan["keep"]:
        if not 0 <= a < b <= length + 0.05:
            sys.exit(f"Can't keep {a} to {b}: the footage runs from 0 to {length:.2f} seconds.")
    order = sorted(plan["keep"])
    for (_, b), (a, _) in zip(order, order[1:]):
        if a < b:
            sys.exit(f"Two parts overlap between {a} and {b} seconds, so those words would play twice.")
    os.makedirs(os.path.dirname(plan["out"]), exist_ok=True)
    return plan, video, audio


def captions(plan):
    """Words that play in the reel, moved to the time they play at."""
    if not os.path.exists(words_file(plan["source"])):
        sys.exit("Run words on the footage first.")
    heard, out, at = json.load(open(words_file(plan["source"]))), [], 0.0
    for a, b in plan["keep"]:
        for w in heard:
            if w["word"] and a <= (w["t"] + w["end"]) / 2 <= b:
                out.append({"t": at + max(w["t"], a) - a, "end": at + min(w["end"], b) - a, "word": w["word"]})
        at += b - a
    return out, at


def ass(plan, path):
    said, length = captions(plan)
    def stamp(s):
        c = round(s * 100)
        return f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}"
    clean = lambda s: re.sub(r"[{}\\\n]", " ", s)
    lines, group = [], []
    for i, w in enumerate(said):
        group.append(w)
        nxt = said[i + 1] if i + 1 < len(said) else None
        text = " ".join(x["word"] for x in group)
        room = 26 if nxt and nxt["word"][-1:] in ".?!" else 20      # don't leave one last word on its own
        if not nxt or len(text) + len(nxt["word"]) > room or nxt["t"] - w["end"] > 0.5 or w["word"][-1:] in ".?!":
            until = min(w["end"] + 0.35, nxt["t"] if nxt else length)
            lines.append(f"Dialogue: 0,{stamp(group[0]['t'])},{stamp(until)},Say,,0,0,0,,{clean(text)}")
            group = []
    if plan.get("title"):
        lines.append(f"Dialogue: 1,{stamp(0)},{stamp(min(3, length))},Title,,0,0,0,,{clean(plan['title'])}")
    style = "Montserrat,{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,{border},{line},0,{align},90,90,{margin},1"
    open(path, "w").write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Say,{style.format(size=84, border=1, line=6, align=2, margin=520)}
Style: Title,{style.format(size=92, border=3, line=18, align=8, margin=300)}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(lines) + "\n")


def cut(path):
    plan, video, audio = load(path)
    if os.path.lexists(plan["out"]):
        sys.exit(f"{plan['out']} already exists. Nothing is ever replaced, so give this version a new name, like reel-2.mp4.")
    if not audio:
        sys.exit("This footage has no sound.")
    n = len(plan["keep"])
    sound = "".join(f"[0:a:0]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=d=0.02,afade=t=out:st={max(b - a - 0.02, 0):.3f}:d=0.02[a{i}];"
                    for i, (a, b) in enumerate(plan["keep"])) + "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,"
    level = "loudnorm=I=-14:TP=-1.5:LRA=11"
    log = run("ffmpeg", "-hide_banner", "-i", plan["source"], "-filter_complex", sound + level + ":print_format=json[ao]", "-map", "[ao]", "-f", "null", "-")
    was = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    if was["input_i"] == "-inf":
        sys.exit("The parts you kept are silent.")
    level += f":measured_I={was['input_i']}:measured_TP={was['input_tp']}:measured_LRA={was['input_lra']}:measured_thresh={was['input_thresh']}:offset={was['target_offset']}"
    hdr = video.get("color_transfer") in ("arib-std-b67", "smpte2084")
    tone = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable,zscale=t=bt709:m=bt709:r=tv,format=yuv420p," if hdr else ""
    picture = "".join(f"[0:v:0]trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS}[v{i}];" for i, (a, b) in enumerate(plan["keep"]))
    graph = (picture + "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,{tone}"
             f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-ow)*{min(max(float(plan.get('crop', 0.5)), 0), 1)}:(ih-oh)/2,"
             f"setsar=1,ass=captions.ass,format=yuv420p[vo];{sound}{level},aresample=48000[ao]")
    with tempfile.TemporaryDirectory() as work:       # captions get a plain name, whatever the footage is called
        ass(plan, os.path.join(work, "captions.ass"))
        r = subprocess.run(["ffmpeg", "-n", "-v", "error", "-i", plan["source"], "-filter_complex", graph, "-map", "[vo]", "-map", "[ao]",
                            "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-map_metadata", "-1", "-f", "mp4", plan["out"]], capture_output=True, text=True, cwd=work)
    if r.returncode:
        sys.exit(r.stderr[-2000:])
    print("Made", plan["out"])


def check(path):
    plan, _, _ = load(path)
    out = plan["out"]
    length, video, audio = probe(out)
    if not audio:
        sys.exit("FAIL the reel has no sound")
    said, planned = captions(plan)
    heard = hear(out)
    log = run("ffmpeg", "-hide_banner", "-i", out, "-vf", "blackdetect=d=0.4", "-af", "ebur128=peak=true", "-f", "null", "-")
    loud = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
    ends = [0.0] + [w["end"] for w in heard]          # gaps between words, because a noisy room is never silent
    quiet = [(round(b - a, 2), round(a, 1)) for a, b in zip(ends, [w["t"] for w in heard] + [length]) if round(b - a, 6) > 0.9]
    norm = lambda ws: re.findall(r"[\w']+", " ".join(w["word"] for w in ws).lower())
    same = difflib.SequenceMatcher(None, norm(said), norm(heard)).ratio()
    results = [
        ("vertical 1080 x 1920", (video["width"], video["height"]) == (W, H), f"{video['width']} x {video['height']}"),
        ("caption words in the plan (check them on screen)", bool(said), f"{len(said)} words"),
        ("length matches the plan", abs(length - planned) < 0.3, f"{length:.1f}s, planned {planned:.1f}s"),
        ("90 seconds or less", length <= 90, f"{length:.1f}s"),
        ("loudness near -14", abs(loud + 14) <= 2, f"{loud} LUFS"),
        ("no estimated speech gap over 0.9 seconds", not quiet, ", ".join(f"{d:.2f}s at {t}s" for d, t in quiet) or "none"),
        ("no black screen lasting 0.4 seconds", "black_start" not in log, ""),
        ("speech recognition agrees with planned captions (at least 90%)", bool(said and heard) and same >= 0.9, f"{same:.0%}"),
    ]
    sheet = out + ".jpg"
    if not os.path.lexists(sheet):
        run("ffmpeg", "-n", "-v", "error", "-i", out, "-vf", f"fps=12/{length:.3f},scale=270:-1,tile=6x2:padding=6", "-frames:v", "1", "-update", "1", sheet)
    for name, ok, note in results:
        print(("PASS " if ok else "FAIL ") + name + (f" ({note})" if note else ""))
    print("Contact sheet:", sheet)
    print("Heard in the reel:", " ".join(w["word"] for w in heard))
    sys.exit(0 if all(ok for _, ok, _ in results) else 1)


if __name__ == "__main__":
    todo = {"ready": ready, "words": words, "cut": cut, "check": check}
    if len(sys.argv) < 2 or sys.argv[1] not in todo or len(sys.argv) not in {"ready": (2,), "words": (3, 4)}.get(sys.argv[1], (3,)):
        sys.exit(__doc__)
    todo[sys.argv[1]](*sys.argv[2:])
