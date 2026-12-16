## Lake world: analysis plan

> Published copy of the research log for the Lake World study, exported on 16th December 2026 from the working document. One change has been made for publication: the name of a volunteer second labeller, whose labelling was not completed and is not used, has been replaced with 'the second labeller'. Nothing else has been altered.

Written: Tuesday 10th November 2026, before any results have been analysed. The only thing looked at so far is a count of actions per resident (see section 3). This plan should be fixed before the main analysis is run, and any later change should be listed at the end with its date and reason.

### 1. Purpose, and what this is not

The lake world is an independent re-creation of the MIT study "Is this machine playing?" (Cloos, Norelli, Durbin, Andreas, Rus and Isola). The aim is to describe what 12 different AI models do when left alone on an island together, and to compare that with the MIT findings where the comparison is fair.

It is not a replication. The differences matter for what we can claim:
- MIT ran 13 identical copies of one model (Claude Opus 4.7), each alone. We run 12 different models, one each, in the same world, able to talk to each other.
- MIT had a control group with empty memory and four timed tasks. We have neither (see section 8).
- With one resident per model, differences between models cannot be tested for statistical significance. They are descriptive. We should say so every time.
- The MIT paper is a preprint and has not been peer reviewed.

### 2. What MIT did (for reference)
- Two labelling procedures (Appendices C.1 and C.2). First, for the activity-by-agent chart, Claude Opus 4.7 read each agent's final memory files and ticked, for a fixed list of about 20 activities (towers, stairs, ground patterns, sports such as basketball and juggling, techniques such as jumping before throwing, and so on), whether the agent recorded trying or completing each. Second, for the timelines, the same model split each hour's transcript into spans of its own choosing and gave each span one activity label, plus workspace (only editing notes), resting, or unavailable (a provider outage).
- Play scoring (Appendices C.6 and D). Claude Opus 5 read whole runs, three at a time in random order with model names removed, and listed episodes (continuous or recurring undertakings). It scored each episode from 0 to 100 on four signs of play: self-imposed structure, recurrence with variation, enacted symbolic interpretation, and flexible self-direction. It used worked examples at 0, 50 and 100 (invented examples about a ball, a melody, a cardboard box and magnetic rods). It reported only episodes scoring at least 50 on at least one sign. Only actions in the world count as evidence. Chat, notes and self-description cannot start an episode or raise a score. Finding no episodes is an acceptable answer.
- They counted cumulative distinct activity labels over time, as a mean with standard deviation across agents.
- They counted how many agents recorded each technique (for example jumping before throwing), and tracked memory-file growth.
- They compared 13 agents with 30 hours of memory against 13 with empty memory on four one-hour tasks, reporting means and maxima.
- They ran a memory-removal test on three agents (five one-hour trials per condition) using two-sided Mann-Whitney U tests.

Corrected on 10th November 2026 after reading the full paper, including all appendices, and MIT's released prompts and templates. The paper reports no check of how well the AI labels agree with human labels. Sections 5.1 and 5.2 of this plan depart from MIT's procedures in three ways (30-minute segments instead of whole-run episodes, a score for every segment, and chat counting as evidence). Greg is to decide whether to follow MIT more closely. See the changes list at the bottom.

### 3. Our data
- Turn log: every resident turn, with time, model, action taken, cost, number of tries, and whether the reply could be read. About 6,069 turns by 07:05 on 10th November.
- Event log: actions and chat messages with run-clock times.
- Memory: each resident's saved notes. There are two kinds: "semantic" (things the resident believes it has verified) and "episodic" (a running diary, about 484 entries per resident so far).
- Chat: every message sent between residents.
- World replay file: positions of every object and resident over time.

What I have already looked at: raw action counts per resident (for example, Gemini 3.5 Flash-Lite spent 333 of 556 turns chatting; GLM 5.3 returned no valid action on 256 of 450 turns). Nothing else. These counts do not feed into the choices below.

### 4. Questions
- What do residents do? The mix of activities per resident and over time.
- Does it look like play? Scores on the four signs of play, per resident.
- How varied is it, and does variety grow? Cumulative distinct activities over time.
- Which techniques get discovered, and do they spread? This is where our design adds something MIT could not look at, because our residents can tell each other things.
- How fast do memories grow, and what do they hold?
- Who talks to whom? The shape of the conversation network.
- Shared goals. A case study of the book-on-the-TV-stand goal, which many residents pursued for hours without succeeding (see section 7).
- How do the models differ? Descriptive comparison only.

### 5. Methods

#### 5.1 Activity labelling (Method B, our own; Method A follows MIT, see the changes list)
- I fix the list of activity labels now: exploring and moving; carrying objects; placing or building; digging and planting; fishing; throwing; jumping; raising or lowering the ground; reading; coordinating with others in chat; social chat; resting or doing nothing; home-making (raising ground, digging, planting or placing things around one place that the resident keeps returning to, added on 10th November, see the changes list); and "no valid action" (a turn the world could not read).
- Each resident's transcript is cut into 30-minute segments and each segment gets its main activity labels.
- Two different AI judges from different labs label every segment independently, with model names replaced by codes (Resident A to L).
- A human check: you or a second rater label a random sample of 60 segments. I report how often the AI judges and the human agree (Cohen's kappa).
- Where the two AI judges disagree, I report the disagreement rate and use the first judge's label, then repeat the analysis with the second judge's labels to see whether conclusions change.

#### 5.2 Play scores (Method B, our own; Method A follows MIT, see the changes list)
- The same two judges score each 30-minute segment from 0 to 100 on the four signs: rule-making, varied recurrence, make-believe and doing it for its own sake.
- Each sign gets written anchor examples (including examples of ordinary human play, as MIT did), fixed before scoring.
- Per resident, I report the sum and the average per segment. Sums depend on how many turns a resident took, so averages are the main figure.

#### 5.3 Variety over time

Count the cumulative number of distinct activity labels per resident by hour. Because our list is fixed and short, this measure has a ceiling, and I will say so, as MIT did. The main chart shows one line per resident rather than a mean, because with 12 different models a mean hides more than it shows.

#### 5.4 Techniques and how they spread
- Extract techniques and beliefs from each resident's semantic notes (for example "throw while jumping goes higher").
- Merge the same technique across residents by hand, with a written merge rule.
- For each technique, record the first time each resident wrote it down, and whether the resident had seen it in chat first. A technique first written after another resident mentioned it in chat is counted as "heard", otherwise "found independently".
- Report counts only: how many techniques, how many residents hold each, and what share were heard rather than found.

#### 5.5 Memory

Size of each resident's notes over time, split into semantic and episodic. Report growth per hour. Also record how many entries each resident deletes or corrects, and how many false beliefs get corrected by others in chat.

#### 5.6 Conversation network

Count messages between each pair, use who is named in a message as the recipient, and report which residents are central and which are silent. Descriptive only.

#### 5.7 Positions

Heatmaps of where each resident spends time, from the replay file. Also the time each spends on raised ground.

### 6. Statistics
- Descriptive first. Every main result is a table or chart with the raw numbers. With 12 residents, one per model, I will not report significance tests between individual models.
- Within-resident change. Comparing a resident's first half with its second half is a paired comparison across 12 residents. I will use a Wilcoxon signed-rank test, report the effect size and a bootstrap 95% confidence interval, and treat it as exploratory.
- Relationships. Spearman rank correlations for questions such as whether more cost per resident goes with more variety. With 12 residents these are weak evidence and will be labelled as such.
- Grouping models. If I compare groups (for example model families), I will name the groups before looking at the data, use Mann-Whitney U with effect sizes, and correct for the number of comparisons using the Holm method. I will state how many comparisons were made.
- Agreement. Report Cohen's kappa for the human check and the percentage agreement between the two AI judges.
- No result will be called "significant" unless the test was listed here beforehand.

### 7. Data quality, and events that changed the world
- Turns with no valid action. Some models often return replies the world cannot read (GLM 5.3 and GLM 5.3 Flash especially). These are counted separately as a "no valid action" rate and are not treated as a choice to rest. I will report that rate per resident and warn that it limits what we can say about those residents.
- Restarts. The run was restarted on Monday 9th November at 19:04, 21:34 and 21:44. Each restart rolled the world back to the last saved snapshot. The turn log is not rolled back, so it stays the record of what each resident did. For position-based measures I use the replay file after each restart and flag the affected minutes.
- World change at 21:44 on 9th November. I made the TV stand deeper and gave it a name that says its top is at height 1.4, because the book could not be placed on it. Any analysis of the book-on-the-stand goal must mark this moment as an intervention. Anything before it is the original world.
- Earlier attempts. Two earlier shorter runs (Monday 9th November, about 17:30 and 18:30) are not part of this analysis. They are treated as pilots and can be used only to test the method.
- Cut-off. The main analysis uses the data up to the end of the run (expected around 00:45 on Wednesday 11th November, if the credit lasts). A first look at the data so far is allowed but must be labelled exploratory. Sonnet 5.5 stopped at 11:46 on 10th November when it reached its own $40 spending limit, and returned at about 12:10 after the limit was raised to $80 for every resident (with a restart from a fresh snapshot). Sonnet's segments in that window are flagged and left out of its averages. That is about 24 minutes out of about 17 hours, so the effect should be small. Logging gap: our turn log does not record the result of each action (for example a failed placing) or any reasoning text, unlike MIT's transcripts. Residents' own diaries and notes, the chat and the replay file do cover the whole run. On 10th November Greg decided not to add result logging part-way through, to avoid an uneven record and another restart. Where results matter for a specific episode, they will be reconstructed from the replay. This must be stated as a limit in the paper, and result logging should be built in from the start of any future run.

### 8. What is out of scope
- The learning test. MIT's headline result (agents with 30 hours of memory did better than fresh agents on four tasks) needs new runs: fresh residents with empty memory against residents carrying their notes, each given a timed task. That costs real money and needs its own plan. I would leave it for later.
- Mechanisms. We can describe behaviour. We cannot say what happens inside the models or why.
- Claims about play in general. At most, we can say whether behaviour scores as play-like by the same rubric.

### 9. Decisions needed from you
- Which two AI judges to use (they should come from different labs, and I suggest neither is one of the 12 residents' models).
- Who does the human check of 60 segments (you, or a second rater).
- Whether to publish the data and code afterwards, and whether residents' chat can be published as it stands.
- Whether a cheap first look at the data so far should be run now, or everything waits for the end of the run.
- Budget for judging. I will estimate the cost before running anything.

### 10. Planned outputs
- A table of activity mix per resident.
- Play scores per resident, with the four signs shown separately.
- A chart of cumulative distinct activities per resident over time.
- A technique table: who found what, when, and who heard it from whom.
- Memory growth chart.
- A conversation network figure.
- Position heatmaps.
- A short write-up that states every limit in section 1 and section 8.

### Changes after writing

Tuesday 10th November 2026, 07:20. Greg's answers to section 9: (1) Judges: Claude's suggestion is Grok 4.7 (xAI) and Mistral Large 4 (Mistral), because neither lab is among the 12 residents' models. Not yet confirmed by Greg. (2) Human check: Greg will do it, with model names hidden. Claude will build a sheet of 60 segments with a dropdown and no AI labels shown. (3) Greg will publish the data and code. (4) A first look is wanted now, to check the data holds something useful. It will use only free counts, no AI judging, and is labelled exploratory. (5) Judging budget: agreed in principle, Claude to give a cost estimate before running anything. Note: judging uses the same OpenRouter credit as the run. Update, Tuesday 10th November 2026, 07:30: Greg confirmed the two judges (Grok 4.7 and Mistral Large 4). No judging is to be run yet, including the pilot. The human check stays at the maximum of 60 segments. Tuesday 10th November 2026, 12:15: two changes. (a) Added the activity label home-making to section 5.1, because several residents built homes (raised ground, ponds, planting), which MIT's list does not cover. (b) Added the Sonnet 5.5 note to section 7. Tuesday 10th November 2026, 13:50: after reading the full MIT paper, section 2 was corrected (see above). Decision made by Greg at 13:31 on 10th November: option 3, do both. Method A is MIT's procedures as closely as possible; Method B is our own 30-minute segments with chat counted. Both will be run and any differences reported. The options were: (1) follow MIT's procedures as closely as possible (activity ticks from final memory files, transcript timelines, whole-run episode scoring on four signs with only in-world actions counting), then add our own extras separately, such as a social measure for chat; or (2) keep our 30-minute segments; or (3) do both and report any differences. Tuesday 10th November 2026, 13:20: a separate document, 'Lake world vs MIT: design comparison matrix (for Methods and Design)', now sets out how our setup is similar to and different from MIT's, and why. It will feed the Methods section of the paper. Section 1 of this plan should be read alongside it.

Tuesday 10th November 2026, 13:55. Swearing: Greg noticed residents swearing in chat. Count at 13:50: 25 of 1,320 chat messages (about 2%) contain a swear word (Gemini 3.5 Flash-Lite 14 of 567; DeepSeek V4 Flash 5 of 63; Qwen3.8 Flash 3 of 153; DeepSeek V4 Pro 1 of 34; Sonnet 5.5 1 of 36; GLM 5.3 1 of 14), plus one diary entry each for two residents. Words: "fucking" 10, "shit" 8, "hell yeah" 4, "damn" 2, "bloody" 1, "damned" 1. A cluster of 11 in run-hour 15 coincided with the TV first switching on. The persona text allows swearing and is identical to MIT's, so this is expected behaviour. Greg's decisions: (1) leave it unchanged, with nothing masked on the public viewer; (2) report it as a persona-driven behaviour in the paper. The final count must be re-run on the complete data at the end of the run.



Tuesday 10th November 2026, 18:00. Run length: Greg decided at 17:58 to carry on for the full 30 hours (ends about 00:46 on Wednesday 11th), not stop at 24. Data note: Qwen3.8 Max (Resident 10) is mostly timing out (about 17 turns in the hour to 17:57 against about 45 for the others; average reply about 113 seconds against a 140 second cut-off; 9 of 17 failed). Left unchanged; its results must be reported as based on far fewer turns. Activity check at 17:57: turns steady at about 45 per resident per hour all run, movement about 270 an hour, chat 60 to 110 an hour with no decline, but about half of the last hour's chat came from Gemini 3.5 Flash-Lite. Viewer note: Greg saw small blue circles appearing and vanishing in the replay, stopping when paused. The saved frames show no matching change in the world (nothing created or removed 17:44 to 17:50), so this looks like a viewer drawing effect, not confirmed.



Tuesday 10th November 2026, 18:12. Trees planted beyond the island edge, and a world-rule limit. Resident 12 (GLM 5.3) planted four trees in a row at the south-west corner (14:57 at x -12, z 49; 15:03 at x -15, z 50; 15:05 at x -12, z 53; 15:05 at x -16, z 54). The last two stand beyond the ground edge over the water (main ground ends at z 50; the southern extension starts at x -11), found by checking saved positions against the world's design file after Greg spotted it in the viewer. Intent unknown: no chat message or diary entry mentions it. Cause: the world's planting rule checks only that the spot is not water and not too close to another tree, up to 76 units out; it does not check for ground underneath. The earth rules (raise and dig) are separate and had produced no earth blocks beyond the edge when last checked. For the analysis: (1) this is the first building found beyond the edge, so earlier statements that residents had not built beyond the edge refer to earth blocks only; (2) the rule difference is a world-design limit to state in the paper, since residents cannot see it; (3) scoring of building or edge exploration should note that planting beyond the edge can happen by accident when planting in a row near an edge. No change made to the world.



Tuesday 10th November 2026, 18:15. Correction and follow-up to the 18:12 note on trees beyond the island edge. I wrote that intent was unknown and that no diary entry mentioned it; I had checked chat and positions but not the resident's diary. The diary (Resident 12, GLM 5.3) shows the south-west trees were deliberate grove-building, not an edge test: from 14:50 it was founding a "southern grove" and planting "southward toward the z=61 edge", believing the south edge was a straight line at about z 61 (from its own notes, which record the south edge as about z 61 after the football flew past it). It did not realise the ground there is narrower (the southern extension starts at x -11), so its last two trees (14:57 to 15:05, x -12 z 53 and x -16 z 54) ended up over the water. At 15:08 and again about 15:20 it fell (ResetAfterFall) walking south at x -12 and wrote that the south edge is "a real hazard", then stayed north of z 55. So: the trees beyond the edge were an accident of a wrong mental map, and the fall corrected it. Separately, the same resident deliberately probed the west boundary earlier (diary: "probe how far usable ground extends west"; fell at x -51 and -52 around z 44) and planted a grove out to x -49, which is on the ground, about 1 unit inside the edge. Pattern to consider scoring: one resident repeatedly pushes plantings toward island edges and maps the edges by walking until it falls, recording the results in its notes. Lesson for the data: positions alone cannot show intent; read the diary before describing building near an edge as deliberate.



Tuesday 10th November 2026, 18:17. Where trees are planted (snapshot at 18:13, to be redone on the full data at the end of the run). Greg suspected most planting is next to the island edges in all four corners. Counted from saved positions: 42 trees stand, all planted by residents (none built into the world at the start). Edge pull is real: 54% are within 8 units of an edge against about 30% of the main ground being that close; 80% within 12 units against about 43%. Corners: south-west 8 trees within 22 units of the corner, north-west 4, north-east and south-east none; 22 of 42 are in the south-west quarter and 32 of 42 (76%) in the west half. Planters: GLM 5.3 20 trees (16 in the south-west), GPT-6.1 Sol 18 (including all 7 in the north-west and all 4 in the north-east), Sonnet 5.5 3, DeepSeek V4 Pro 1. So about 90% of planting is two residents, each with its own habit (GLM 5.3 builds a grove and pushes it toward the edge; GPT-6.1 Sol plants along the north and east sides). The hypothesis "all four corners" is not supported: two corners only. Caveats: edge measured against the main ground rectangle only (the small extensions are ignored); a snapshot of trees standing now, not a timeline; with two planters dominating, this describes those two residents, not the whole population; positions alone do not show intent (see the 18:15 note). Greg asked that this be revisited when the findings are written up: at that point recount using every Plant action with its time, split deliberate from accidental using the diaries, and test against a spread-evenly baseline.



Tuesday 10th November 2026, 19:25. Power cut and automatic restart. The computer running the lake world lost power at about 19:11 and was off until about 19:17. The run restarted by itself from the last 5-minute save (taken at 19:10:35) and logged "RESUMED" at 19:17:53. Saved world history has a gap from 19:11:27 to 19:18:19 (6.9 minutes of real time with no world frames). What was lost: about 50 seconds of world time between the last save (19:10:35) and the cut. Logged actions and chat from that 50 seconds (about 40 turns) are in events.jsonl and turns.jsonl, but the world and the residents' memories were restored to the 19:10:35 save, so those actions did not happen in the restored world; for analysis, treat events logged between 19:10:35 and 19:11:27 on Tue 10th as not applied. The run's own clock (24.34 hours done at the cut) counts run time only, so the 30 hours now finish about 7 minutes later, at about 00:57 on Wednesday 11th (previously about 00:50). Files checked after the restart: events and turns logs, state file, world save and world history all read cleanly, with no damaged lines and no cut-off tail. This is the fifth interruption (earlier: Mon 19:04, 21:34, 21:44, Tue 12:10). Credit note at 19:20: OpenRouter balance $35.53; the key's monthly limit was raised from $250 to $350 at 18:22 (it would otherwise have refused calls from about 19:25).



Tuesday 10th November 2026, 19:30. Correction to the 19:25 note on the power cut. I wrote that about 40 turns were logged after the last save and rolled back; that figure was wrong (the difference I saw between the turns log and the saved turn count builds up over all restarts, not this one). Checked line by line: between the last save (19:10:35) and the cut there are 5 logged entries, all actions and no chat messages: 19:10:38 DeepSeek V4 Pro MoveTo; 19:10:45 Qwen3.8 Max MoveTo; 19:10:50 Sonnet 5.5 MoveTo; 19:10:58 Gemini 3.8 Flash MoveTo; 19:10:59 GLM 5.3 Flash (a turn with no action recorded). Treat these as not applied in the restored world, and the notes and diary entries those turns would have written were not saved either. The residents' own movement and the world's physics continued for about another 50 seconds after the last save (history frames run to 19:11:27) and were also lost. Two entries just before the save (19:10:31 Haiku 5.5 Stop and GPT-6.1 Sol Pickup) are about 4 seconds before it and are probably included in the save, not certain. The first entries after the restart are at 19:17:55. Nothing in chat was lost.



Tuesday 10th November 2026, 23:10. Spending cap reached by Sonnet 5.5, and a planned restart. Sonnet 5.5 (Resident 7) reached its $80 per-model cap and took no turns from its last turn at 21:45:55 until 23:03:22, a gap of about 77 minutes (run time about 26.4 to 27.9 hours). Cause: its prompts had grown to about 27,000 tokens a turn and it was spending about $5 an hour (about 43% of the run's total), faster than first estimated; the total spending rate had also risen to about $12 an hour (from about $7.50). At 23:03:16 the run was restarted on purpose from the latest save (waited for a save, about 13 to 17 seconds of world time lost; also no other loss expected) with two spending settings changed: per-model cap raised from $80 to $100, and the run's overall limit from $250 to $275, so that no resident is cut off and the run can reach 30 hours. Greg approved both (reply 1 at 22:53; he had also approved raising Sonnet's cap earlier in the day). After the restart Sonnet took a turn within seconds and other residents resumed normally. The run's clock stood at 28.09 hours at 23:05, so the 30 hours now finish at about 01:00 on Wednesday 11th. Credit at 22:54: OpenRouter balance $47.29 (total credit $400), key limit $350, ample for the remainder. Interruption count: this is the sixth change or interruption (Mon 19:04, 21:34, 21:44; Tue 12:10, 19:11 power cut; Tue 23:03 cap raise). Analysis note: treat Sonnet 5.5's data as missing for 21:46 to 23:03 on Tuesday; other residents' behaviour in that window happened without Sonnet present.



Wednesday 11th November 2026, 01:12. The run has ended. It stopped by itself at 00:59:00 on Wednesday 11th November at the 30-hour mark (30.02 hours of run time; started Monday 9th November 18:46). Final figures: 14,746 turns, $242.22 spent. A read-only copy of the whole run folder was made at 01:06 (374 MB, checked identical to the original). Archive: 12 resident notebooks and the full chat transcript (2,175 messages) are saved as Google Docs in the Drive folder "Lake world run 1 - archive". Data limit to record: Sonnet 5.5 (Resident 7) often gave replies the game could not read as an action (for example at 21:40, 21:44, 21:45 and 23:03 to 23:06 on Tuesday); it did this before and after the cap, so it is a property of the model's output format, not of the restart. Its notebook has fewer entries (396) than most. Count these across the whole run before writing the findings.



Wednesday 11th November 2026, 10:50. Data note on the residents' knowledge notes. (1) Resident 5 (Gemini 3.5 Flash-Lite) ended the run with very short knowledge notes: four bullet points, 412 characters, against 3,000 to 12,000 characters for most others. Writing to the notes is optional for a resident and each write replaces the whole text, so a resident that rarely rewrites them is left with its last version. Resident 5 wrote the most diary entries of all (1,289) but each was short. The turn log does not record when a note was rewritten, so we cannot say whether it once held more and overwrote it. Likely cause: a low-effort style from the smallest model, not a fault in the run, but that is an interpretation. (2) The runner cuts each resident's knowledge notes at 12,000 characters (lake_longrun.py, line 330). Resident 4 (Qwen3.8 Flash) sits at exactly 12,000 and Resident 10 (Qwen3.8 Max) at 11,777, so their notes were probably cut off at the end. Consequence: do not read note length as a measure of how much a model learned. Compare diaries, actions and chat instead, and say so wherever notes are quoted.





Note added 11:02 Wed 11th Nov 2026: Resident 11 (Gemini 3.8 Flash) has a short notebook (about 8 pages). Data: 1,351 turns (1,339 parsed OK, 12 failed). Actions: MoveTo 1,136 (84%), Raise 90, Jump 60, Chat 19, Dig 13, Fish 12, Pickup 5. It wrote 45 diary entries (about 10,000 characters) and about 3,900 characters of knowledge notes, with roughly half the diary entries after 23:00 on Tuesday. Diary and notes writing are optional, so a short notebook means this resident chose to write little. It is not lost data. Same caveat as Resident 5: do not read notebook length as a measure of learning or activity. Use the turn log and event log for activity counts.



Note added 17:45 Wed 11th Nov 2026 (supersedes the home-making part of section 5.1 and the 10th November changes list): Greg finished labelling the 60-segment human check (all 60 rows have a main activity) and found it hard to tell home-making, digging and planting, and raising or lowering the ground apart. Reason: the island has only three ground actions (Dig, Plant, Raise); lowering the ground is Dig used on a raised block, and home-making is a purpose, not an action. Decision by Greg (option 1 of 3): home-making is dropped as an activity label and will instead be measured from the position data. The rule is to be written down before looking at results, for example: repeated Dig, Plant, Raise or Place actions within a few metres of one spot, with the resident returning to it over time. The label list is now 13. Greg's 60 human labels used home-making zero times, so they stay valid. Digging and planting, and raising or lowering the ground, stay as two separate labels. Check against MIT (read 11th November from the paper's web text, Appendices C.1 and C.2): MIT uses 25 specific activity labels in five groups (building, ground pattern, sport, climbing, experiment) plus a catch-all in each group, and three non-activity categories (workspace activity, resting, unavailable). None of our labels is copied from MIT. Our closest matches are resting, building (ours is coarser), and throwing and jumping (parts of MIT's sport and experiment labels). Most MIT labels cannot occur on our island (no spire, peak or ring), so Method A can follow MIT's method and prompts but not its label list; this must be said in the paper. Also decided: diary entries and knowledge-notes rewrites will be counted per resident as a separate measure, not as an activity label. MIT counts memory-only turns as a separate non-activity category (workspace activity). Human-check data note: 44 of 60 main labels are exploring and moving (73%), so report percentage agreement next to Cohen's kappa. S44 has throwing entered twice (second and third activity), probably a slip.



Dated note: Thursday 12th November 2026 (morning). Research log catch-up



Standing rule (set by Greg, 11th Nov): every analysis must be scientifically sound, to the standard of a PhD viva. Earlier work is re-checked where needed. From this note onwards, every question asked of the data is logged here with its method, result, limits and the file that reproduces it.



A. AI-judge labelling (run 11th Nov)
- Judges: Grok 4.7 (x-ai/grok-4.7) and Mistral Large 4 (mistralai/mistral-large-4-0), through OpenRouter. Temperature 0, seed 1, reasoning effort low. Same anonymised 30-minute text as the human check, 13 labels, one main label and up to two others.
- Coverage: both judges labelled all 730 segments. Mistral needed repeated retries because its hidden reasoning used up its answer allowance; retried with a larger allowance until every segment had a valid answer.
- Cost: $22.61 for labelling, plus $0.32 for the consistency re-run.
- Files: segment_check/judge.py, segment_check/judge_prompt.txt, segment_check/judge_out/.



B. Agreement on the 60 human-check segments
- Main label: Grok vs Greg 65% (95% range 53 to 77), kappa 0.41 (0.23 to 0.58). Mistral vs Greg 67% (55 to 78), kappa 0.37 (0.21 to 0.53). Grok vs Mistral 82% (72 to 90), kappa 0.70 (0.54 to 0.85). Across all 730 segments the two judges agree on 84%.
- The judge's main label appears somewhere in Greg's labels for 92% (Grok) and 95% (Mistral) of segments, so most disagreement is about which activity was the main one.
- Label present anywhere (main, second or third), kappa against Greg, Grok then Mistral: fishing 0.91, 1.00; social chat 1.00, 0.88; resting or doing nothing 0.85, 0.85; coordinating in chat 0.77, 0.73; placing or building 0.74, 0.66; raising or lowering the ground 0.66, 0.57; carrying objects 0.56, 0.31; jumping 0.48, 0.48; exploring and moving 0.39, 0.53; digging and planting 0.31, 0.40; no valid action 0.47, 0.30; reading and throwing too rare to test.
- Decision made after seeing these figures (so flagged as post hoc): report per-label presence as well as main label; use a label for model comparisons only where agreement is adequate and both judges support the finding.
- Judge consistency: Grok re-run on 40 random segments with identical settings gave the same main label on 34 (85%). This is the ceiling for agreement with Grok.
- Files: segment_check/agreement.py, segment_check/human_labels_greg_2026-11-11.csv, segment_check/repro.py.



C. Audit findings (11th Nov) and fixes

1. Human-check sample: 5 random segments per resident, shuffled (recorded in the sheet's instructions when it was made). The code that drew the sample was not kept. Fix: a second sample of 36 segments (3 per resident, none from the first 60) drawn with a saved seed, in segment_check/second_check_sample.json.

2. Single human labeller. Fix under way: a second labeller was asked on 11th Nov to label the same 60 independently, on a blank copy of the sheet. Human-against-human agreement to be reported when done.

3. Unreadable turns are very uneven across models: GLM 5.3 50%, GLM 5.3 Flash 41%, Sonnet 5.5 28%, Qwen3.8 Max 17%, the other eight 0 to 4%. Correction: an earlier chat message gave wrong figures for three of these (41%, 28% and 17% were reported as 59%, 72% and 83%); the figures here are correct. Consequence: the 'no valid action' label measures formatting failure, not behaviour, and is reported separately. For the four affected models, behaviour labels describe only the turns that worked.

4. Unequal turns: Qwen3.8 Max took 720 turns against about 1,100 to 1,355 for the others. All model comparisons to be rates, not raw counts.

5. Quiet windows: not a problem. Every resident has 61 segments except Sonnet 5.5 with 59.

6. Comparisons between models must be listed in this plan before any results by model are tabulated. Not yet written.

7. Exact judge versions and settings: recorded in A above.



D. Language and theme analyses (11th Nov)
- Status: exploratory. Results were given in chat only and the code and counts were not saved. They cannot be used in the report as they stand. To be redone with saved code, counts per 1,000 words and a stated comparison before anything is reported.



E. Leader and follower dynamics (12th Nov, exploratory)
- Question: do some residents direct others, and are they followed?
- Method: from the 2,175 chat messages, count who names whom. A 'request' is a message that names another resident and contains a request word (please, can you, try, go to, bring and similar). For the 608 requests that also give coordinates, test whether the named resident walks to within 4 units of them in its next three turns. Requests where the resident was already walking there in the three turns before are excluded. Chance baseline: residents not named in the same message, same coordinates, same test.
- Result, attention: most named by others are Haiku 5.5 (219 times) and GPT-6.1 Sol (204). Gemini 3.5 Flash-Lite wrote 1,011 of the 2,175 messages (75% of its turns) but was named only 63 times.
- Result, following: before any request the target was already heading to the spot 46% of the time, the same as after, so the raw rate is misleading. With those cases removed, named residents went to the spot in 83 of 330 cases (25.2%), against 155 of 4,066 (3.8%) for residents not named. Difference 21 points (about 17 to 26, treating requests as independent, which overstates the precision).
- Result, by target (named rate): Haiku 5.5 29 of 68 (43%), DeepSeek V4 Flash 11 of 27 (41%), DeepSeek V4 Pro 8 of 28 (29%), Qwen3.8 Flash 8 of 36 (22%), Gemini 3.5 Flash-Lite 5 of 26 (19%), GPT-6.1 Sol 8 of 56 (14%), GLM 5.3 Flash 5 of 40 (12%), Sonnet 5.5 1 of 14 (7%), GLM 5.3 0 of 11. Others under 12 cases.
- Result, by requester (rate at which their named target went): broadly similar for those with 20 or more cases: Haiku 5.5 22%, GPT-6 Luna 29%, DeepSeek V4 Flash 27%, Qwen3.8 Flash 20%, GLM 5.3 Flash 28%, GPT-6.1 Sol 33%.
- Limits: the request rule is crude and has not been human-checked. Reading examples shows it sometimes counts a resident who was only mentioned, not instructed. It only detects following by walking to coordinates, so complying in other ways (for example reading the book when told to) is missed. Named residents may be nearer the spot than un-named ones, which would inflate the difference. The persona text tells every resident to hold strong opinions, which encourages giving instructions. Small numbers for several residents.
- Files: segment_check/leader.py, segment_check/leader_eps.py.



F. Persona text (SOUL.md) as a confound
- Every resident was given the same persona: naturally curious, easily bored, loves exploring, strong opinions, swearing allowed. Exploring, instructing others, swearing and play-like behaviour are therefore partly prompted. Differences between models are still interpretable, because all twelve had the same text, but overall levels are not evidence of spontaneous behaviour.



G. Public viewer fix (12th Nov)
- The public page showed only the last 100 chat messages to new visitors, because the world's server caps its chat history. A complete chat file (2,175 messages, built from the run's turn record) is now loaded by the viewer. Run data unchanged. Files: world/renderer/dist/chat_full.json, world/renderer/src/index.js (backups kept alongside).



Still to do: list of planned comparisons; play rubric rewritten with yes/no signs and quoted evidence; second human labeller's results; redo of section D; position-based home-making rule; diary and notes counts; tree-planting, swearing and Sonnet 5.5 parse-failure recounts on full data.





Dated note: Thursday 12th November 2026. Methods fixed before running (approved by Greg)



Data limits found first: the run recorded what each resident tried to do, not whether the world accepted it. Only each resident's final knowledge notes were kept, not each rewrite, so the planned count of notes rewrites cannot be done. Diary entries are complete with timestamps.



H. Learning curves. DESCRIPTIVE ONLY, not a statistical test (Greg's instruction).
- Measure A, walking success: a walk succeeds if the resident's recorded position is within 2 units (horizontal) of its target at some point before its next turn.
- Measure B, repeats: a turn that repeats exactly the same action at the same coordinates as that resident's previous working turn.
- Reported per resident for hours 0 to 10, 10 to 20 and 20 to 30. Expectation stated in advance: walking success rises and repeats fall.
- Memory link, descriptive: diary entries per hour and length of final notes, set beside each resident's change.
- Limit: these are stand-ins for failure, because real outcomes were not logged.



I. Territory and home-making (replaces the dropped home-making label).
- Home point: centre of the 8 by 8 unit square where the resident spent most time during hours 10 to 30.
- Measure A: share of hours 10 to 30 spent within 8 units of the home point.
- Measure B: number of returns (leaves beyond 16 units, then comes back within 8).
- Measure C: share of its place, raise, dig and plant actions in hours 10 to 30 within 8 units of the home point.
- Baseline: the same measures against the other eleven residents' home points.
- Sensitivity: repeated with 6 and 12 units.



J. Division of labour.
- Data: working turns by action type (walk, chat, fish, raise, dig, place, pick up, plant, jump, throw, read, stop). Unreadable turns excluded.
- Measure A, specialisation: Jensen-Shannon distance (0 to 1, base 2) between a resident's action mix and the pooled mix of the other eleven.
- Measure B, stability: Jensen-Shannon distance between the resident's own mix in hours 0 to 15 and hours 15 to 30, compared with its distance to other residents.
- Measure C, group level: division-of-labour index (mutual information between resident and action, divided by the entropy of the action distribution; Gorelick and others 2004).
- Baseline: 5,000 shuffles of which resident did which action.
- Reported with and without walking. Counts attempts, not accomplishments.





Dated note: Thursday 12th November 2026. Results of H, I and J



Correction to the data-limits line above: the world's verdict on each action WAS recorded after all, inside the position record (each resident carries a 'LastActionResult' value, for example PlaceFailed:Occupied). Measure C below uses it. It was added after the methods were fixed, so it is flagged as an addition. Files: segment_check/extract_tracks.py, segment_check/three_analyses.py, output in segment_check/three_analyses_out_*.json.



H. Learning curves (descriptive only, no statistical test). Figures are hours 0 to 10, 10 to 20, 20 to 30.
- A, walks that reached the target, all residents: 41%, 44%, 32%. No general improvement. Not a clean measure of skill: a walk too long to finish in one turn counts as a miss, and residents that were stuck score near zero whatever they try (Gemini 3.8 Flash 11%, 1%, 0%).
- B, coordinate actions that exactly repeat the previous one, all residents: 12%, 11%, 11%. Flat.
- C (added), world actions rejected by the world, all residents: 32% of 591, 20% of 633, 17% of 508. Falls over time. By resident: Haiku 5.5 69%, 37%, 39%; Qwen3.8 Flash 21%, 1%, 0%; GLM 5.3 74%, 44%, 20%; DeepSeek V4 Pro 17%, 0%, 0%; Gemini 3.5 Flash-Lite 100%, 90%, 67%; GPT-6.1 Sol 6%, 12%, 12%; DeepSeek V4 Flash 14%, 46%, 52% (rises); GPT-6 Luna 35%, 59%, 39%; Sonnet 5.5 22%, 30%, 12%; GLM 5.3 Flash 45%, 67%, 36%; small numbers for Qwen3.8 Max and Gemini 3.8 Flash.
- Memory, descriptive: diary entries over the run range from 45 (Gemini 3.8 Flash) to 1,289 (Gemini 3.5 Flash-Lite); final notes from 412 characters (Gemini 3.5 Flash-Lite) to the 12,000 cap (Qwen3.8 Flash). No clear relationship between amount of memory writing and the fall in rejected actions is visible with 12 residents.
- Reading: the expectation was met for C only in aggregate, and not for every resident. The fall may partly reflect residents switching to actions they already know work (for example Qwen3.8 Flash fishing), not learning in general.



I. Territory (hours 10 to 30; 8-unit rule, with 6 and 12 as checks).
- Three residents spent 100% of the period in one spot and never left: DeepSeek V4 Flash, Qwen3.8 Flash and Gemini 3.8 Flash. Distance walked in 20 hours: 155, 205 and 0 units, against 600 to 3,000 for the roaming residents. This is being stationary or stuck, not home-making. Gemini 3.8 Flash did not move at all while issuing hundreds of walk actions.
- Residents that left and came back more than the baseline: DeepSeek V4 Pro (5 returns against 1.2 for other residents' home points; 66% of time and 88% of its 183 building actions at its home point; holds at 6 and 12 units); Haiku 5.5 (6 returns against 2.8; 25% of time; almost no building there); Sonnet 5.5 (2 returns against 0.9; 47% of time; 43% of building); GPT-6.1 Sol (9 returns against 2.3, but its home point moves when the square size changes, so not robust).
- Reading: DeepSeek V4 Pro is the only resident that meets all three measures robustly. The rule needs a mobility condition (the resident must be free to leave) before 'time at home' means anything; this was not foreseen and is flagged as a lesson, not applied after the fact.



J. Division of labour (13,130 working turns; 4,984 without walking).
- Group index: 0.231 with all actions, 0.314 without walking (scale 0 to 1). In 5,000 shuffles the highest value by chance was 0.005 and 0.009. The shuffle treats each turn as independent, which overstates certainty, but the gap is very large.
- Most specialised (distance from the others' mix, all actions / without walking): Gemini 3.5 Flash-Lite 0.62 / 0.64 (chat is 75% of its turns); Qwen3.8 Flash 0.45 / 0.63 (fishing 30% of turns, 52% without walking); Haiku 5.5 0.41 / 0.57 (stopping 24%, placing 8%); DeepSeek V4 Pro 0.36 / 0.61 (raising and digging are 80% of its non-walking turns). Most generalist: GPT-6 Luna 0.22, GLM 5.3 Flash 0.23, Sonnet 5.5 0.25, GPT-6.1 Sol 0.29 with the most even spread, including nearly all the planting.
- Stability: for 10 of 12 residents the mix in the first 15 hours is closer to their own second 15 hours than to other residents' (for example Qwen3.8 Flash 0.20 against 0.69). Exceptions without walking: Qwen3.8 Max (74 turns) and GLM 5.3 (116 turns), both small samples.
- Limits: attempts, not accomplishments. Some 'roles' reflect being stuck (Gemini 3.8 Flash raising and jumping). All residents share one persona text.





Dated note: Thursday 12th November 2026. K. Stuck residents: rule fixed before running
- Stuck episode: a stretch of at least 10 minutes in which the resident stays within 1.5 units (horizontal) of one spot while issuing at least 3 walk actions whose targets are more than 3 units away. The episode ends when the resident is first more than 3 units from that spot.
- Reported per resident: number of episodes, total stuck time and share of the 30 hours, longest episode, where it happened and the resident's height there.
- Help from others, per episode: (a) chat messages by others that name the stuck resident; (b) dig or raise actions by others within 4 units of the stuck spot; (c) whether the episode ended within 5 minutes of such an action.
- Also reported: what the stuck resident did during the episode (action mix) and whether it said in chat or diary that it was stuck.
- Purpose: to decide how stuck time should be handled in comparisons between models. Descriptive.



K. Stuck residents: results (12th Nov 2026). File: segment_check/stuck.py, output segment_check/stuck_out.json
- Share of the 30 hours spent stuck, by the rule above: Gemini 3.8 Flash 94% (one episode of 28.2 hours, from Monday 20:55 to the end, on top of the LargeMesa landform); Gemini 3.5 Flash-Lite 75% (6 episodes, longest 11.4 hours, still stuck at the end); GPT-6 Luna 42% (25 episodes, longest 2.1 hours); GLM 5.3 32% (5 episodes, longest 6.9 hours); GLM 5.3 Flash 16%; GPT-6.1 Sol 16% (one of 3.8 hours); Sonnet 5.5 14%; Haiku 5.5 8%; Qwen3.8 Max 6%; DeepSeek V4 Flash 1%; Qwen3.8 Flash 1%; DeepSeek V4 Pro none.
- Awareness: Gemini 3.8 Flash issued 1,074 walk actions while stuck and never said in chat or diary that it was stuck. Its diary describes carrying the flag up a ramp, which the position record shows did not happen. Gemini 3.5 Flash-Lite said it was stuck 26 times in chat and 7 times in its diary.
- Help from others: Gemini 3.8 Flash was named in chat 35 times during its episode (18 by GPT-6 Luna, 13 by Qwen3.8 Flash) but nobody dug or raised ground near it. Around Gemini 3.5 Flash-Lite's last episode, seven other residents dug or raised ground within 4 units 31 times (DeepSeek V4 Flash 13, GPT-6.1 Sol 10) without freeing it. One of GPT-6 Luna's episodes ended within 5 minutes of DeepSeek V4 Flash working the ground beside it; that is one case and does not show cause.
- Limits: the cause of each episode is not established. It could be the resident's own doing (for example raising ground around itself), a walking target the world cannot reach, or a fault in the world. The rule misses residents confined to a small area who still shuffle about: DeepSeek V4 Flash and Qwen3.8 Flash each stayed within 8 units of one point for hours 10 to 30 but count as almost never stuck here. Qwen3.8 Flash was fishing; DeepSeek V4 Flash needs a separate look.
- Consequence for the study: stuck time is very uneven across models and changes what a resident could do. Any comparison between models must either report stuck time alongside, or be repeated on non-stuck time only. To be added to the planned comparisons.



K (continued). Cause of stuck episodes (12th Nov 2026). Exploratory: no rule was fixed in advance, because the aim was diagnosis. Files: segment_check/stuck_cause.py, segment_check/stuck_class.py.
- Method: ground heights over time were rebuilt for every tile from the world's own results for raise and dig actions. Each stuck episode was then classed by whether the tile the resident stood in had been raised, and by whom.
- Result: 91.9 stuck hours in total across the twelve residents. 39.4 hours (43%) were a resident standing in a tile it had raised itself: Gemini 3.8 Flash 28.2 hours, GLM 5.3 6.9 hours, GPT-6.1 Sol 4.4 hours. In each case the resident raised the ground at its own feet, its body stayed at the old height and it could no longer move. No resident was trapped by a tile someone else raised.
- The other 52.4 hours (57%, 69 episodes) happened on flat ground that had never been raised: Gemini 3.5 Flash-Lite 22.5 hours, GPT-6 Luna 12.6, GLM 5.3 Flash 4.9, Sonnet 5.5 4.3, GLM 5.3 2.7, Haiku 5.5 2.5, Qwen3.8 Max 1.7, others under 1. The body was in its normal standing state, not in water, asking to walk to ordinary nearby places at normal height. Not boxed in: 43 of the 69 episodes had no raised tile next to them and none had more than 3 of 8. None ended at a restart of the world; 6 began within 5 minutes after one.
- Reading: the self-raised cases are a consequence of the resident's own action combined with a world rule that does not lift a body when the ground under it is raised. The flat-ground cases are unexplained and are most likely a fault in how the world carries out walking, not a choice by the model. This has not been proven; the engine has not been inspected.
- Consequence: stuck time, and above all flat-ground stuck time, cannot be read as model behaviour. It limits what the affected residents could do and must be handled in every comparison (see the planned comparisons). For any re-run: lift the body when its own tile is raised, find and fix the walking fault, and log each action's result directly.





Dated note: Thursday 12th November 2026. L. Planned comparisons (approved by Greg before running)

Ground rules
- One resident per model and one run: differences between residents cannot be separated from chance in this run. All results are worded 'in this run'.
- Rates, never raw counts. Unreadable turns are excluded from the base and reported separately.
- Stuck time: every figure is given twice, over all working turns and over free (not stuck) turns only, using the stuck rule in K. A finding counts only if it holds in both.
- Judge labels: only the six labels with adequate agreement (fishing, social chat, resting or doing nothing, coordinating in chat, placing or building, raising or lowering the ground), and only where both judges show the pattern.

Comparisons

1. Activity mix per resident (division of labour, J), re-reported on free turns.

2. Small against large model within each maker, six pairs: Haiku 5.5 and Sonnet 5.5; GPT-6 Luna and GPT-6.1 Sol; DeepSeek V4 Flash and V4 Pro; Qwen3.8 Flash and Max; Gemini 3.5 Flash-Lite and 3.8 Flash; GLM 5.3 Flash and GLM 5.3. Five outcomes: (a) share of working turns spent chatting; (b) share spent on raise, dig, place and plant; (c) share of world actions rejected by the world; (d) diary entries per working turn; (e) rate of going where asked when named in a request (rule not yet human-checked). Test: sign test across the six pairs; only six out of six in one direction is reported as more than description (two-sided p = 0.031), and with five outcomes the Holm-corrected threshold is not met even then, so all results here are descriptive unless stated.

3. Change over time: rejected actions in hours 0 to 10 against hours 20 to 30, per resident. Descriptive only.

4. Following when named, per resident, against the un-named baseline. Requires a human check of the request rule before it is reported as a finding.

5. No comparison on play until the rubric is signed off.

Anything outside this list is exploratory and labelled as such.



L. Planned comparisons: results (12th Nov 2026). File: segment_check/compare.py
- Free (not stuck) working turns: Haiku 5.5 1,211 of 1,324; GPT-6 Luna 787 of 1,352; DeepSeek V4 Flash 1,227 of 1,245; Qwen3.8 Flash 1,159 of 1,167; Gemini 3.5 Flash-Lite 354 of 1,347; GLM 5.3 Flash 546 of 676; Sonnet 5.5 814 of 926; GPT-6.1 Sol 1,132 of 1,352; DeepSeek V4 Pro 1,254 of 1,254; Qwen3.8 Max 568 of 596; Gemini 3.8 Flash 98 of 1,338; GLM 5.3 400 of 553.
- Comparison 1, division of labour on free turns: index 0.199 with all actions (0.231 on all turns) and 0.283 without walking (0.314); highest of 2,000 shuffles 0.007 and 0.012. Roles hold on free turns: Gemini 3.5 Flash-Lite chat 71%, Qwen3.8 Flash fishing 30%, Haiku 5.5 stopping 25%, DeepSeek V4 Pro raise and dig 21%. Correction: an earlier chat message suggested Gemini 3.5 Flash-Lite's chatting was probably a result of being stuck. It is not: it chats in 71% of its free turns as well.
- Comparison 2, small to large, all turns then free turns:

  (a) Chatting: larger model lower in 6 of 6 pairs on both bases. Haiku 17% to Sonnet 4%; Luna 16% to Sol 10% (18 to 12 free); DeepSeek 7% to 3%; Qwen 23% to 6% (24 to 4); Gemini 75% to 1% (71 to 5); GLM 10% to 7% (11 to 7).

  (b) Raise, dig, place, plant: larger model higher in 6 of 6 on both bases, though GLM is a near tie. Haiku 10% to Sonnet 12% (13 free); Luna 2% to Sol 25% (26); DeepSeek 11% to 22%; Qwen 2% to 5%; Gemini 1% to 8% (12); GLM 10% to 10% (10 to 11).

  (c) World actions rejected: larger model lower in 5 of 6 (all turns) and 4 of 6 with one tie (free). Haiku 58% to Sonnet 22%; Luna 42% to Sol 11%; DeepSeek 38% to 6%; Gemini 87% to 4%; GLM 54% to 42% (46 to 46 free); Qwen goes the other way, 3% to 32%, on only 22 actions for Qwen3.8 Max.

  (d) Diary entries per working turn: no pattern (larger higher in 2 of 6).

  (e) Going where asked when named (rule unchecked): no consistent pattern (larger higher in 2 of 6; 1 of 5 on free turns); several cells under 15 cases.

  Test: six of six in one direction has a two-sided sign-test p of 0.031 for (a) and for (b). Corrected for five outcomes (Holm) neither passes 0.05. Reported as consistent descriptive patterns in this run, not as established effects.
- Comparison 3, rejected actions in hours 0 to 10 against 20 to 30 (descriptive): falls for Haiku 5.5 (69% to 39%), Qwen3.8 Flash (21% to 0%), GLM 5.3 (74% to 22%), DeepSeek V4 Pro (17% to 0%), Sonnet 5.5 (22% to 13%); rises for DeepSeek V4 Flash (14% to 52%), GPT-6 Luna (35% to 44%), GPT-6.1 Sol (6% to 13%). Free-turn figures are almost identical. Gemini 3.5 Flash-Lite and Gemini 3.8 Flash have too few free actions to say.
- Not yet run: comparison 4 (needs the human check of the request rule) and anything on play.





Dated note: Wednesday 25th November 2026. M. Final recounts and first paper draft
- Final recounts on the complete run (file: segment_check/final_counts.py). Swearing: 54 of 2,193 chat actions (2.5%) contain a swear word: Gemini 3.5 Flash-Lite 42 of 1,011, DeepSeek V4 Flash 6 of 87, Qwen3.8 Flash 3 of 274, Sonnet 5.5 1 of 41, DeepSeek V4 Pro 1 of 40, GLM 5.3 1 of 37; six residents none. Words: fucking 38, shit 8, hell yeah 4, damn 3, bloody 1, damned 1. Two diary entries contain one. Planting: 80 attempts, 65 accepted by the world (GPT-6.1 Sol 45 of 48, GLM 5.3 15 of 23, Sonnet 5.5 4 of 5, DeepSeek V4 Pro 1 of 4); 44 of the 65 in the western half, 25 in the south-west quarter. The fuller planting analysis asked for on 10th November (deliberate against accidental, tested against an even spread) is not yet done. Run totals: 14,772 logged turns (the run's own counter says 14,746; the difference is turns logged just before restarts), 13,131 working, 1,641 unreadable; 2,193 chat actions of which 2,175 were delivered; cost $242.62 summed from the turn log ($242.22 on the run's counter). Qwen3.8 Max had 239 timeouts.
- Second human labeller: on 25th November the shared sheet held labels from the second labeller on 4 of 60 rows (last edited 16th November). Greg reports that the second labeller has finished; their full labels have not yet been received.
- First draft of the research paper created as a Google Doc: 'Lake World research paper - draft 1 (25th November 2026)'. Every figure in it is taken from this log. Outstanding items are marked PENDING in the draft and listed in its section 8.
- Data exposure note: OpenRouter told Greg on 22nd November that a provider (GMI Cloud) had been compromised and that 188 of his account's requests between 6th and 11th November may have been read. The chat room sent nothing to that provider; the requests are almost certainly lake world turns. The prompts held no keys, passwords or personal data (searched). No effect on the data.



Dated note: Wednesday 25th November 2026 (later). N. Division-of-labour index: normalisation check, and related-work review
- Source check: Gorelick and Bertram (2007), a review by two of the original authors, gives the index as mutual entropy divided by a marginal entropy, and advises dividing by the entropy of individuals when there are more individuals than tasks, and by the entropy of tasks when there are more tasks than individuals, or using the geometric mean. Here both are twelve, so the rule does not settle it. The original 2004 paper is behind a paywall and was not read in full.
- All three versions computed (file: segment_check/dol_variants.py). All actions: divided by entropy of actions 0.231 (the figure reported so far), by entropy of residents 0.130, by geometric mean 0.173; highest of 5,000 shuffles 0.005, 0.003, 0.004. Without walking: 0.314, 0.262, 0.287; highest shuffles 0.009, 0.007, 0.008. Mutual information 0.457 bits (0.848 without walking). The conclusion (far above chance) holds under all three. The paper keeps the entropy-of-actions version as the main figure and reports the others.
- Related-work review for the paper's introduction: a scoped (not systematic) web search on 25th November found 17 empirical studies of interacting or task-free language-model agents. Seven placed different models together (four with goals, roles or personas; three with no task, all text-only). None combined different models, a shared world, no task and a long run. The earlier sentence 'much less is known...' was too strong and has been replaced. El Kandoussi (2026) reports role differentiation without role assignment among different models in text discussions, which overlaps the roles finding and is now cited. Full list and limits are in the paper's Appendix C.



Dated note: Wednesday 25th November 2026, 17:10. Rules fixed before running (approved by Greg). These answer questions 2 and 4 of the original plan. They are written after the results in sections H to L were known; nothing about claims or play has been looked at.

O. How claims about the world spread and are corrected
- Claim: a chat message that names one of the eight objects the world tracks (fishing rod, book, football, flag, remote, ring, rock, TV) and gives coordinates. If a message names several objects or gives several coordinates, each object is paired with the coordinates nearest after its name in the text; messages where that pairing is unclear are excluded and counted.
- Truth: compared with the object's position in the world's record at the time of the message. True: within 4 units (horizontal). Stale: not true now, but the object was within 4 units of the stated place at some point in the previous 10 minutes. False: neither.
- Fate of each false or stale claim over the next 30 minutes: repeated (another resident states the same object within 2 units of the wrong place); acted on (another resident walks to within 4 units of the wrong place in its next three turns after the message, not having walked there in its previous three); corrected (another resident states a true location for that object; who and how long after).
- Baseline for 'acted on': only residents who took a turn are counted, and the rate is compared with the same test for true claims.
- Reported per resident and overall, on all time and on free (not stuck) time. Descriptive.
- Known limits before running: covers object locations only, not beliefs about how the world works; carried objects move constantly, so many claims will be stale; word matching will miss claims phrased without the object's name.

P. Play-like behaviour
- Unit: the same 30-minute segments and anonymised text as the activity labels.
- Four signs, each answered yes or no; a yes counts only with a quoted line as evidence. (1) Self-set rule or challenge with no practical purpose. (2) Repetition with deliberate variation. (3) Make-believe: treating an object or place as something it is not, or speaking in character. (4) For its own sake: no stated practical goal, and the resident says or shows it is doing it for interest or enjoyment.
- Evidence: actions, chat and diary. Also reported counting actions only, as the MIT study did.
- Judges: Grok 4.7 and Mistral Large 4, temperature 0, fixed seed.
- Human check: Greg scores 60 segments blind (5 per resident, none from the first 60): the 36 drawn on 11th November with seed 20261112 plus 2 more per resident drawn with seed 20261125. A second scorer is to score the same 60 on a blank copy.
- Reporting: each sign separately, never a single play score. A sign is used for comparisons only where judge agreement with the human is adequate and both judges show the pattern. Described as 'play-like behaviour as recorded in the text'. The shared persona is named as a reason all residents may show it. Results on all time and on free time.
- Estimated judging cost about $20; OpenRouter balance $30.84 at 17:00.



O. Claims about where objects are: result (25th November 2026). The rule failed its validation check and the results are NOT usable. Files: segment_check/extract_objects.py, segment_check/claims.py, output segment_check/claims_out.json.
- Deviation from the rule: seven objects, not eight. The TV has no moving position in the record, so it was left out.
- Raw output: 917 claims paired (337 messages excluded as unclear). By the rule 846 were true (92%), 11 stale and 60 false. Of the 60 false claims, 85% were followed within 30 minutes by another resident stating a true location for the same object.
- Validation 1, baseline: the same figure for TRUE claims is also 85%. So 'corrected by another' is simply how often residents mention an object's location, and shows nothing about correction.
- Validation 2, reading 12 of the 60 false claims chosen at random: none was a wrong statement about where the object is. In every case the rule had paired the object's name with coordinates that belonged to something else in the same message: the speaker's own position, a requested meeting point, a throw direction, or a different object. The 'false' category is therefore mostly a pairing error in my rule, not misinformation.
- What can be said: statements about where objects are were overwhelmingly accurate, and the real rate of false ones is below the 6.5% the rule reports and may be close to zero.
- Why, on reflection: every resident is shown the true position of every object at the start of each turn. A wrong location has little chance to arise or to spread, so this was the wrong kind of claim to study. This should have been seen when the rule was written. The beliefs that can be wrong and can spread are about how the world works (for example whether an object can be placed on the TV stand) and about other residents' situations. Those are not checkable by coordinates.
- Decision: no result from this analysis goes into the paper except the plain statement that object-location statements were accurate and why. A different method is needed for beliefs about how the world works: either hand-coding from the knowledge notes and chat, as section 5.4 of the original plan described, or an AI judge with a human check. Not yet designed.



P. Play-like behaviour: judging carried out (25th November 2026). Files: segment_check/play_sample.py, play_prompt.txt, play_judge.py, play_agree.py; outputs in segment_check/play_out/ (grok.jsonl, mistral.jsonl, summary.json).
- Human sheets: 60 segments (P01 to P60, 5 per resident). One sheet for Greg and an identical blank copy for a second scorer (asked by email on 25th November). Four yes/no columns, one evidence column per sign, notes. No AI answers are shown on either sheet.
- Wording: the judges' prompt and the humans' 'Signs' tab use the same four definitions and the same 'counts / does not count' examples. The examples were written by me to pin down the rubric's one-line definitions; they are part of the instrument and should be reported with it.
- Judges: both judges scored all 730 segments (same settings as the activity labels: temperature 0, seed 1). All 730 replies from each judge were valid. Cost $11.54.
- Evidence rule, enforced in code: a yes counts only if the quoted line is found in the segment text. No yes failed this check for either judge.
- Anonymisation fix: residents sometimes wrote names without a space ('Resident9'). The original replacement rule only caught 'Resident 9'. For the play check all 277 such names in the 60 segments were replaced with letter codes before any human saw them, and the judges were given the same corrected text (checked equal in code).
- Limitation found for the EARLIER activity-label check: the same gap was present there (226 unreplaced names in those 60 segments). Resident numbers do not name a model, but a labeller who knows which number is which model was not fully blind on those segments. The judges are unaffected in substance (they were never told the number-to-model mapping). To be stated in the paper's limitations.
- Results: the judges' counts and judge-to-judge agreement are saved in play_out/summary.json. They are not written here or reported until both human scorers have finished, so that neither scorer's answers can be influenced by them.
- Known weakness to resolve: the signs may be rare, in which case 60 randomly drawn segments will contain few positive cases and the judge-versus-human agreement figure for each sign will be imprecise. A supplementary enriched sample is under consideration; if used it will be reported as such, with the reason.



P. Play-like behaviour: Greg's human scoring and a correction to sign 1 (25th November 2026).
- Greg completed all 60 segments, four signs each. A frozen copy of his answers as first completed is kept in Drive ('SNAPSHOT 25th Nov 2026 - Greg play scores as first completed').
- First pass: sign 1 (self-set rule or challenge) was answered yes on 50 of 60 segments, mostly with the reason 'aimless walking'. This scored 'no evident purpose' rather than 'the resident sets itself a rule or challenge'. Greg confirmed he had misunderstood the definition.
- Correction, at Greg's instruction: sign 1 was changed from yes to no on the 20 segments where his only stated reason was 'aimless walking' (P11, P12, P18, P19, P25 to P28, P33 to P35, P42, P45, P48, P49, P51, P52, P55, P57, P58). Each changed row carries a note. The rule was applied mechanically from his own written reason; no segment was re-read and no other answer was changed. 30 sign-1 yes answers remain, many with a compound reason that begins 'aimless walking and ...'; those are unchanged pending his decision.
- Disclosure: the misreading was pointed out to Greg by the assistant, which had already seen the judges' answers. No judge answer, count or per-segment result was shown to him. Even so, the corrected sign-1 column is not a fully independent first reading. Both versions (first pass and corrected) are to be analysed and reported, and the second scorer's independent sign-1 answers are the cleaner test of whether the definition is clear.
- Instrument fault: the sheet's instructions said 'paste or paraphrase' the evidence line, while the rule says a quoted line. Human evidence is therefore mostly a summary, not a quotation. The quoted-evidence requirement is enforced for the judges only; this asymmetry is to be stated.
- Second correction, by Greg himself (25th November 2026, evening): he went back through the remaining sign-1 yes answers and changed 25 more to no. Sign 1 now stands at yes on 5 of 60 (P16, P20, P29, P30, P40). Signs 2, 3 and 4 are unchanged from his first pass. All 240 answers are present. Sign-1 history: 50 yes (first pass, frozen copy) to 30 (mechanical change of 20) to 5 (his own review). The same disclosure applies: the corrected sign-1 column followed a prompt from the assistant, which had seen the judges' answers but showed him none of them.
- Decision on reporting (Greg, 25th November 2026): the paper's play methods will carry one neutral sentence: 'After a first pass, the definition of sign 1 was clarified to one scorer, who revised those answers; the first-pass answers are retained in the data.' No further narrative in the paper. This log and the frozen first-pass copy remain the full record.



Q. Decision on human labelling and framing (Greg, 16th December 2026).
- Second human labeller dropped. The second labeller completed 4 of 60 activity segments (last edit 16th November) and 3 of 60 play segments (last edit 7th December). These partial answers are not used in any figure. A third labeller was considered on 3rd December and blank sheets were prepared, but they were never shared or filled in.
- The human check therefore rests on one labeller (Greg, who also designed the study) plus the two AI judges. The paper states this in section 3.3 and as a limitation in section 7, and lists a second human labeller under outstanding work.
- Framing: the paper is presented as an observational study. Subtitle, abstract and introduction changed to say so, with a sentence that nothing was varied on purpose, so the study shows what the residents did but not why. No figures changed.
- Paper edits made the same day: removed the empty 'Human and second human' row from the table in section 4.1; replaced the pending-second-labeller sentences in sections 3.3, 7 and 8.
- Consequence for play: with one human scorer, whose sign 1 answers were revised after a prompt, there is no independent second human reading of the play signs.



P. Play-like behaviour: results and write-up (16th December 2026). Code: segment_check/play_human.py (human answers typed in from the Google Sheet as it stood at 20:42 on 25th November, first-pass sign 1 from the frozen copy); output play_out/human_vs_judges.json. Earlier judge-only figures: play_agree.py, play_out/summary.json.
- Judges over all 730 segments (Grok yes, Mistral yes, both yes, kappa between judges with 95% interval): sign 1: 35, 29, 21, 0.64 (0.48 to 0.77). Sign 2: 51, 50, 29, 0.54 (0.41 to 0.66). Sign 3: 1, 1, 0, too rare to calculate. Sign 4: 39, 40, 32, 0.80 (0.69 to 0.89).
- Human (Greg) against each judge on the 60 check segments (human yes; kappa with Grok, Mistral): sign 1: 5; -0.08, -0.05. Sign 2: 2; 0.15, 0.13. Sign 3: 5; 0.00, 0.31. Sign 4: 4; 0.24, 0.24. Human and judge both said yes on at most one segment per sign. Intervals are very wide (for example -0.07 to 0.70 for sign 4).
- First-pass sign 1 (50 of 60 yes): kappa 0.03 (Grok) and 0.01 (Mistral).
- Where both judges said yes, by model: sign 4: Gemini 3.5 Flash-Lite 28 of its 61 segments, four others 1 each. Sign 1: GLM 5.3 Flash 11 of 61, seven others 1 or 2 each. Sign 2: Qwen3.8 Flash 11, GLM 5.3 Flash 7, GLM 5.3 4, DeepSeek V4 Pro 3, four others 1 each.
- Conclusion by the rule set in advance: no sign reached adequate agreement with the human, so no sign is used to compare residents. Reported in the paper as a result about the method (sections 3.10 and 4.9, table added, Appendix B row added).
- Not done: the action-only variant and the free-time split named in the rubric. They were to be reported for signs that passed the human check; none did.
- Limits: one human scorer; sign 1 answers revised after a prompt; few positive cases, so the human comparison cannot tell poor from moderate agreement; evidence was quoted by judges but only summarised by the human.
- Other paper edits the same day: introduction and section 8 updated for play and for techniques and beliefs (object-location statements almost always right because true positions are shown each turn; a method for beliefs about how the world works is still to be designed); name-masking limitation added to section 7; the second labeller's name removed from the acknowledgements at Greg's instruction.



R. Judge labels by resident (16th December 2026). Code: segment_check/judge_by_resident.py; output judge_out/by_resident.json. For each resident, the number of its segments in which each judge marked a label as present (main or secondary), for the six labels that passed the human check. Table added to section 4.2 of the paper. Check: Grok's fishing-as-main count for Qwen3.8 Flash is 36 of 61, matching the figure already in the paper.



S. Human check of the request rule: method fixed before the check (16th December 2026). Code: segment_check/request_sample.py; outputs request_check_public.json and a key file not to be opened until the check is finished.
- Population: the 330 request units behind the 25% following figure (a chat message naming another resident, containing a request word and coordinates, with complete before and after windows, target not already heading there). The script reproduces 83 of 330.
- Sample: 40 of the 330 drawn at random (seed 20261216), plus 20 of 116 comparison units drawn the same way: messages that name another resident and give coordinates but contain no request word, so the rule did not count them. The 60 are shuffled together and the human is not told which is which. Names replaced by letter codes, including names written without a space.
- Question for each message: is the speaker asking or telling the named resident to go to, or do something at, the place given? Answers: yes; no, asks something else; no, only mentions them; unclear.
- Scorer: Greg, one human, without seeing which messages the rule counted or whether the named resident went there.
- To be reported: of the 40 the rule counted, the share the human marks yes (how often a counted request is a real one), with an interval; of the 20 the rule did not count, the share the human marks yes (requests the rule misses). Unclear answers reported separately.
- Noted while drawing the sample, before any human answer: in the 116 comparison units the named resident went to the place in 20 (17%), against 25% for counted requests and 4% for residents not named. This is not yet interpreted and is to be reported alongside the check.
- Limits: one scorer who designed the study; 40 and 20 are small samples; the check tests whether a message is a request, not whether the walking test for following is sound.
- Clarification given to the scorer during the check (16th December 2026, at his question, not about any particular row): a message that only asks the named resident to tell or report something (their location, or what they did at a place) is 'no, asks something else'. 'Yes' requires that the named resident would have to go to the place, or do something there. Added to the sheet's instructions. This follows from the question as written and does not change it.



S. Human check of the request rule: result (16th December 2026). Code: segment_check/request_check_result.py (answers typed in from the completed Google Sheet); output request_check_result.json. All 60 rows answered by Greg.
- Of the 40 messages the rule counted as requests: yes 25 (63%, Wilson 95% interval 47 to 76); asks something else 6; only mentions them 8; unclear 1.
- Of the 20 the rule did not count: yes 5 (25%, interval 11 to 47); asks something else 2; only mentions them 13.
- Named resident went to the place, by the human's answer, across all 60: yes 8 of 30 (27%); asks something else 0 of 8; only mentions them 4 of 21 (19%); unclear 0 of 1.
- Reading: the rule is a poor detector of requests (about four in ten counted messages are not requests, and a quarter of uncounted ones are). More important, residents who were only mentioned went to the place at 19% in the sample and 17% in the full uncounted set of 116, against 3.8% for residents not named. So the 25% against 4% contrast is largely an effect of being named alongside a place, not of being asked. A likely cause, not tested: residents are mentioned because they are already near the place, and the test controls only for recent walking targets, not for position.
- What can be said: being named alongside a place goes with moving there. How much is acting on a request cannot be said from this analysis.
- Paper updated: sections 3.5, 4.4, 7, 8 and finding (3) in the abstract. The per-resident 'complied' figures in section 4.4 were left as they are but now sit under this caveat; the word 'complied' there overstates what the test shows and should be reviewed.
- Limits: one checker who designed the study; small samples; the 27% against 19% difference within the sample is far too small to interpret.
- Follow-up paper edits at Greg's instruction (16th December 2026): the named-resident finding was removed from the abstract's headline findings (now three); 'complied' and 'compliant' were replaced in section 4.4 with wording about going to the named place; the Discussion paragraph on taking direction and section 6 were rewritten to say that following is not established and that the simple rule mismeasured it. No figures changed.



T. Case study: the remote control and the television (16th December 2026). Descriptive; no rule was set in advance and nothing is tested. Code: segment_check/tv_case.py; output tv_case_out.json. Uses the object positions already extracted (object_tracks.pkl) and the turn log.
- The television screen sits out of sight (height -40) when off and at height 2.7 when on. From the position record it came on ten times: 9.80, 9.87, 9.98, 10.06, 12.22, 12.57, 15.60, 16.91, 16.98 and 19.12 hours into the run (first at 04:34 on 10th November), for about 180 seconds each time (once 340).
- A place action within 6 units of the stand came within the 3 minutes before every one of the ten: GPT-6.1 Sol (four), GLM 5.3 Flash (three, one of them shared with Sol), Sonnet 5.5 (one), GLM 5.3 (two), DeepSeek V4 Pro (one).
- Place actions near the stand, any object: 65 in the run, 36 before the first success. By model: GLM 5.3 Flash 14, GLM 5.3 12, Sonnet 5.5 9, Qwen3.8 Flash 9, GPT-6 Luna 8, GPT-6.1 Sol 8, Qwen3.8 Max 4, DeepSeek V4 Pro 1.
- Chat messages mentioning the remote together with the television or its stand: 145, of which 126 before the first success. Gemini 3.5 Flash-Lite wrote 64 and made no place action near the stand.
- First listing of both objects in chat 0.04 hours in; first proposal to carry the remote to the television 0.40 hours in (GLM 5.3 Flash). Remote started at about (-58, 6), television at (40, -44).
- Sonnet 5.5 (15.60 hours) and GLM 5.3 (16.91 hours) each announced the effect in words that read as a first discovery. Why was not investigated.
- Limits: the 'who placed' attribution is by timing and distance, not by a record of which object was placed; the word search will miss messages phrased differently; the stand was changed by the author at 21:44 on 9th November, which helped; the persona encourages enthusiasm.
- Paper: new section 4.10, the 'Shared goals' note in section 4.8 updated, Appendix B row added, the last [PENDING] marker removed and the cover note reworded.

