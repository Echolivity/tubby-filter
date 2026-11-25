"""Builds 'Tubby Filter.maxpat' and 'Tubby Filter.amxd' from tubby_filter.genexpr.

python3 build_device.py [outdir]                 V2.2 release candidate (default ../device/)
python3 build_device.py <outdir> --v21           reproduces the V2.1 device byte-for-byte
                                                 from legacy/v2.1/tubby_filter.genexpr
python3 build_device.py <outdir> --candidate F   research build (EXPERIMENTAL label)
The .amxd is the same patcher wrapped in Live's device container:
  "ampf" <u32 LE 4> "aaaa"  |  "meta" <u32 LE 4> 00000000  |  "ptch" <u32 LE n> <patcher JSON> NUL
(chunk layout as read by Ableton's maxdevtools/maxdiff/amxd_textconv.py).
The build is deterministic: same source -> byte-identical outputs. A
build_manifest.json with SHA-256 hashes is written next to the outputs.
"""
import hashlib, json, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
VERSION = "2.2.0-rc5"
FLAVOUR = "v22"                     # v22 | v21 | candidate
SOURCE = os.path.join(HERE, "tubby_filter.genexpr")
CANDIDATE = None
if "--v21" in sys.argv:
    sys.argv.remove("--v21")
    FLAVOUR, VERSION = "v21", "2.1.0"
    SOURCE = os.path.join(ROOT, "legacy", "v2.1", "tubby_filter.genexpr")
if "--candidate" in sys.argv:
    i = sys.argv.index("--candidate")
    CANDIDATE = SOURCE = sys.argv[i + 1]
    del sys.argv[i:i + 2]
    FLAVOUR, VERSION = "candidate", "2.2.0-candidate (EXPERIMENTAL)"
V21 = FLAVOUR == "v21"
# Hardware-replica panel (rendered images under transparent Live controls) for the
# release flavour only; the --v21 and --candidate builds stay byte-identical.
HW = FLAVOUR == "v22"
if HW:
    sys.path.insert(0, HERE)
    import hwpanel, panel_spec
    SPEC = panel_spec.SPEC
HAS_MOTION = FLAVOUR in ("v22", "candidate")

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "device")
os.makedirs(OUT, exist_ok=True)
code = open(SOURCE).read()
if HAS_MOTION != ("Param motion(" in code):
    sys.exit(f"source/flavour mismatch: {SOURCE} {'lacks' if HAS_MOTION else 'has'} the motion Param")
APP = {"major": 8, "minor": 6, "revision": 0, "architecture": "x64", "modernui": 1}

# ---------------------------------------------------------------- gen~ subpatch
def gb(i, text, ni, no, x, y):
    b = {"id": i, "maxclass": "newobj", "text": text, "numinlets": ni, "numoutlets": no,
         "patching_rect": [x, y, 60, 22]}
    if no:
        b["outlettype"] = [""] * no
    return {"box": b}

gen = {"fileversion": 1, "appversion": APP, "classnamespace": "dsp.gen", "rect": [80, 80, 760, 700],
       "boxes": [gb("g-in1", "in 1", 0, 1, 20, 14), gb("g-in2", "in 2", 0, 1, 640, 14),
                 {"box": {"id": "g-code", "maxclass": "codebox", "code": code, "fontface": 0,
                          "fontname": "<Monospaced>", "fontsize": 11, "numinlets": 2, "numoutlets": 2,
                          "outlettype": ["", ""], "patching_rect": [20, 48, 680, 580]}},
                 gb("g-out1", "out 1", 1, 0, 20, 645), gb("g-out2", "out 2", 1, 0, 640, 645)],
       "lines": [{"patchline": {"source": ["g-in1", 0], "destination": ["g-code", 0]}},
                 {"patchline": {"source": ["g-in2", 0], "destination": ["g-code", 1]}},
                 {"patchline": {"source": ["g-code", 0], "destination": ["g-out1", 0]}},
                 {"patchline": {"source": ["g-code", 1], "destination": ["g-out2", 0]}}]}

# ---------------------------------------------------------------- main patcher
boxes, lines = [], []
def link(a, ao, b, bi):
    lines.append({"patchline": {"source": [a, ao], "destination": [b, bi]}})

def obj(i, text, ni, no, x, y, w=80, outs=None, **kw):
    b = {"id": i, "maxclass": "newobj", "text": text, "numinlets": ni, "numoutlets": no,
         "patching_rect": [x, y, w, 22]}
    if no:
        b["outlettype"] = outs or [""] * no
    b.update(kw)
    boxes.append({"box": b})

# vintage desk colours (RGBA 0..1)
PANEL = [0.16, 0.20, 0.17, 1.0]     # dark console green
CREAM = [0.93, 0.89, 0.78, 1.0]
AMBER = [0.96, 0.63, 0.20, 1.0]

boxes.append({"box": {"id": "panel", "maxclass": "panel", "numinlets": 1, "numoutlets": 0,
                      "background": 1, "bgcolor": PANEL, "rounded": 0, "presentation": 1,
                      "presentation_rect": [0, 0, SPEC["W"] if HW else 424, 169], "patching_rect": [700, 10, 60, 40]}})

def comment(i, text, px, py, w=80, size=9.0, color=CREAM, bold=0):
    boxes.append({"box": {"id": i, "maxclass": "live.comment", "text": text, "numinlets": 1,
                          "numoutlets": 0, "fontsize": size, "textcolor": color, "fontface": bold,
                          "presentation": 1, "presentation_rect": [px, py, w, 14],
                          "patching_rect": [700, 60 + len(boxes) * 2, w, 18]}})

if HW:
    # shown only if the panel images are missing (the faceplate image covers it)
    comment("nopics", "Panel images not found: keep the tubby_*.png files next to the .amxd, "
            "or open the device in Max and Freeze it.", 12, 60, 400, 9.0)
    boxes[-1]["box"]["background"] = 1
    boxes.append({"box": hwpanel.fpic_box("faceplate", hwpanel.image_name(SPEC, "faceplate"),
                                          hwpanel.rect(SPEC, "faceplate"), (1200, 10), background=True)})
else:
  comment("title", "TUBBY FILTER", 8, 4, 120, 10.5, AMBER, 1)
  comment("sub", {"v21": "stepped hi-pass · console drive · v2.1",
                "v22": "stepped hi-pass · console drive · v2.2",
                "candidate": "v2.2 candidate · EXPERIMENTAL"}[FLAVOUR], 8, 152, 220, 8.0)

obj("plugin", "plugin~", 2, 2, 30, 330, 60, ["signal", "signal"])
boxes.append({"box": {"id": "gen", "maxclass": "newobj", "text": "gen~ @title " + ("tubby_v2_1" if FLAVOUR != "v22" else "tubby_v2_2"), "numinlets": 2,
                      "numoutlets": 2, "outlettype": ["signal", "signal"], "patching_rect": [30, 380, 220, 22],
                      "patcher": gen}})
obj("plugout", "plugout~", 2, 0, 30, 430, 60)
link("plugin", 0, "gen", 0); link("plugin", 1, "gen", 1)
link("gen", 0, "plugout", 0); link("gen", 1, "plugout", 1)

# load-time push: every control re-sends its value into gen~ when the device opens
obj("thisdev", "live.thisdevice", 1, 3, 30, 10, 100, ["bang", "int", "int"])
# device on/off state (middle outlet) -> gen~ 'active': DSP state is reset when
# the device is switched back on, so stale filter state cannot click
obj("active-p", "prepend active", 1, 1, 150, 40, 100)
link("thisdev", 1, "active-p", 0); link("active-p", 0, "gen", 0)
UI = []
x = [30]

STEPS = ["FLAT", "70", "100", "150", "250", "500", "1k", "2k", "3k", "5k", "7.5k", "10k"]
PARAMS = []   # (box id, long name, short name), in panel order

# control id -> (image kind, spec key, expr) for the hardware panel
HWMAP = {}
if HW:
    def _k(key, lo=0.0, hi=100.0, exp=1.0):
        return ("knob", key, hwpanel.knob_frame_expr(hwpanel.rect(SPEC, "knob", key)[3], lo, hi, exp))
    HWMAP = {
        "step": ("rotary", "step", f"-int(max(0, min(11, $f1)) + 0.5) * {SPEC['rotary']['step']['box']}"),
        "stepr": ("rotary", "stepr", f"-int(max(0, min(11, $f1)) + 0.5) * {SPEC['rotary']['stepr']['box']}"),
        "reso": _k("reso", 0.5, 8.0, 2.0), "drive": _k("drive"), "outlvl": _k("outlvl", -24.0, 12.0),
        "glide": _k("glide", 0.0, 2000.0, 3.0), "click": _k("click"), "blend": _k("blend"),
        "motion": _k("motion"),
        "slope": ("toggle", "slope", hwpanel.index_frame_expr(36)),
        "stereo": ("toggle", "stereo", hwpanel.index_frame_expr(36)),
        "comp": ("toggle", "comp", hwpanel.index_frame_expr(36)),
        "mode": ("toggle", "mode", hwpanel.index_frame_expr(36)),
    }


def control(i, cls, longname, short, msg, va, prect, outs, info, extra=None):
    if i in HWMAP:
        kind, key, expr = HWMAP[i]
        prect = hwpanel.rect(SPEC, kind, key)
        extra = dict(extra or {})
        if cls == "live.dial":
            extra = {k: v for k, v in extra.items() if k not in ("activedialcolor", "textcolor", "dialcolor")}
            extra.update(hwpanel.CLEAR_DIAL)
        elif cls == "live.tab":
            n = len(va["parameter_enum"])
            extra = {"fontsize": extra.get("fontsize", 8.5), **hwpanel.CLEAR_TAB,
                     "num_lines_patching": n, "num_lines_presentation": n}
        # the image goes in first so the (transparent) control is drawn on top of it
        boxes.append({"box": hwpanel.fpic_box(i + "-pic", hwpanel.image_name(SPEC, kind, key), prect,
                                              (1200, 200 + len(boxes) * 3))})
        obj(i + "-frm", "expr " + expr, 1, 1, 1200, 400 + len(boxes) * 3, 260)
        obj(i + "-off", "prepend offset 0", 1, 1, 1200, 430 + len(boxes) * 3, 110)
        link(i, 0, i + "-frm", 0); link(i + "-frm", 0, i + "-off", 0); link(i + "-off", 0, i + "-pic", 0)
    va = dict(va)
    va.update({"parameter_longname": longname, "parameter_shortname": short,
               "parameter_initial_enable": 1, "parameter_annotation_name": longname,
               "parameter_info": info})
    b = {"id": i, "maxclass": cls, "numinlets": 1, "numoutlets": len(outs), "outlettype": outs,
         "parameter_enable": 1, "presentation": 1, "presentation_rect": prect,
         "patching_rect": [x[0], 60, prect[2], prect[3]],
         "saved_attribute_attributes": {"valueof": va}}
    if extra:
        b.update(extra)
    if FLAVOUR == "v22":
        # Max saves every parameter object with a varname (= its long name). Live's
        # mapping (LFO / Modulators "Map", MIDI, Macros) relies on the device's
        # registered parameter list; rc1/rc2 omitted it (reported from Live 12).
        b["varname"] = longname
        PARAMS.append((i, longname, short))
        # Live's modulation (LFO/Modulators in "Mod" mode, clip modulation) acts only on
        # Float parameters with a Modulation Mode other than None. Enum parameters (Filter,
        # Filter R, the switches) cannot be modulated by design; they map in Remote mode.
        # 3 = Additive (order: None, Unipolar, Bipolar, Additive, Absolute).
        if va.get("parameter_type") == 0:
            va["parameter_modmode"] = 3
    boxes.append({"box": b})
    obj(i + "-p", "prepend " + msg, 1, 1, x[0], 290, 100)
    link(i, 0, i + "-p", 0); link(i + "-p", 0, "gen", 0)
    link("thisdev", 0, i, 0)
    x[0] += max(prect[2], 100) + 12

DIALCOL = {"activedialcolor": AMBER, "textcolor": CREAM, "dialcolor": [0.08, 0.1, 0.09, 1.0]}

def step_label(dial_id, rect, size):
    """V2.2: the stepped selectors are Float parameters (so Live can modulate them); the DSP
    rounds to the nearest step. Their own number display is hidden and this label shows the
    step name (FLAT, 70 ... 10k) for the current (also modulated) value."""
    lx, ly = 470 + len(boxes) * 3, 120
    obj(dial_id + "-rnd", "expr int($f1+0.5)", 1, 1, lx, ly, 110)
    obj(dial_id + "-sel", "sel " + " ".join(str(k) for k in range(12)), 1, 13, lx, ly + 30, 200)
    boxes.append({"box": {"id": dial_id + "-lbl", "maxclass": "comment", "text": "FLAT", "numinlets": 1,
                          "numoutlets": 0, "fontsize": size, "textcolor": CREAM, "textjustification": 1,
                          "presentation": 1, "presentation_rect": rect,
                          "patching_rect": [lx, ly + 120, 60, 20]}})
    link(dial_id, 0, dial_id + "-rnd", 0); link(dial_id + "-rnd", 0, dial_id + "-sel", 0)
    for k, name in enumerate(STEPS):
        mid = f"{dial_id}-m{k}"
        boxes.append({"box": {"id": mid, "maxclass": "message", "text": f"set {name}", "numinlets": 2,
                              "numoutlets": 1, "outlettype": [""], "patching_rect": [lx + k * 46, ly + 70, 44, 22]}})
        link(dial_id + "-sel", k, mid, 0); link(mid, 0, dial_id + "-lbl", 0)


if FLAVOUR == "v22":
    # rc5: Float 0..11 (same numeric range and default as the V2.1 enum, so stored values and
    # automation keep their positions) so Live 12's LFO in Mod mode can modulate the cutoff.
    STEPVA = {"parameter_type": 0, "parameter_mmin": 0.0, "parameter_mmax": 11.0,
              "parameter_initial": [0.0], "parameter_unitstyle": 0}
    control("step", "live.dial", "Tubby Filter", "Filter", "knob", STEPVA,
            [10, 24, 96, 118], ["", "float"],
            "Stepped high-pass cutoff: FLAT, 70 Hz ... 10 kHz (snaps to the nearest step). "
            "Linked/Mono: both sides; Dual: left side. Can be modulated by Live's LFO.",
            dict(DIALCOL, shownumber=0))
    control("stepr", "live.dial", "Filter R", "Filter R", "knobr", dict(STEPVA),
            [110, 44, 52, 62], ["", "float"],
            "Right-side cutoff (snaps to the nearest step). Active only in Dual stereo mode.",
            dict(DIALCOL, shownumber=0))
    if HW:
        step_label("step", list(panel_spec.STEP_READOUT), 8.5)
        step_label("stepr", list(panel_spec.STEPR_READOUT), 8.5)
        for d in ("step-lbl", "stepr-lbl"):
            [b for b in boxes if b["box"]["id"] == d][0]["box"].update(
                {"fontname": "Arial Bold", "textcolor": [0.93, 0.89, 0.78, 1.0]})
    else:
        step_label("step", [10, 126, 96, 16], 10.5)
        step_label("stepr", [106, 92, 60, 14], 8.5)
else:
    # big stepped selector (same longname/enum as v1's menu => automation & sets still map)
    control("step", "live.dial", "Tubby Filter", "Filter", "knob",
            {"parameter_type": 2, "parameter_enum": STEPS, "parameter_mmax": 11, "parameter_initial": [0]},
            [10, 24, 96, 118], ["", "float"],
            "Stepped high-pass cutoff. FLAT = filter out. Linked/Mono: both sides; Dual: left side.", DIALCOL)
    control("stepr", "live.dial", "Filter R", "Filter R", "knobr",
            {"parameter_type": 2, "parameter_enum": STEPS, "parameter_mmax": 11, "parameter_initial": [0]},
            [110, 44, 52, 62], ["", "float"], "Right-side cutoff. Active only in Dual stereo mode.", DIALCOL)

def dial(i, name, lo, hi, init, unit, px, py, msg, info, exp=0.0):
    va = {"parameter_type": 0, "parameter_mmin": lo, "parameter_mmax": hi, "parameter_initial": [init],
          "parameter_unitstyle": unit}
    if exp:
        va["parameter_exponent"] = exp
    control(i, "live.dial", name, name, msg, va, [px, py, 48, 50], ["", "float"], info, DIALCOL)

dial("reso", "Reso", 0.5, 8.0, 1.4, 1, 170, 6, "reso", "Resonance (Q) at the cutoff. 0.707 = no peak.", 2.0)
dial("drive", "Drive", 0.0, 100.0, 20.0, 5, 222, 6, "drive", "Console drive, 0..+18 dB into the saturator.")
dial("outlvl", "Output", -24.0, 12.0, 0.0, 4, 274, 6, "outdb", "Output level in dB.")
# V2.1 shipped help texts that still described the V2 Click/Glide rule; they are kept
# verbatim for the byte-identical --v21 and research builds, and corrected for V2.2
dial("glide", "Glide", 0.0, 2000.0, 0.0, 2, 170, 72, "glide",
     "0 = hard switched (with switch transient). Above 0: steps glide over this many ms, no transient." if FLAVOUR != "v22" else
     "How the cutoff moves between steps: 0 = hard switch, otherwise a glide of this many ms.", 3.0)
dial("click", "Click", 0.0, 100.0, 30.0, 5, 222, 72, "click",
     "Switch transient level (hard-switch mode only)." if FLAVOUR != "v22" else
     "Level of the switch sound on every step move, at any Glide setting. 0 = silent moves.")
dial("blend", "Mix", 0.0, 100.0, 100.0, 5, 274, 72, "blend", "Dry/wet.")
if HAS_MOTION:
    control("motion", "live.dial", "Motion", "Motion", "motion",
            {"parameter_type": 0, "parameter_mmin": 0.0, "parameter_mmax": 100.0, "parameter_initial": [0.0],
             "parameter_unitstyle": 5},
            [112, 104, 48, 46] if FLAVOUR == "candidate" else [112, 108, 48, 42], ["", "float"],
            "Resonance blooms while the cutoff is moving and relaxes when it stops. 0 = V2.1 behaviour.", DIALCOL)

TABCOL = {"activebgoncolor": AMBER, "textcolor": CREAM, "activetextoncolor": [0.1, 0.1, 0.1, 1],
          "bgcolor": [0.08, 0.1, 0.09, 1.0], "fontsize": 8.5}
def tab(i, name, items, init, py, msg, info):
    if not HW:
        comment(i + "-lbl", name.upper(), 332, py, 84, 8.0)
    control(i, "live.tab", name, name, msg,
            {"parameter_type": 2, "parameter_enum": items, "parameter_mmax": len(items) - 1,
             "parameter_initial": [init]},
            [332, py + 12, 84, 16], ["", "", "float"], info, TABCOL)

tab("slope", "Slope", ["12dB", "18dB"], 1, 2, "slope", "12 or 18 dB/octave.")
tab("stereo", "Stereo", ["Link", "Dual", "Mono"], 0, 36, "stereo",
    "Link: one setting, identical L/R. Dual: Filter R sets the right side. Mono: sums L+R first.")
tab("comp", "Drive Cal", ["Peak", "Unity"], 1, 70, "comp",
    "Unity: quiet signals keep their level at any drive. Peak: full-scale stays full-scale, quiet material comes up.")
tab("mode", "Mode", ["Filter", "Drive"], 0, 104, "drvonly", "Drive = filter bypassed, drive stage only.")

patch = {"patcher": {"fileversion": 1, "appversion": APP, "classnamespace": "box",
                     "rect": [60, 60, 1200, 520], "openinpresentation": 1,
                     "devicewidth": float(SPEC["W"]) if HW else 424.0,
                     "description": f"Tubby Filter {VERSION} — stepped dub high-pass with console drive"
                                    + (" (hardware panel)" if HW else ""),
                     "boxes": boxes, "lines": lines}}
if FLAVOUR == "v22":
    # top-level parameter registry, in the format Max itself writes (compared against
    # Ableton's maxdevtools test devices). Banks give Push / Live's device view a
    # sensible order: the 8 performance controls first, the switches second.
    BANK0 = ["Tubby Filter", "Reso", "Drive", "Output", "Glide", "Click", "Mix", "Motion"]
    BANK1 = ["Filter R", "Slope", "Stereo", "Drive Cal", "Mode", "-", "-", "-"]
    reg = {i: [ln, sn, 0] for i, ln, sn in PARAMS}
    reg["parameterbanks"] = {"0": {"index": 0, "name": "Perform", "parameters": BANK0},
                             "1": {"index": 1, "name": "Setup", "parameters": BANK1}}
    reg["inherited_shortname"] = 1
    patch["patcher"]["parameters"] = reg
    patch["patcher"]["latency"] = 0
if HW:
    pics = sorted({b["box"]["pic"] for b in boxes if b["box"].get("maxclass") == "fpic"})
    patch["patcher"]["dependency_cache"] = [{"name": n, "type": "PNG", "implicit": 1} for n in pics] + \
        [{"name": n.replace(".png", "@2x.png"), "type": "PNG", "implicit": 1} for n in pics]
    missing = [n for n in pics if not os.path.exists(os.path.join(OUT, n))]
    if missing:
        print("WARNING: panel images missing next to the device (run src/render_panel.py):", missing)
js = json.dumps(patch, indent=1)
open(os.path.join(OUT, "Tubby Filter.maxpat"), "w").write(js)
body = js.encode() + b"\x00"
amxd = (b"ampf" + struct.pack("<I", 4) + b"aaaa" + b"meta" + struct.pack("<I", 4) + b"\x00" * 4 +
        b"ptch" + struct.pack("<I", len(body)) + body)
open(os.path.join(OUT, "Tubby Filter.amxd"), "wb").write(amxd)

def sha(b):
    return hashlib.sha256(b).hexdigest()
manifest = {"version": VERSION,
            **({"panel": "hardware replica (src/panel_spec.py, src/hwpanel.py)"} if HW else {}),
            (os.path.relpath(CANDIDATE, ROOT) if CANDIDATE else "src/tubby_filter.genexpr"): sha(code.encode()),
            "device/Tubby Filter.maxpat": sha(js.encode()),
            "device/Tubby Filter.amxd": sha(amxd)}
open(os.path.join(OUT, "build_manifest.json"), "w").write(json.dumps(manifest, indent=1) + "\n")
print(f"built {VERSION}: {len(boxes)} boxes, {len(lines)} lines, {len(amxd)} bytes, amxd sha256 {sha(amxd)[:16]}")
