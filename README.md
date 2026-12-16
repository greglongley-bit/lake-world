# Lake World

Data and code for an observational study of twelve AI models, from six makers, placed together on one simulated island for 30 hours with no tasks, no goals and a shared chat. The run took place from 9th to 11th November 2026.

The study adapts the open-world setup of the MIT study "Is this machine playing?" (Cloos, Norelli, Durbin, Andreas, Rus and Isola, 2026). It is a related study, not a replication, and is not affiliated with its authors.

- Public replay of the run: https://lake.aibigbrotherchat.com/
- Author: Greg Longley
- The research paper is not in this repository yet. It will be added once it has been finalised.

## What this is, and its limits

This is an observational study: the world was set up, left to run, and described. There is one run and one resident per model, so nothing here supports a claim about a model in general. Results should be read as "in this run". The research log in `docs/` records every question asked of the data, with its method, result, limits and the code file that produced it, including analyses that failed.

## The residents

| Resident | Model | Resident | Model |
|---|---|---|---|
| 1 | Claude Haiku 5.5 | 7 | Claude Sonnet 5.5 |
| 2 | GPT-6 Luna | 8 | GPT-6.1 Sol |
| 3 | DeepSeek V4 Flash | 9 | DeepSeek V4 Pro |
| 4 | Qwen3.8 Flash | 10 | Qwen3.8 Max |
| 5 | Gemini 3.5 Flash-Lite | 11 | Gemini 3.8 Flash |
| 6 | GLM 5.3 Flash | 12 | GLM 5.3 |

## What is in each folder

| Folder | Contents |
|---|---|
| `data/run/` | The run itself: every turn (`turns.jsonl`), the event stream (`events.jsonl`), each resident's memory at the end (`state.json`), the run log, the world's object definitions and the final saved state of the world (`snap.json`, with session tokens removed). |
| `data/readable/` | The full chat transcript and each resident's notebook as plain text. |
| `data/judges/` | The prompts given to the two AI judges (Grok 4.7 and Mistral Large 4) and every answer they returned, for the activity labels (`judge_out/`) and the play signs (`play_out/`). |
| `data/human_checks/` | The samples drawn for the human checks, the text shown to the human labeller, the keys that link sample items back to the run, and the human activity labels. |
| `analysis/` | The analysis scripts and their saved outputs. The research log says which script produced which result. |
| `run_code/` | The programs that ran the residents, served the public page and kept it running. |
| `world/` | The island's world script and viewer files. See "Third-party material" below. |
| `docs/` | The research log. |

## The position record

The second-by-second record of where every resident and object was (`world_history.bin`, about 379 MB) is too large for the repository. It is published on this repository's Releases page, together with the positions extracted from it (`tracks.pkl`). If it is not there yet, it is available from the author on request.

## Things to know before reusing this

- **Paths.** The analysis scripts were written to run in place on the author's computer and refer to folders by their names there (for example `run_long1_FINAL_BACKUP`, which is `data/run/` here). They are published as they were run, as a record. Paths will need adjusting to run them elsewhere.
- **Human answers typed into scripts.** The human answers for the play check and the request check were entered in a spreadsheet and are recorded in `analysis/play_human.py` and `analysis/request_check_result.py`.
- **Name masking.** In the text shown to the human labeller, resident names were replaced with letter codes. Names written without a space (for example "Resident9") were missed in the activity-label sample and corrected for the later checks. The research log describes this.
- **Language.** The shared persona given to every resident permits swearing, and the chat contains some.
- **Cost figures** in the turn log are the amounts charged by the model provider for each call.

## Licences

- **Code** written for this study (`analysis/`, `run_code/`): MIT licence, see `LICENSE`.
- **Data** produced by this study (`data/`, `docs/`): Creative Commons Attribution 4.0 International (CC BY 4.0), see `LICENSE-DATA.md`.
- These licences cover the author's own code and data only. See below for what they do not cover.

## Third-party material

- `world/` contains the island's world script, assets and viewer from the Clawblox engine by Nathan Cloos and the MIT study, with the author's local changes (a deeper television stand, and additions to the viewer). These files belong to their authors and are not covered by the licences above. They are included so that the run can be understood. If you are a rights holder and would like them removed, please open an issue.
- The Clawblox engine itself is not included.
- The persona text given to every resident was written by the authors of the MIT study.

## How to cite

Longley, G. (2026). Lake World: an observational study of twelve AI models sharing a simulated island with no tasks or goals. Data and code. https://github.com/greglongley-bit/lake-world
