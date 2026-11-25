"""Tubby Filter hardware-replica panel (see hwpanel.py). 1x pixel coordinates."""
STEPS = ["FLAT", "70", "100", "150", "250", "500", "1k", "2k", "3k", "5k", "7.5k", "10k"]

SPEC = {
    "prefix": "tubby_",
    "W": 560, "H": 169,
    "finish": {"base": (44, 56, 47), "texture": "painted",
               "legend": (237, 228, 200), "dim": (168, 164, 142),
               "accent": (245, 161, 51), "rule": (104, 116, 100)},
    "title": "TUBBY FILTER", "title_pos": (16, 11), "title_size": 14,
    "subtitle": "STEPPED HI-PASS  ·  CONSOLE DRIVE  ·  v2.2", "subtitle_pos": (17, 28),
    "sections": [(0, 212, None), (212, 400, None), (400, 560, None)],
    "rotary": {
        "step": {"cx": 82, "cy": 96, "box": 64, "items": STEPS, "sweep": 150,
                 "legend_r": 14, "legend_size": 5.8},
        "stepr": {"label": "FILTER R", "cx": 180, "cy": 66, "box": 36, "items": [""] * 12, "sweep": 150,
                  "legend_r": 6, "label_dy": -26},
    },
    "knobs": {
        "motion": {"label": "MOTION", "cx": 180, "cy": 140, "kind": "trim", "scale": "ticks", "label_gap": 9},
        "reso":   {"label": "RESO",   "cx": 245, "cy": 56,  "kind": "mid", "scale": "ticks"},
        "drive":  {"label": "DRIVE",  "cx": 305, "cy": 56,  "kind": "mid", "scale": "ticks"},
        "outlvl": {"label": "OUTPUT", "cx": 365, "cy": 56,  "kind": "mid", "scale": "ticks", "centre_mark": False},
        "glide":  {"label": "GLIDE",  "cx": 245, "cy": 132, "kind": "mid", "scale": "ticks"},
        "click":  {"label": "CLICK",  "cx": 305, "cy": 132, "kind": "mid", "scale": "ticks"},
        "blend":  {"label": "MIX",    "cx": 365, "cy": 132, "kind": "mid", "scale": "ticks"},
    },
    "toggles": {
        "slope":  {"label": "SLOPE",     "cx": 428, "cy": 58,  "items": ["12 dB", "18 dB"], "label_above": True},
        "stereo": {"label": "STEREO",    "cx": 500, "cy": 58,  "items": ["LINK", "DUAL", "MONO"], "label_above": True},
        "comp":   {"label": "DRIVE CAL", "cx": 428, "cy": 132, "items": ["PEAK", "UNITY"], "label_above": True},
        "mode":   {"label": "MODE",      "cx": 500, "cy": 132, "items": ["FILTER", "DRIVE"], "label_above": True},
    },
    "windows": [(158, 92, 44, 12, None),      # FILTER R step readout
                (72, 147, 44, 12, None)],     # FILTER step readout
    "texts": [(66, 153, "FILTER", 7.2, "legend", "rm")],
}
STEPR_READOUT = [158, 92, 44, 12]
STEP_READOUT = [72, 147, 44, 12]
