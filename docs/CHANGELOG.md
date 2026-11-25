# Changelog

## Unreleased (branch `hw-panel`) — hardware-replica panel

**Not yet tested in Live.** DSP unchanged: the embedded gen~ source is byte-identical to 2.2.0-rc5.

### Changed
- New front panel in console-green painted metal with cream legends: a chicken-head FILTER step selector with all 12 steps printed around it, a smaller FILTER R selector, black knobs with spun-aluminium caps, and bat-handle switches for SLOPE, STEREO (3-position), DRIVE CAL and MODE. Device width 424 → 560 px.
- Each control is the same Live parameter as before (same name, type, range, default and message), made transparent and laid exactly over its image. Sets, presets, automation and Live mappings are unaffected. The step names still show in readout windows.
- Panel images (`device/tubby_*.png`, 1x and @2x) are rendered by `src/render_panel.py` from `src/panel_spec.py` using the shared `src/hwpanel.py`. They must sit next to the .amxd, or be embedded with Max's Freeze.
- `--v21` and `--candidate` builds are unchanged and still byte-identical.

### Tests
- `P01` no longer pins V2.1's control rectangles (the layout changed on purpose). All parameter definitions are still compared.
- New `P08`: every control overlays its own image, is drawn above it, drives it through `expr → prepend offset 0`, spans its full filmstrip, and its images exist in 1x and @2x.
- `test_ui_parameters_cover_dsp_and_keep_v2_names` ignores the panel's image-offset messages.

## 2.2.0-rc1 — Motion; release-candidate validation

**Labels:**
- **[sim]**: the shipped source executed by GSX on Linux.
- **BLOCKED**: native gen~ and Ableton Live.

### Added
- **Motion** (0–100 %, default 0): resonance that responds to how fast the cutoff moves (DSP_ARCHITECTURE §11). At 0 it is bit-identical to 2.1 at 44.1, 48, 88.2, 96 and 192 kHz [sim].

### Fixed (relative to the V2.2 research candidate)
- **FX-01:** the Motion bloom release is now independent of step speed. Speed is mapped to 0..1 before the 2/120 ms envelope. A hard-step bloom now falls about 20 dB within 0.3–0.4 s; the candidate held it for about 0.6 s. Added high-frequency content on hard steps improved from −29.9 to −53.5 dBFS [sim].
- **FX-02:** renamed `f` → `hpf` and `i` → `idx`. Both are gen operators, found by the new static audit `tools/gen_compat.py`. Output is bit-identical.
- **FX-03:** the Glide and Click Info View texts described the V2 Click/Glide rule; corrected. They are kept verbatim in the `--v21` build.
- **FX-04:** the release build now uses gen~ title `tubby_v2_2` and version 2.2.0-rc1 consistently in the source header, device description, panel and manifest.

### Changed (no effect on sound)
- `src/build_device.py`: the default build is 2.2.0-rc1. `--v21` rebuilds the frozen V2.1 device byte-for-byte; `--candidate` builds research devices.
- `.gitattributes` forces LF line endings, so the embedded source, and with it the device hash, reproduces on Windows.

### Validation
- `tests/test_v22.py`: regression (R), Motion (M), stability (S), latency (L), parameters/presets (P), gen~ audit (G) and build (B) tests.
- The V2.1 behaviour suite runs unchanged against V2.2, and with `TUBBY_TARGET=v2.1` against the frozen V2.1.
- Live capture kit: Motion cases C13 (static cutoff, sample-exact) and C14 (bloom, statistical).
- Also new: `validation/null_test.py` and `validation/ABLETON_LIVE_12_QA.md`.

### Not changed, deliberately
- **No latency declaration** (KI-03). The PDC behaviour has to be verified in Live first.
- **No retuning of the Motion attack** (KI-01). It's a listening decision; comparison renders are provided.

### Known issues
See `validation/V22_KNOWN_ISSUES.md`.


## 2.1.0 — DSP stabilisation and validation release

The sound and workflow are unchanged. No controls were added or removed, and no parameter changed meaning. Each entry gives its evidence; **[sim]** means the shipped source was executed by GSX (see TEST_METHODOLOGY.md). Nothing here has been verified in gen~ or Live yet.

### DSP (`src/tubby_filter.genexpr`)
1. **Stereo-mode changes are click-free.**
   - Mono uses a 10 ms input crossfade. The Link↔Dual change moves the right channel's frequency over 20 ms in the log domain, and its FLAT weight is crossfaded too.
   - Link→Mono artefact: −24.0 → −76.6 dBFS **[sim]**.
2. **Drive Cal (Unity/Peak) changes are click-free** with a 20 ms divisor crossfade. Artefact: −11.8 → −71.3 dBFS **[sim]**.
3. **Mode (Filter/Drive) has its own 10 ms crossfade.** In V2 the bypass followed the Glide time, so with long glides, Drive mode took up to 2 s to engage. Artefact: −63.4 → −71.2 dBFS.
4. **Click/Glide rule redefined and made consistent.**
   - Click now fires on every step move at any Glide setting. V2 muted it whenever Glide > 0.
   - It never fires on stereo-mode changes. V2 clicked when Link→Dual changed the right cutoff.
   - In Dual, Filter R clicks only the right channel.
   - See DSP_ARCHITECTURE §6.
5. **2× oversampling below 60 kHz** (polyphase IIR half-band, 8 coefficients, −99 dB stopband) for drive and filter.
   - Frequency-response error at 44.1 kHz: 4.48 → 1.01 dB.
   - Aliasing at 44.1 kHz for 7 kHz at Drive 50: −34 → −81 dB.
   - Both **[sim]**.
6. **Explicit-state kernels** were needed to run the DSP twice per sample. The filter and drive maths are unchanged: at ≥ 88.2 kHz V2.1 equals V2 within 10⁻¹² **[sim]**.
7. **Mix dry path taken inside the oversampled domain**, so the dry and wet signals stay phase-aligned.
8. **Reset on sample-rate change and device re-activation.**
   - All DSP state is zeroed and crossfades jump to their targets.
   - The output ramps from the dry input to the processed signal over 10 ms.
   - The new internal `active` parameter is fed by the middle outlet of `live.thisdevice`.
9. **Start-up**: the output gain starts at its target instead of fading in from 0. The 10 ms dry→processed ramp now covers start-up.
10. **Init constant**: the frequency state starts at the exact `log(20)`; V2 used `2.9957` (output difference up to 3.3·10⁻⁶).
11. **Mono is bit-exact**: L = R after the start-up ramp. V2 was also bit-exact, but a crossfade added in development broke it; this was caught by a test and fixed.
12. **Click mute** now also covers sample-rate changes and re-activation, not only load.

### Device (`src/build_device.py`)
- `live.thisdevice` middle outlet → `prepend active` → gen~.
- The build is deterministic and writes `device/build_manifest.json` with SHA-256 hashes. Two builds from the same source give byte-identical files, and a test checks the shipped .amxd against a fresh build.
- Version 2.1.0 is shown on the panel and in the device description. The layout and controls are unchanged.

### Tooling and tests
- `tools/gsx.py`: runs the shipped GenExpr source, with a History read-after-write lint.
- `tools/halfband.py`: half-band design (HIIR elliptic method).
- `tests/model_v21.py`: independent reference model, bit-exact against the source.
- `tests/test_regression.py`: 90 automated tests. `tests/baseline_v2.py` and `tests/measure_v21.py`: measurement reports.
- `validation/`: Live capture kit (signal generator, case list, comparison tool with self-test) and the Live validation checklist.

### Repository
- `legacy/v2/` holds the untouched V2 source (SHA-256 pinned and checked by a test), plus V2's docs, model and measurement script.
- Git history: `v2.0` baseline → GSX → V2.1 DSP → validation and fixes → docs.

### Fixed during V2.1 development (caught by tests before release)
- A measurement bug that joined L and R before filtering, which created a fake −64 dB artefact.
- The capture comparison only checked latency in one case; it now checks it in every case.

## 2.0.0
See `legacy/v2/docs/CHANGES.md`.
