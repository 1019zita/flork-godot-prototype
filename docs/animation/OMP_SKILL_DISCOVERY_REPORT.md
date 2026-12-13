# OMP Skill Discovery Verification

> Audit snapshot: 2026-11-04. This report records observed behavior, not an assumption based on file presence.

## 1. Audit facts

| Item | Observed result |
|---|---|
| OMP version | `omp/18.14.1` (`omp --version`) |
| Project `.omp/skills/` before this task | Absent |
| Project `.omp/agents/` before this task | Absent |
| Project `AGENTS.md` | Present; legacy task governance; now contains a concise animation routing table |
| Global OMP config | `C:/Users/ASUS/.omp/agent/config.yml`; existing custom directories and skills were not modified |
| Project skill toggle | `.omp/config.yml` explicitly sets `skills.enablePiProject: true`; no global config change |
| GSAP package | `gsap: ^3.15.0` in `package.json`; no npm reinstall or package-lock change |
| Runtime animation area | `src/animation/`, `src/render/workshop/`, `src/devtools/animation-playground/`, `public/assets/rigs/`, `public/assets/manifests/` |
| Runtime changes in this task | None; only `.omp/`, `docs/animation/`, `AGENTS.md`, and project-control docs are in scope |

## 2. Project layout installed

OMP native discovery expects one level of skill directories:

```text
.omp/
├─ config.yml
├─ agents/
│  └─ animation-director.md
└─ skills/
   ├─ animation-spatial-foundation/SKILL.md
   ├─ animation-spatial-foundation/references/
   ├─ character-body-mechanics/SKILL.md
   ├─ character-body-mechanics/references/
   ├─ prop-contact-interaction/SKILL.md
   ├─ prop-contact-interaction/references/
   ├─ svg-rigging-gsap/SKILL.md
   ├─ svg-rigging-gsap/references/
   ├─ animation-visual-qa/SKILL.md
   ├─ animation-visual-qa/references/
   ├─ gsap-core/SKILL.md
   ├─ gsap-timeline/SKILL.md
   ├─ gsap-utils/SKILL.md
   ├─ gsap-plugins/SKILL.md
   ├─ gsap-performance/SKILL.md
   └─ GSAP-SKILLS-LICENSE.txt
```

The five Flork skills have project-authored `references/` directories. The selected upstream GSAP skill directories contained only `SKILL.md` at the pinned commit, so no upstream `references/` or `scripts/` were omitted. No empty or no-op script directories were added.

## 3. Fresh-session discovery evidence

A fresh non-interactive OMP launch was executed from the repository root with:

```text
omp -p --no-session --no-title \
  --model google-antigravity/gemini-3.8-flash \
  --tools read \
  --skills 'animation-*,character-*,prop-contact-interaction,svg-rigging-gsap,gsap-*' \
  --max-time 90 \
  "List every discovered skill ... then read ..."
```

Observed discovered names:

```text
animation-spatial-foundation
animation-visual-qa
character-body-mechanics
gsap-core
gsap-performance
gsap-plugins
gsap-timeline
gsap-utils
prop-contact-interaction
svg-rigging-gsap
```

The same fresh session resolved `skill://animation-visual-qa/references/review-matrix.md` and returned its first heading: `# Animation Review Matrix`. A separate filtered launch resolved `skill://animation-spatial-foundation/SKILL.md` and returned `# Flork Animation Spatial Foundation`.

This proves the normal OMP launch path discovers all ten project skills and can read a nested reference file.

## 4. Standalone read-subcommand caveat

`omp read skill://animation-spatial-foundation/SKILL.md` returned `Unknown skill` and listed only the pre-existing global skills, even though `omp read .omp/skills/animation-spatial-foundation/SKILL.md` reads the file and a normal fresh launch discovers it. This is a discrepancy in the standalone `omp read` path, not a failure of the normal launch discovery path. It was reported to the OMP tool QA channel.

Use the fresh launch path, `/skill:<name>`, or the model's `read` tool inside a project session for acceptance. Do not claim that the standalone `omp read skill://...` command passed.

## 5. Agent discovery configuration

`.omp/agents/animation-director.md` is a read-only project agent with `autoloadSkills` listing all ten skills. The frontmatter follows OMP's project-agent contract. It is optional; explicit `/skill:<name>` invocation remains the fallback and does not depend on the agent.

## 6. Invocation examples

```text
/skill:animation-spatial-foundation
/skill:prop-contact-interaction design a raw_stone pickup
/skill:svg-rigging-gsap review the arm hierarchy
/skill:animation-visual-qa review the pickup at 0.25x
```

For SVG/GSAP implementation, compose the Flork skill with only the needed official GSAP skills; do not load unrelated React, Vue, ScrollTrigger, or other upstream skills.

## 7. Acceptance boundary

The discovery gate is PASS for the normal OMP launch path. The runtime animation gate is unchanged: this task did not modify Workshop Scene, SVG artwork, PNG assets, GSAP clips, or the existing Animation Playground.