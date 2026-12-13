# Animation Knowledge Sources and License Record

> Audit snapshot: 2026-11-04. URLs are pinned to the observed `main` commit where available. Source text is not copied into the Flork-specific skills unless explicitly noted.

## OMP discovery sources

| Source | Evidence used |
|---|---|
| `omp/18.14.1` (`omp --version`) | Installed OMP version at audit time |
| [`omp://skills.md`](omp://skills.md) | Native project layout: `.omp/skills/*/SKILL.md`, non-recursive discovery, explicit frontmatter, `skill://` resolution, project precedence |
| [`omp://task-agent-discovery.md`](omp://task-agent-discovery.md) | `.omp/agents/*.md`, `autoloadSkills`, agent frontmatter and discovery behavior |
| [`omp://config-usage.md`](omp://config-usage.md) | Project/user config roots and why project `.omp/skills` needs no global config edit |

## Upstream animation sources

| Repository / observed commit | License evidence | Knowledge absorbed | Explicitly not migrated |
|---|---|---|---|
| [greensock/gsap-skills `aed9cfd3277740755f6bfc1155c7aa645403b760`](https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760) | MIT; [`LICENSE`](https://github.com/greensock/gsap-skills/blob/aed9cfd3277740755f6bfc1155c7aa645403b760/LICENSE), Copyright GreenSock 2026 | The five selected official `SKILL.md` files are vendored verbatim under `.omp/skills/`; core/timeline/utils/plugins/performance API guidance | React, Vue, Svelte, ScrollTrigger and other unselected skills; no GSAP npm reinstall |
| [creativedswork/animation-skills `e5411ffd51003af138022e32fb97392218b01043`](https://github.com/creativedswork/animation-skills/tree/e5411ffd51003af138022e32fb97392218b01043) | GitHub API reported no repository license; no root `LICENSE` appeared in the inspected tree | Weight, base of support, anticipation, contact/load sequencing, acting vs correctness, fixed cases, initial/corrected A/B workflow, lessons and transfer evidence | Blender, Meshy, Three.js viewer, GLB, `.trae` layout, and source text are not copied |
| [calesthio/OpenMontage `d21f5d4eaa08422b09c7091757a05affcbabb35b`](https://github.com/calesthio/OpenMontage/tree/d21f5d4eaa08422b09c7091757a05affcbabb35b) | Repository metadata: AGPL-3.0; the inspected `svg-character-animation/SKILL.md` declares MIT. No source file is copied because the relationship was not independently resolved. | SVG pivot/origin discipline, transform-first motion, timeline labels, multi-part coordination, pose holds, rendered-frame quality checks | Remotion, HyperFrames, frame-driven rendering, AGPL source text and runtime |
| [dcc-mcp/dcc-mcp-blender `8d8027fe4377b4d399d545869fc11b80e04ff785`](https://github.com/dcc-mcp/dcc-mcp-blender/tree/8d8027fe4377b4d399d545869fc11b80e04ff785) | Repository source metadata: MIT; README notes Blender Extensions distribution has GPL-3.0-or-later requirements | Capability decomposition and routing idea: rigging → pose → animation → validation, typed narrow skills, validation evidence | Blender MCP, Blender runtime, Python tools, addon installation |
| [pixijs/pixijs-skills `83760c6f53462ca9cecd68055041f5a8c94758ce`](https://github.com/pixijs/pixijs-skills/tree/83760c6f53462ca9cecd68055041f5a8c94758ce) | MIT; repository metadata and [`LICENSE`](https://github.com/pixijs/pixijs-skills/blob/83760c6f53462ca9cecd68055041f5a8c94758ce/LICENSE) | Scene graph, local/world/screen coordinates, parent-child transforms, pivot, bounds, render order and layers as portable mental models | PixiJS runtime, renderer, Container/RenderLayer APIs, GPU-specific behavior |

## Vendored files

The five official GSAP skills were fetched from the pinned commit and copied without content adaptation:

- `.omp/skills/gsap-core/SKILL.md`
- `.omp/skills/gsap-timeline/SKILL.md`
- `.omp/skills/gsap-utils/SKILL.md`
- `.omp/skills/gsap-plugins/SKILL.md`
- `.omp/skills/gsap-performance/SKILL.md`
- `.omp/skills/GSAP-SKILLS-LICENSE.txt`

The upstream selected skill directories contained only `SKILL.md` at this commit; no upstream `references/` or `scripts/` were omitted. Flork skills add only project-authored references required by their contracts; no fake scripts or no-op validation tools are included in this knowledge-only phase.

## Attribution and maintenance

Keep the pinned commit and license file with the vendored GSAP skills. If upstream skills are refreshed, update the commit, hashes, and review scope together. Keep third-party concepts clearly separated from Flork implementation facts.