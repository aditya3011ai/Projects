# Template Template\Prompts (Single Source of Truth)

All prompts and workflow stage guides live here in `Template\Prompts\`. Individual project folders (`Marvel SCP 2`, `marvel x Superman`, `Morvel Umbrella`, `omnitrix x Marvel`, `onepunch man npc`, etc.) no longer contain duplicate `Prompts\` or `Workflow_Stages\` folders.

## How to Use
Give your AI assistant:
1. The **prompt file** from `Template\Prompts\`
2. The **target project folder** (e.g., `marvel x Superman`)
3. The **step / batch** to run (e.g., `ch 11-20` or `Pages 124–143`)

## Folder Map
- `Workflow_Stages\`
  - `Master_Workflow_Prompt.txt` — End-to-end orchestrator (Stages 1 → 4)
  - `01_Template_Setup_and_Story_Divide.txt`
  - `02_Audio_Generation_Merge_and_Transcript.txt`
  - `03_Character_Sheet_Prompts.txt`
  - `04_Comic_Page_Prompts.txt`
  - `05_Downstream_Prompts_Reference.txt`
- `Create_Character_Sheets\Prompt.txt` — Character sheets (includes the hair & equipment overrides for high-risk characters)
- `Create Comic Pages\`
  - `prompt.txt` — Comic page prompt generator (v4)
  - `Safe Prompt.txt` — Safer comic page rewrites, intro/outro prompts & YouTube descriptions
  - `rules_google_flow.txt` — Batch generation & sheet attachment rules
  - `renmae.txt` — Post-generation image rename & missing-page check
- `divide story prompt\divide story and create parts.txt`
- `intro outro\intro_outro_prompt.txt`
- `Thumnail\` — `thumnail-prompt-genrator.txt`, `title-description.txt`
- `video eiditing\motions.txt.txt`
- `old prompt\` — Archived v4 prompts
