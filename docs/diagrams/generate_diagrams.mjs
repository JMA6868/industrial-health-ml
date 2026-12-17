// P2: editable diagram specifications and deterministic SVG generator.
// Run: node docs/diagrams/generate_diagrams.mjs
import {writeFileSync} from "node:fs";
import {fileURLToPath} from "node:url";
import {dirname,join} from "node:path";
const diagrams = [
  {
    "file": "D01_overall_architecture.svg",
    "title": "Overall system architecture",
    "sub": "Two implemented research workflows | One shared engineering foundation",
    "cards": [
      {
        "x": 480,
        "y": 145,
        "w": 640,
        "h": 105,
        "title": "CWRU drive-end vibration data",
        "lines": [
          "49 recordings: 4 normal + 45 fault"
        ],
        "tone": "navy"
      },
      {
        "x": 70,
        "y": 310,
        "w": 690,
        "h": 145,
        "title": "Stage 1 | Anomaly detection",
        "lines": [
          "Harmonize to 12 kHz • RMS windows",
          "Normal P99 threshold • recording rule"
        ],
        "tone": "blue"
      },
      {
        "x": 840,
        "y": 310,
        "w": 690,
        "h": 145,
        "title": "Stage 2 | Fault diagnosis",
        "lines": [
          "45 faults • geometry and RPM audit",
          "Raw + envelope features • fixed LR / RF"
        ],
        "tone": "teal"
      },
      {
        "x": 70,
        "y": 505,
        "w": 690,
        "h": 115,
        "title": "Normal / Abnormal",
        "lines": [
          "45/45 evaluated faults; 0/2 normal alarms"
        ],
        "tone": "blue"
      },
      {
        "x": 840,
        "y": 505,
        "w": 690,
        "h": 115,
        "title": "Inner race / Ball / Outer race",
        "lines": [
          "Condition-group evaluation • OOF predictions"
        ],
        "tone": "teal"
      },
      {
        "x": 70,
        "y": 675,
        "w": 1460,
        "h": 90,
        "title": "Shared engineering foundation",
        "lines": [
          "Input validation  •  deterministic splits  •  regression tests  •  version control  •  evidence hashes"
        ],
        "tone": "neutral"
      }
    ],
    "arrows": [
      [
        [
          800,
          250
        ],
        [
          800,
          280
        ],
        [
          415,
          280
        ],
        [
          415,
          310
        ]
      ],
      [
        [
          800,
          280
        ],
        [
          1185,
          280
        ],
        [
          1185,
          310
        ]
      ],
      [
        [
          415,
          455
        ],
        [
          415,
          505
        ]
      ],
      [
        [
          1185,
          455
        ],
        [
          1185,
          505
        ]
      ]
    ],
    "note": "Separate research workflows; a Stage 1 → Stage 2 operational cascade has not been evaluated.",
    "source": "P1 §§3–4 | Stage 1 df392c6 | Stage 2 6aec86b"
  },
  {
    "file": "D02_data_provenance.svg",
    "title": "Data provenance & preprocessing",
    "sub": "Verify acquisition context before designing features or evaluation",
    "cards": [
      {
        "x": 70,
        "y": 145,
        "w": 460,
        "h": 145,
        "title": "Acquisition context",
        "lines": [
          "Motor / dynamometer • DE sensor",
          "EDM faults • sampling metadata"
        ],
        "tone": "navy"
      },
      {
        "x": 570,
        "y": 145,
        "w": 460,
        "h": 145,
        "title": "49 selected recordings",
        "lines": [
          "4 Normal at 48 kHz",
          "45 Fault at 12 kHz"
        ],
        "tone": "blue"
      },
      {
        "x": 1070,
        "y": 145,
        "w": 460,
        "h": 145,
        "title": "Validated recording inputs",
        "lines": [
          "MAT loading • finite values",
          "Preserve recording ID / metadata"
        ],
        "tone": "blue"
      },
      {
        "x": 70,
        "y": 365,
        "w": 460,
        "h": 145,
        "title": "Stage 1 | Harmonize",
        "lines": [
          "Target sampling: 12 kHz",
          "Normal calibration: IDs 97, 98"
        ],
        "tone": "blue"
      },
      {
        "x": 570,
        "y": 365,
        "w": 460,
        "h": 145,
        "title": "Stage 2 | Fault subset",
        "lines": [
          "37 SKF + 8 NTN • 15 proxy groups",
          "37 file RPM; 8 nominal fallbacks"
        ],
        "tone": "teal"
      },
      {
        "x": 1070,
        "y": 365,
        "w": 460,
        "h": 145,
        "title": "Provenance limitations",
        "lines": [
          "Gain / sensor calibration unknown",
          "Physical-bearing IDs unverified"
        ],
        "tone": "amber"
      },
      {
        "x": 70,
        "y": 610,
        "w": 1460,
        "h": 135,
        "title": "Interpretation guardrail",
        "lines": [
          "Manufacturer, defect size/depth and class coverage are confounded.",
          "Resampling harmonizes sample rate; it does not establish acquisition equivalence."
        ],
        "tone": "neutral"
      }
    ],
    "arrows": [
      [
        [
          530,
          217
        ],
        [
          570,
          217
        ]
      ],
      [
        [
          1030,
          217
        ],
        [
          1070,
          217
        ]
      ],
      [
        [
          1300,
          290
        ],
        [
          1300,
          330
        ],
        [
          300,
          330
        ],
        [
          300,
          365
        ]
      ],
      [
        [
          800,
          330
        ],
        [
          800,
          365
        ]
      ],
      [
        [
          1300,
          330
        ],
        [
          1300,
          365
        ]
      ]
    ],
    "note": "Audit provenance before modeling, not only after observing performance.",
    "source": "P1 §3 | Stage 1 acquisition audit | S2.5.1 RPM review"
  },
  {
    "file": "D03_stage1_anomaly_detection.svg",
    "title": "Stage 1 | Frozen anomaly detector",
    "sub": "Healthy-reference calibration and recording-level decisions",
    "cards": [
      {
        "x": 70,
        "y": 145,
        "w": 450,
        "h": 145,
        "title": "Calibration: normal 97 & 98",
        "lines": [
          "Harmonize to 12 kHz",
          "Compute window RMS distribution"
        ],
        "tone": "blue"
      },
      {
        "x": 575,
        "y": 145,
        "w": 955,
        "h": 145,
        "title": "Freeze healthy-reference threshold",
        "lines": [
          "Normal RMS P99 = 0.07467624803042527",
          "No threshold tuning on evaluation recordings"
        ],
        "tone": "navy"
      },
      {
        "x": 70,
        "y": 365,
        "w": 460,
        "h": 145,
        "title": "Input recording",
        "lines": [
          "Validated DE vibration",
          "Harmonize to 12 kHz"
        ],
        "tone": "blue"
      },
      {
        "x": 570,
        "y": 365,
        "w": 460,
        "h": 145,
        "title": "Sliding RMS windows",
        "lines": [
          "1,200 samples (100 ms)",
          "Step: 600 samples (50 ms)"
        ],
        "tone": "blue"
      },
      {
        "x": 1070,
        "y": 365,
        "w": 460,
        "h": 145,
        "title": "Flag anomalous windows",
        "lines": [
          "RMS > frozen P99",
          "Compute anomalous fraction f"
        ],
        "tone": "blue"
      },
      {
        "x": 70,
        "y": 610,
        "w": 690,
        "h": 125,
        "title": "NORMAL",
        "lines": [
          "f ≤ 0.05"
        ],
        "tone": "teal"
      },
      {
        "x": 840,
        "y": 610,
        "w": 690,
        "h": 125,
        "title": "ABNORMAL",
        "lines": [
          "f > 0.05"
        ],
        "tone": "amber"
      }
    ],
    "arrows": [
      [
        [
          520,
          217
        ],
        [
          575,
          217
        ]
      ],
      [
        [
          1050,
          290
        ],
        [
          1050,
          325
        ],
        [
          1300,
          325
        ],
        [
          1300,
          365
        ]
      ],
      [
        [
          530,
          437
        ],
        [
          570,
          437
        ]
      ],
      [
        [
          1030,
          437
        ],
        [
          1070,
          437
        ]
      ],
      [
        [
          1300,
          510
        ],
        [
          1300,
          560
        ],
        [
          415,
          560
        ],
        [
          415,
          610
        ]
      ],
      [
        [
          1185,
          560
        ],
        [
          1185,
          610
        ]
      ]
    ],
    "note": "Observed: 45/45 previously evaluated faults detected; 0/2 previously evaluated normal alarms.",
    "source": "Stage 1 v1.0 df392c6 | STAGE1_DEMO_GUIDE.md"
  },
  {
    "file": "D04_stage2_physics_features.svg",
    "title": "Stage 2 | Physics-informed features",
    "sub": "Fixed spectral transforms and two speed policies",
    "cards": [
      {
        "x": 70,
        "y": 145,
        "w": 460,
        "h": 145,
        "title": "45 fault recordings",
        "lines": [
          "12 kHz DE • one vector per record",
          "T5 time statistics retained"
        ],
        "tone": "blue"
      },
      {
        "x": 570,
        "y": 145,
        "w": 960,
        "h": 145,
        "title": "Geometry and RPM references",
        "lines": [
          "SKF: BPFI 5.4152; BPFO 3.5848 • NTN geometry unverified",
          "Mixed: 37 file + 8 nominal RPM; nominal: all nominal RPM"
        ],
        "tone": "teal"
      },
      {
        "x": 70,
        "y": 365,
        "w": 460,
        "h": 145,
        "title": "Raw PSD",
        "lines": [
          "Welch: 2 s windows",
          "0.5 Hz frequency grid"
        ],
        "tone": "blue"
      },
      {
        "x": 570,
        "y": 365,
        "w": 460,
        "h": 145,
        "title": "Low envelope PSD",
        "lines": [
          "1–3 kHz band-pass",
          "Hilbert envelope → Welch"
        ],
        "tone": "teal"
      },
      {
        "x": 1070,
        "y": 365,
        "w": 460,
        "h": 145,
        "title": "High envelope PSD",
        "lines": [
          "3–5 kHz band-pass",
          "Hilbert envelope → Welch"
        ],
        "tone": "teal"
      },
      {
        "x": 70,
        "y": 610,
        "w": 1460,
        "h": 135,
        "title": "Frozen feature archive | 45 × 73 per RPM policy",
        "lines": [
          "T5 (5) + R12 (12) + E24 (24) + S8 (8) + O24 (24)",
          "Relative power: 0.5–500 Hz denominator • fixed masks • metadata separate"
        ],
        "tone": "navy"
      }
    ],
    "arrows": [
      [
        [
          300,
          290
        ],
        [
          300,
          365
        ]
      ],
      [
        [
          300,
          330
        ],
        [
          1300,
          330
        ],
        [
          1300,
          365
        ]
      ],
      [
        [
          800,
          330
        ],
        [
          800,
          365
        ]
      ],
      [
        [
          300,
          510
        ],
        [
          300,
          610
        ]
      ],
      [
        [
          800,
          510
        ],
        [
          800,
          610
        ]
      ],
      [
        [
          1300,
          510
        ],
        [
          1300,
          610
        ]
      ],
      [
        [
          1530,
          217
        ],
        [
          1560,
          217
        ],
        [
          1560,
          675
        ],
        [
          1530,
          675
        ]
      ]
    ],
    "note": "Geometry and RPM define feature masks, not PSD estimates. No full 73-feature model was fitted.",
    "source": "S2.5.1–3 | Frozen feature matrices 37f9433"
  },
  {
    "file": "D05_model_evaluation.svg",
    "title": "Model evaluation & ablation",
    "sub": "Fixed configurations • fold-local training • recording-level predictions",
    "cards": [
      {
        "x": 70,
        "y": 145,
        "w": 460,
        "h": 145,
        "title": "Frozen features",
        "lines": [
          "45 × 73 per policy",
          "10 subsets → 18 configurations"
        ],
        "tone": "blue"
      },
      {
        "x": 570,
        "y": 145,
        "w": 460,
        "h": 145,
        "title": "Baseline replay gate",
        "lines": [
          "T5: 180/180 labels matched",
          "Stop if archived labels differ"
        ],
        "tone": "navy"
      },
      {
        "x": 1070,
        "y": 145,
        "w": 460,
        "h": 145,
        "title": "Two fixed split protocols",
        "lines": [
          "Leave-one-load-out: 4 folds",
          "Condition-group: 3 folds"
        ],
        "tone": "teal"
      },
      {
        "x": 70,
        "y": 365,
        "w": 460,
        "h": 145,
        "title": "Training fold only",
        "lines": [
          "Fit scaler inside LR pipeline",
          "Fit LR or RF; fixed parameters"
        ],
        "tone": "blue"
      },
      {
        "x": 570,
        "y": 365,
        "w": 460,
        "h": 145,
        "title": "Validation fold only",
        "lines": [
          "Apply fitted pipeline",
          "One prediction per recording"
        ],
        "tone": "teal"
      },
      {
        "x": 1070,
        "y": 365,
        "w": 460,
        "h": 145,
        "title": "Pooled OOF evaluation",
        "lines": [
          "Accuracy • macro-F1 • recall",
          "Confusions • subgroup errors"
        ],
        "tone": "teal"
      },
      {
        "x": 70,
        "y": 610,
        "w": 1460,
        "h": 135,
        "title": "Experiment budget and primary comparison",
        "lines": [
          "18 configurations × 2 models × 7 folds = 252 fits • 3,240 OOF predictions",
          "Primary: mixed E24 vs T5, condition-group macro-F1 (per model)"
        ],
        "tone": "navy"
      }
    ],
    "arrows": [
      [
        [
          530,
          217
        ],
        [
          570,
          217
        ]
      ],
      [
        [
          1030,
          217
        ],
        [
          1070,
          217
        ]
      ],
      [
        [
          1300,
          290
        ],
        [
          1300,
          325
        ],
        [
          300,
          325
        ],
        [
          300,
          365
        ]
      ],
      [
        [
          530,
          437
        ],
        [
          570,
          437
        ]
      ],
      [
        [
          1030,
          437
        ],
        [
          1070,
          437
        ]
      ],
      [
        [
          1300,
          510
        ],
        [
          1300,
          610
        ]
      ]
    ],
    "note": "All 45 recordings previously examined; condition proxies are not verified physical-bearing IDs.",
    "source": "S2.5.4 protocol 6bec197 | S2.5.5 comparison ca891ab"
  },
  {
    "file": "D06_evidence_reproducibility.svg",
    "title": "Evidence & reproducibility",
    "sub": "Freeze inputs, verify transformations, preserve outputs and qualify claims",
    "cards": [
      {
        "x": 70,
        "y": 145,
        "w": 460,
        "h": 145,
        "title": "S2.5.2 | Spectral evidence",
        "lines": [
          "135 PSDs • config + metadata",
          "Frozen input SHA-256 hashes"
        ],
        "tone": "blue"
      },
      {
        "x": 570,
        "y": 145,
        "w": 460,
        "h": 145,
        "title": "S2.5.3 | Feature evidence",
        "lines": [
          "Two 45 × 73 matrices",
          "6,120/6,120 spectral values match"
        ],
        "tone": "teal"
      },
      {
        "x": 1070,
        "y": 145,
        "w": 460,
        "h": 145,
        "title": "S2.5.4 | Model evidence",
        "lines": [
          "3,240 OOF predictions",
          "252 fold + 72 pooled metrics"
        ],
        "tone": "teal"
      },
      {
        "x": 70,
        "y": 365,
        "w": 460,
        "h": 145,
        "title": "Software verification",
        "lines": [
          "398 tests passed (user-run)",
          "180/180 baseline replay labels"
        ],
        "tone": "navy"
      },
      {
        "x": 570,
        "y": 365,
        "w": 460,
        "h": 145,
        "title": "Prediction-level audit",
        "lines": [
          "324/324 metric records matched",
          "Zero captured model warnings"
        ],
        "tone": "navy"
      },
      {
        "x": 1070,
        "y": 365,
        "w": 460,
        "h": 145,
        "title": "Evidence preservation",
        "lines": [
          "Git: source / reports / references",
          "External: original evidence ZIPs"
        ],
        "tone": "amber"
      },
      {
        "x": 70,
        "y": 610,
        "w": 1460,
        "h": 135,
        "title": "Qualified research freeze",
        "lines": [
          "Stage 1: df392c6  •  Stage 2: 6aec86b  •  P1: ea88da1",
          "Computational verification ≠ independent refit or physical-bearing / field validation"
        ],
        "tone": "neutral"
      }
    ],
    "arrows": [
      [
        [
          530,
          217
        ],
        [
          570,
          217
        ]
      ],
      [
        [
          1030,
          217
        ],
        [
          1070,
          217
        ]
      ],
      [
        [
          300,
          290
        ],
        [
          300,
          365
        ]
      ],
      [
        [
          800,
          290
        ],
        [
          800,
          365
        ]
      ],
      [
        [
          1300,
          290
        ],
        [
          1300,
          365
        ]
      ],
      [
        [
          300,
          510
        ],
        [
          300,
          610
        ]
      ],
      [
        [
          800,
          510
        ],
        [
          800,
          610
        ]
      ],
      [
        [
          1300,
          510
        ],
        [
          1300,
          610
        ]
      ]
    ],
    "note": "Keep private evidence and external backups; /tmp and a clean Git status are not backup guarantees.",
    "source": "P1 §7 | S2.5.3 QC | S2.5.5 audit | S2.5.6 freeze"
  }
];
function render(d){
const esc=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
const palette={navy:["#142B49","#FFFFFF","#CAD9E8","#142B49"],blue:["#EEF4FB","#173C69","#294F73","#7DA6D1"],teal:["#EAF6F2","#16594C","#245D56","#72AE9D"],amber:["#FFF5E7","#754918","#815B2B","#D5AD73"],neutral:["#EDF1F5","#22374D","#3D5369","#C2CCD7"]};
const t=(x,y,s,size,fill,weight=400)=>`<text x="${x}" y="${y}" font-size="${size}" font-weight="${weight}" fill="${fill}">${esc(s)}</text>`;
const parts=[`<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" role="img" aria-labelledby="title desc"><title id="title">${esc(d.title)}</title><desc id="desc">${esc(d.sub+". "+d.note)}</desc><defs><marker id="arrow" markerWidth="12" markerHeight="12" refX="11" refY="6" orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0 L12 6 L0 12 Z" fill="#64798D"/></marker></defs><rect width="1600" height="900" fill="#FFFFFF"/><g font-family="Arial, Helvetica, sans-serif">`,t(70,40,"INDUSTRIALSENSE AI  /  "+d.file.slice(0,3),18,"#47718D",700),t(70,86,d.title,43,"#142B49",700),t(70,120,d.sub,24,"#50667C")];
for(const p of d.arrows)parts.push(`<polyline points="${p.map(x=>x.join(",")).join(" ")}" fill="none" stroke="#64798D" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" marker-end="url(#arrow)"/>`);
for(const c of d.cards){const [bg,fg,body,stroke]=palette[c.tone];parts.push(`<rect x="${c.x}" y="${c.y}" width="${c.w}" height="${c.h}" rx="12" fill="${bg}" stroke="${stroke}" stroke-width="2"/>`,t(c.x+22,c.y+36,c.title,25,fg,700),...c.lines.map((s,i)=>t(c.x+22,c.y+67+29*i,s,22,body)));}
parts.push(`<line x1="70" x2="1530" y1="793" y2="793" stroke="#CFD8E1" stroke-width="2"/>`,t(70,827,d.note,21,"#344C65",600),t(70,863,d.source,18,"#65798B"),"</g></svg>\n");return parts.join("\n");
}
function validate(d){for(const c of d.cards){if(c.x<0||c.y<140||c.x+c.w>1600||c.y+c.h>780||67+(c.lines.length-1)*29>c.h-10)throw Error("geometry "+d.file+" "+c.title);
for(const [s,size] of [[c.title,25],...c.lines.map(s=>[s,22])])if(s.length*size*.55>c.w-32)throw Error("text estimate "+d.file+" "+s);}
for(let i=0;i<d.cards.length;i++)for(let j=i+1;j<d.cards.length;j++){const a=d.cards[i],b=d.cards[j];if(a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h)throw Error("overlap "+d.file)}
}
const folder = dirname(fileURLToPath(import.meta.url));
for(const d of diagrams){validate(d);writeFileSync(join(folder,d.file),render(d),"utf8");}
