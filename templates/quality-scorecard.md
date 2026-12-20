# Quality scorecard

Record the result in the private review JSON printed by finish.py. The checks supply the technical score. Use whole points and give a specific observation for each category, including a timestamp or a source frame where possible.

| Category | Maximum | What earns full marks |
| --- | ---: | --- |
| Image quality | 15 | Sharp eyes and materials, believable shadows and reflections, clean edges at full size. |
| Continuity | 15 | The face, wardrobe, props, geography and light match across cuts. |
| Animation | 15 | Natural weight and contact, readable gestures and stable anatomy. |
| Storytelling | 15 | A visible obstacle, a convincing demonstration and one clear next step. |
| Voice | 15 | Every word is correct, the performance sounds natural and the brand is pronounced correctly. |
| Sound | 10 | Dialogue is clear on a small speaker. Effects match the action and leave room for speech. |
| Readability | 10 | The offer and action read at viewing size. Captions clear controls. For a text-free brief judge visual clarity. |
| Technical export | 5 | The exported file passes the automated checks. |

Give full credit only when the evidence warrants it. Deduct one point for a small distraction. Deduct two or more when a flaw recurs or weakens understanding. Record the precise flaw. Repair critical defects even if the total reaches 95.

Narrated ads require 95/100. With no narration, omit voice. For silent exports also omit sound. The tool tests the exact fraction of applicable points before rounding. Never award unused points or change the weights.

Leave unresolved_defects as a list of open problems. Set it to [] only after checking every critical issue in QUALITY_STANDARD.md. An empty score, repeated evidence or a single remaining defect prevents delivery.
