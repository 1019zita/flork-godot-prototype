# Flork Animation Skill Routing

## 1. Primary routes

| Task | Primary Skill | Compose with |
|---|---|---|
| Scene layout, coordinate conversion, anchors, bounds, support, depth | `animation-spatial-foundation` | `animation-visual-qa` |
| Character posture, weight, balance, reach/bend/turn/lift | `character-body-mechanics` | `animation-spatial-foundation`; `prop-contact-interaction` when loaded |
| Hand/prop contact, pickup, hold, manipulation, release | `prop-contact-interaction` | `animation-spatial-foundation`; `character-body-mechanics` for load transfer |
| SVG hierarchy, pivots, nested groups, FK/IK, GSAP lifecycle | `svg-rigging-gsap` | relevant official GSAP skills |
| Timeline/tween/ease/utility implementation | `gsap-core` / `gsap-timeline` / `gsap-utils` | `svg-rigging-gsap` |
| GSAP plugin registration or plugin-specific behavior | `gsap-plugins` | `svg-rigging-gsap`; do not add a plugin without need |
| GSAP performance, layout/transform, cleanup | `gsap-performance` | `gsap-core` / `gsap-timeline` |
| Playback, key-pose sampling, continuity, penetration, A/B review | `animation-visual-qa` | all relevant design skills |

## 2. Composition examples

- `reach to stone`: spatial foundation → body mechanics → prop interaction → SVG/GSAP → visual QA.
- `pick up and inspect`: spatial foundation → body mechanics + prop interaction → SVG/GSAP → visual QA.
- `fix a timeline label/ease`: `svg-rigging-gsap` + `gsap-timeline`/`gsap-core`; run visual QA if behavior changes.
- `fix a grip jump`: spatial foundation + prop interaction first; GSAP implementation second; QA at attach/detach frames.
- `make playback slower`: visual QA/playground planning; do not change action timing unless the action spec changes.

## 3. Source boundaries

The Blender-oriented source skills inform general weight/contact/acting knowledge only. The OpenMontage SVG source informs SVG pivots and timeline composition only. PixiJS sources inform scene-graph terminology and coordinate/layer mental models only. No Blender, Remotion, HyperFrames, PixiJS, or physics runtime is introduced.

## 4. OMP invocation

Project skills are discovered from `.omp/skills/<skill-name>/SKILL.md` without modifying global config. A new session can invoke them explicitly with:

```text
/skill:animation-spatial-foundation
/skill:prop-contact-interaction design a pickup for raw_stone
```

The five official GSAP skills are selected independently or together with `svg-rigging-gsap`. Relative references remain inside each skill directory.

An optional project `animation-director` agent may use `autoloadSkills` to load this complete set. If it is not installed or not selected, explicit skill invocation remains the canonical fallback.

## 5. Phase boundary

This routing layer does not authorize changes to Workshop Scene, SVG assets, GSAP runtime, PNGs, or the existing Playground. Runtime implementation begins only after an action spec and a Phase 2.1 task are explicitly selected.