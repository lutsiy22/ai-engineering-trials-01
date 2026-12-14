# AI Engineering Trials — Episode 01: the shake-table tower

Seven AI models got the same brief, word for word: design a 2-metre tower out of pine sticks that carries an 8 kg roof. A Blender rigid-body simulation then put every tower on a shake table that got stronger every six seconds until the tower fell. Each model got a damage report and one chance to rebuild.

This repository has everything behind the video: the rules, the prompts, the simulation code, every request and every raw answer from every model, every design, every simulation result and the cost ledger.

## Results

Round 2 is the final result. The score is the number of levels survived, as the median of three runs. A tie goes to the tower that uses less wood.

| Place | Model | Round 2 | Wood | Round 1 |
|---|---|---|---|---|
| 1 | Claude Fable 5.2 | 14 (14, 14, 14) | 35.0 m | 9 |
| 2 | DeepSeek V4.1 | 14 (14, 14, 14) | 53.7 m | 16 |
| 3 | GPT-6.3 Astra | 1 | 9.0 m | 2 |
| — | Qwen4 Max | disqualified | | 17 |
| — | Kimi K3.1 Pro | disqualified | | 9 |
| — | Grok 4.7 | disqualified | | 6 |
| — | Gemini 4 Neon | | | disqualified |

Qwen, Kimi and Grok were disqualified in Round 2 because their sticks crossed each other without a shared joint. Gemini returned no design in Round 1.

Full numbers: [`engine/results/round1.json`](engine/results/round1.json), [`engine/results/round2.json`](engine/results/round2.json).

## Rules in short

The full brief the models saw is in [`engine/prompt_round1.md`](engine/prompt_round1.md); the Round 2 brief is in [`engine/prompt_round2.md`](engine/prompt_round2.md).

- Pine sticks 3 × 3 cm, each 5–80 cm long, 60 m of wood in total.
- Footprint 60 × 60 cm, height at least 2 m, 8 kg roof plate.
- Glued joints: strong in tension and compression, weak in bending.
- Shake table on one axis at 2 Hz. Level k = 0.1·k g, six seconds per level with a 0.5 s ramp, up to Level 30 (3.0 g).
- A tower is out when its roof drops below 75 % of its starting height.
- Three runs with slightly different timing (phase 0, 120°, 240°); the median counts.

## Fingerprints

The rules and the engine were locked before any model saw the task, and their SHA-256 hashes were written to the lock log. To check every fingerprint from the video description:

```
python verify_fingerprints.py
```

It checks each file at the git tag where its fingerprint was recorded:

| Tag | What it is |
|---|---|
| `lock-1` | Rules and engine as locked on 2026-12-12 06:44 −0500, before any model saw the task |
| `resume-429` | `resume_round.py` added after an HTTP 429 outage during Round 1 |
| `resume-70k` | Gemini re-run at a 70k token limit; retry on a truncated response |
| `lock-2-table30` | Shake table extended from 15 to 30 levels after Round 1 |

To see exactly what changed between the two locks:

```
git diff lock-1 lock-2-table30 -- engine/shake_table.py engine/score.py engine/prompt_round2.md
```

`run_round.py` shows as fully changed in that diff because its line endings changed from LF to CRLF. Add `--ignore-cr-at-eol` to see the one real change: "15" became "30".

**What the fingerprints do and don't prove.** This repository was put together after the contest, so the git commit dates are not evidence of anything. The earlier file versions were restored byte for byte, and they match the hashes in the lock log. The lock log itself was kept privately and was not published before the contest. So the fingerprints show that the code here is the code that was logged; they cannot prove when the log was written. In future episodes the fingerprints will be published before the models get the task.

## Honesty notes

- **Conflict of interest.** The test rig, the scoring scripts and much of the video were built with help from Claude, which is also a contestant. That is why the code was locked before the contest and every judgement call was made by a human and logged in [`LOCK_LOG.md`](LOCK_LOG.md).
- **The deciding call.** In Round 2, Claude's first answer never arrived: the provider returned HTTP 502 "Network connection lost". The script counted the lost answer as an attempt, so the first design Claude actually sent, which had crossing braces, was treated as its repair attempt and Claude was disqualified. The ruling: the lost answer does not count, the same rule that applied to the HTTP 429 during Round 1, so Claude got the one repair attempt every other model got. Without that ruling Claude would have been disqualified and DeepSeek would have won. The disqualification note from before the ruling is kept in [`engine/runs/round2/claude/DISQUALIFIED_после_502`](engine/runs/round2/claude/), and the repair request Claude actually got is in `request_3_после_502.json`.
- **Token limits.** All models were called through OpenRouter with the same prompt and a 32,000 output-token limit. Gemini spent all of it on thinking twice without returning a design. Grok's provider did not apply the limit and effectively used 69,774 tokens. Gemini was therefore re-run at 70,000; it still returned no valid design. Both Gemini runs are kept.
- **The table was extended** from 15 to 30 levels after Round 1, because Qwen and DeepSeek survived all 15. Every Round 1 tower was re-tested on the new table; the 15-level results are kept in `engine/results/round1_15ступеней.json`.
- **This is a simulation, not real wood.** The ranking holds for this rig, not for real buildings.
- Total API cost of the contest: **$6.92** over 23 requests, failed attempts included ([`engine/runs/ledger.json`](engine/runs/ledger.json)).

## Layout

```
LOCK_LOG.md              the lock log, in English
LOCK_LOG.ru.md           the original lock log, in Russian, as written at the time
verify_fingerprints.py   checks all fingerprints
engine/
  shake_table.py         the shake table (Blender 5.3, rigid body + breakable joints)
  validate.py            design rules check
  run_round.py           sends the brief to the models through OpenRouter
  resume_round.py        retries after provider errors without changing run_round.py
  score.py               three runs per tower, median score
  prompt_round1.md       Round 1 brief
  prompt_round2.md       Round 2 brief (a template: each model got its own results)
  models.json            model IDs and prices
  runs/roundN/<model>/   request.json, raw response_N.json, answer_N.md, errors_N.txt
  designs/roundN/        designs that passed the rules check
  sim/roundN/<model>_pK/ simulation result for each run
  results/               scores per round
  _тест_эталоны/         reference towers used to test the rig before the contest
```

Code comments and some file names are in Russian. The names that matter:

| Name | Meaning |
|---|---|
| `_тест_эталоны` | reference test towers: one without bracing, one with |
| `стол30` | the same reference test on the 30-level table |
| `round1_15ступеней` | Round 1 on the original 15-level table |
| `gemini_лимит32k` | Gemini's Round 1 attempts at the 32k limit |
| `DISQUALIFIED_после_502` | the disqualification note written before the outage ruling |
| `request_3_после_502.json` | the repair request Claude got after the ruling |

## Running it yourself

The simulation needs Blender 5.3.

```
cd engine
BLENDER=/path/to/blender python score.py 2
```

That re-simulates every Round 2 design and writes `results/round2.json`. To test a single tower:

```
TOWER=designs/round2/claude.json PHASE=0 blender -b --factory-startup -P shake_table.py -- out/claude_p0
```

`run_round.py` needs an `OPENROUTER_API_KEY` environment variable and costs money. `python run_round.py 1 --dry-run` shows the prompt, the models and a cost estimate without sending anything. The models will not give the same answers twice.
