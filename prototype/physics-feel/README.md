# Prototype P — Physics Feel Vertical Slice

This directory is the disposable-or-adoptable physics-feel prototype. It validates one complete path: a transparent Tauri window, an inline runtime SVG rig, body pointer capture, four independent damped-spring limbs, a restrained torso spring with a rigid head, live tuning, and sleep/guard behavior.

It is deliberately not the production Phase 1–4 implementation. There is no behavior state machine, gesture vocabulary, autonomous behavior, stall flow, particles, AI, updater, installer, or network feature here.

## Safety baseline

- Prototype branch: `prototype/physics-feel`
- Repository baseline: `f48ec40463648c9f4f342be4df71ca385be8e60c`
- Source art: `../../老板本体/flork.svg`
- Recorded source SHA-256: `2E9FDFBFF6E96869A2E1BC4700FB71F1B99AE406D882F6B8020BF020FA69B7FA`
- Runtime copy: `public/runtime/flork.prototype.svg`

The runtime SVG normalizes layer IDs. The source art is never read or rewritten at runtime.

## Run

```powershell
cd C:\Users\ASUS\Desktop\flork\prototype\physics-feel
pnpm install
pnpm tauri dev
```

Grab the white body area. Pointer capture keeps the drag session alive during fast movement. The top strip moves the whole prototype window; the × button exits.

## Module boundaries

- `src/shell/`: Tauri window and prototype manifest persistence.
- `src/rig/`: runtime SVG mapping, hit region, rendering, debug geometry, and calibration.
- `src/input/`: pointer capture and recent-sample release velocity estimation.
- `src/physics/`: fixed-step loop, four-limb spring solver, constraints, finite guards, and sleep.
- `src/tuning/`: live controls, presets, and metrics.

## Presets

| Preset | limb Hz | limb damping | gravity | stretch | max speed | time | torso Hz | torso damping | torso flex | torso stretch |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Soft (default) | 2.2 | 0.92 | 1050 | 1.32 | 210 | 0.95 | 3.2 | 0.68 | 0.55 | 0.65 |
| Medium | 3.6 | 0.72 | 900 | 1.30 | 280 | 1.00 | 4.5 | 0.78 | 0.38 | 0.45 |
| Wild | 4.8 | 0.36 | 760 | 1.42 | 420 | 1.05 | 2.6 | 0.42 | 0.90 | 1.00 |

`Reset` restores Soft and the starting pose. `Calibrate` makes the cyan shoulder/hip points draggable. `Save anchors` writes only an override manifest to the app config directory.

The runtime SVG duplicates the original `01_BODY` path behind two overlapping clips. `flork-head-shell` stays rigid with the face, while `flork-torso-shell` receives a bounded spring transform around the shoulder line. Horizontal lag now creates both bend and lengthening; `torsoFlex` controls lag/bend while `torsoStretch` controls elongation. This split exists only in the generated runtime asset; the source SVG remains byte-for-byte unchanged.

## Manual feel pass

1. Drag slowly left and right: limbs should lag gently without flailing.
2. Move quickly right and stop: tips should overshoot and settle.
3. Reverse quickly several times: limbs should swing across the body direction.
4. Move in circles: each limb should follow independently without runaway stretch.
5. Release after a fast move: existing tip motion should decay naturally.
6. Leave it still: the panel should change from `ACTIVE` to `SLEEP`.
7. Move as fast as possible: lengths and speeds should stay bounded and all values finite.

The pass/fail decision for feel is manual. Automated tests cover numerical bounds, finite-state recovery, and eventual sleep only.
