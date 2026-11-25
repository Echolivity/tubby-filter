"""Render the hardware-replica panel images next to the device (device/tubby_*.png).
Deterministic; needs numpy, scipy and Pillow. Run before build_device.py when the
panel spec changes:  python3 src/render_panel.py [outdir]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hwpanel, panel_spec
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "device")
print("\n".join(hwpanel.render(panel_spec.SPEC, out)))
