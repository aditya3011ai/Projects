# Template Master Prompt Folder (Single Source of Truth)

All prompts, workflow stage guides, and the new-project folder blueprint sit directly at the top of `Template Master Prompt file\`—no nested `Prompts\` folder to click through.

---

## Simple Pipeline Order (Start to Finish)

1. **Create Project Structure & Clean/Divide Story** (`Structure\structure.txt` + `divide story prompt\divide story and create parts.txt`)
   - Creates the exact new-project folders from `Structure\structure.txt` and copies `Structure\saved_voices.txt` into `Auido\`.
   - Keeps the original master story untouched inside `Story\`, fixes broken 1-word lines, strips `Chapter 1 / Chapter 2...` headings, and creates `Story\cleaned_story.txt` + `Story\ch 1-10\ch 1-10.txt` + `<= 24,000`-char parts.
2. **Audio (Cleaned Story Only), 68-Min Check & Page Count** (`Workflow_Stages\02_Audio_Generation_Merge_and_Transcript.txt`)
   - Generates per-part audio ONLY from cleaned parts (never raw original story).
   - If `ch 1-10` merged audio is **under 68 minutes (`< 4,080s`)**, deletes 10-chapter batches and re-splits from the untouched original story into **15-chapter batches** (`ch 1-15`, `ch 16-30`, ...).
   - Deletes temp part audios after merge and computes `Page Count = round(total_seconds / 5)`.
3. **Characters & Anime Locations** (`Create_Character_Sheets\Prompt.txt` + `<PROJECTS_ROOT>\Theme\`)
   - Uses `Theme\manhwa_style.txt` by default (or `Theme\anime_style.txt` / any custom theme you choose).
   - Outputs inside `Character create prompts\`:
     - `Global_Character_and_Location_Inventory.txt` (combined master file)
     - `Character prompts\` (`Global_character_inventory.txt` + `characters_prompts_v*.txt`)
     - `Location prompts\` (`Global_location_inventory.txt` + `locations_prompts_v*.txt` — anime/original locations appearing > 3 times only; Marvel/DC excluded).
4. **Master Scene Plan & Batch Split** (`Scene Plan\scene_plan_prompt.txt`)
   - Reads the full `Story\` folder (`ch X-Y.txt` files in order) + `Global_Character_and_Location_Inventory.txt`.
   - Outputs `Story\Master_Scene_Plan.txt` and per-batch `Story\ch X-Y\Scene_Plan_ch_X-Y.txt` with exact 1-based line numbers, `CHAR-...`/`LOC-...` IDs, future reality locks, anime-world styles, and visual thought cues (`PICTORIAL_CLOUD` visual-only no text / `FULL_VISUAL_SWITCH` / `REAL_SCENE_ONLY`).
5. **Comic Page Prompts** (`Create Comic Pages\prompt.txt` + `<PROJECTS_ROOT>\Theme\`)
   - Reads `ch X-Y.txt` + `Scene_Plan_ch_X-Y.txt` + `Global_Character_and_Location_Inventory.txt` + active theme.
   - Outputs `Create Comic Pages prompts\ch X-Y\page_prompts_v4_*.txt` (max 20 pages/file) + `Sequence.txt`.
6. **Downstream Production** (`Workflow_Stages\05_Downstream_Prompts_Reference.txt`)
   - Image generation (`rules_google_flow.txt`), safety rewrites (`Safe Prompt.txt`), renaming (`renmae.txt`), intro/outro (`intro_outro_prompt.txt`), YouTube title/description & thumbnail (`Thumnail\`), and video motion editing (`video eiditing\motions.txt.txt`).

---

## Top-Level Folder Map
- `Structure\` — `structure.txt` (new-project folder blueprint) + `saved_voices.txt`
- `divide story prompt\` — `divide story and create parts.txt`
- `Create_Character_Sheets\` — `Prompt.txt` (v3: Characters + Anime Locations), `rules_google_flow.txt`, `Safe Prompt.txt`
- `Scene Plan\` — `scene_plan_prompt.txt`
- `Create Comic Pages\` — `prompt.txt` (v5), `rules_google_flow.txt`, `Safe Prompt.txt`, `renmae.txt`
- `intro outro\` — `intro_outro_prompt.txt`
- `Thumnail\` — `thumnail-prompt-genrator.txt`, `title-description.txt`
- `video eiditing\` — `motions.txt.txt`
- `Workflow_Stages\` — Stage wrappers (`01` through `05`)
- `tts_tools\` — Local Python TTS scripts & voice models
- `old prompt\` — Archived older prompts
- `<PROJECTS_ROOT>\Theme\` — Visual themes (`manhwa_style.txt` **default**, `anime_style.txt`)
