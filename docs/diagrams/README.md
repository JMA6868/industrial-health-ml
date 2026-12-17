# IndustrialSense AI — P2 Technical Diagram Library

Six English-language, 1600 × 900 (16:9) editable SVG diagrams for GitHub and presentation reuse. These represent completed research, not a deployed monitoring system. The P1 report (`ea88da1`) and frozen Stage 1 (`df392c6`) / Stage 2 (`6aec86b`) reports are authoritative.

| Diagram | Purpose | Suggested presentation |
|---|---|---|
| [D01](D01_overall_architecture.svg) | Overall system architecture | All three versions |
| [D02](D02_data_provenance.svg) | Data provenance & preprocessing | Middle / Detailed; LL01 companion |
| [D03](D03_stage1_anomaly_detection.svg) | Stage 1 | Frozen anomaly detector | All three versions |
| [D04](D04_stage2_physics_features.svg) | Stage 2 | Physics-informed features | Middle / Detailed |
| [D05](D05_model_evaluation.svg) | Model evaluation & ablation | Middle / Detailed |
| [D06](D06_evidence_reproducibility.svg) | Evidence & reproducibility | Middle / Detailed |

## Previews

![Overall system architecture](D01_overall_architecture.svg)

![Data provenance & preprocessing](D02_data_provenance.svg)

![Stage 1 | Frozen anomaly detector](D03_stage1_anomaly_detection.svg)

![Stage 2 | Physics-informed features](D04_stage2_physics_features.svg)

![Model evaluation & ablation](D05_model_evaluation.svg)

![Evidence & reproducibility](D06_evidence_reproducibility.svg)

## Editable sources

The SVG files contain native vector rectangles, paths and text, not raster screenshots. Edit with an SVG editor or edit the specifications in [generate_diagrams.mjs](generate_diagrams.mjs). The generator uses Node.js built-ins only. From the repository root:

```bash
node docs/diagrams/generate_diagrams.mjs
git diff -- docs/diagrams
```

No Python dependency, model run or change to frozen research code is needed. Use SVG insertion in PowerPoint; text/group editing behavior depends on Office version. Layout checks cover card bounds, overlap and estimated text width; final display and PowerPoint rendering should be reviewed during P4.

## Interpretation

D01 depicts parallel research workflows, not a validated cascade. D02 shows metadata and unresolved acquisition differences. D03 shows the final P99 rule, not the historical 0.18 threshold or LR baseline. D04 distinguishes PSD estimates from speed-dependent masks. D05 reports recording-level exploratory evaluation; 3,240 predictions are not independent assets. D06 distinguishes arithmetic/software verification from independent refitting and field validation. Do not remove qualifications or change frozen performance values.

Sources: [P1 report](../INDUSTRIALSENSE_FINAL_PROJECT_REPORT.md), [Stage 1 demo](../STAGE1_DEMO_GUIDE.md), [Stage 2 final report](../stage2_s2_5_6_final_research_report.md), [presentation plan](../INDUSTRIALSENSE_PRESENTATION_PLAN.md).
