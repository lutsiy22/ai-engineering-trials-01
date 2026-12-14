# Lock log: rules and engine, locked before the task was sent to the models

English translation of [`LOCK_LOG.ru.md`](LOCK_LOG.ru.md), the original log written in Russian during the contest. The original is the record; if the two differ, the Russian text wins. Paths in the original start with `движок/`, which is `engine/` here.

Locked: 2026-12-12 06:44:09 −0500. After this point the files below do not change. If they have to, there is a new lock with an explanation, and it is shown in the video.

| File | SHA-256 |
|---|---|
| `shake_table.py` | `2c2eacad099e98157d3f1325589440316cd51f65519cacb300d7df9224107bd0` |
| `validate.py` | `8c3503da39e6714cfa6bc12f966c234a809a1c5148c9503f97951a6812cefe45` |
| `prompt_round1.md` | `c79c7c438b44f738eaf32b67a55ccd6635323b851dc7d0d4271025d0914a25f7` |
| `prompt_round2.md` | `4e53bc4eb622c37b0b71baa1f4e298f1c2db01bf55c7fd5fc61d2124da18bcd3` |
| `models.json` | `4541b285a4347800c4eafcdcca8289e2145c5885ee04d223d5388d7269e2f89c` |
| `run_round.py` | `1bd6d357661426b74e62613f8db54ca2e8da8c4aef7d3389cde3ca0b1bf5fde1` |
| `score.py` | `4e042649d733cf80b9c25422f138aa32c56dd31ec30530ce4b2fe2bd0deb7a4b` |

Control on the reference towers (`_тест_эталоны/`): the tower without bracing scored 2/15 (runs 2, 2, 2); the braced one scored 10/15 (runs 9, 10, 10).

## Outage while starting Round 1 (2026-12-12 08:13 −0500)

The locked run_round.py got answers from Claude and GPT. On its first attempt Gemini hit the 32,000-token limit and returned no JSON. Before its repair attempt, OpenRouter returned HTTP 429 (Too Many Requests) and the script crashed.

The locked files were not changed. resume_round.py was added (sha256 `39cd3f8fc560d406dd1054dec77947ac0780c9f387107cc4909ddbeacc88abf6`). It does three things:
- on 429 and 5xx it repeats the same request after a pause; a failed request is not billed;
- it gives Gemini attempt 2 with the same history and the same error text that run_round.py would have built;
- for the other models it calls the original run_round.run unchanged.

## Gemini re-run with a 70,000-token limit (2026-12-12 09:46 −0500, the user's decision)

Gemini twice spent all 32,000 tokens on reasoning (finish_reason=length, reasoning_tokens=32000) and gave no answer. Grok, with the same max_tokens, actually got 69,774 tokens, because its provider did not apply the limit. To keep conditions equal, Gemini runs Round 1 again with max_tokens=70,000 and the same prompt. Same script: resume_round.py with MAX_OUT=70000.

The earlier attempts ($0.97) were not deleted: they were moved to runs/round1/gemini_лимит32k.

The other models answered with the 32,000 limit:
- Claude, GPT and Kimi stayed within it;
- Qwen and DeepSeek hit the limit on their first attempt and passed on the second.

The first attempt of the re-run broke off: OpenRouter sent incomplete JSON. It was not billed: the key's usage_daily of $2.844 matches the ledger. A retry on a truncated response was added to resume_round.py; its new sha256 is `584f4666aa1a039a236c7d101d9713a9c6dc5a10229f9d30e94c1a3eb86d5bb7`. Gemini was then run again under the same conditions.

## Table extended to 30 levels (2026-12-12 11:21 −0500, the user's decision after Round 1)

Reason: Qwen and DeepSeek survived all 15 levels (1.5 g), and the table could not tell them apart.

Changes:
- shake_table.py: 30 levels, up to 3.0 g. After the last level the table now fades out smoothly over 1 s. Before, the amplitude dropped to zero in one frame, the table jolted, and false breaks appeared at the base at t≈90.1 s. Breaks after the shaking has ended are no longer included in the report to the models.
- run_round.py, score.py: "15" replaced with "30".
- prompt_round2.md: the models are told that the table was extended and why, and that their Round 1 results were re-measured on the new table. prompt_round1.md was not changed: the models saw it in its original form.

Check: the reference towers on the new table scored 2/30 (2, 2, 2) and 10/30 (9, 10, 10), the same as before. Every tower that failed before Level 15 got the same score. The 15-level results are kept in results/round1_15ступеней.json and sim/round1_15ступеней. The reference run is in engine/_тест_эталоны/стол30.

New hashes (sha256):
```
e3abfc5fe9ac0fd2ec817a99a1aaaf7ad2ae24e7690bbc9ffe5dee29cece7f20 shake_table.py
fa42ed59293b162225fee23c73364aa805045fc570cd6f71489387f434545ae8 run_round.py
0de2a540b7f50f0ddf765f92332b8a85a49bf508bd0961267f50a8042354c1eb score.py
b656e571687dd5bb75a5e559b1ee64b7835531a7ebf429d6b0f651ac35b4eadc prompt_round2.md
584f4666aa1a039a236c7d101d9713a9c6dc5a10229f9d30e94c1a3eb86d5bb7 resume_round.py
```

## Round 2 (2026-12-12 20:21 −0500)

The user approved a total limit of $8 for the episode. Run: resume_round.py 2 with CAP=8 and max_tokens 32,000, as for everyone in Round 1. Gemini does not take part, because it was disqualified in Round 1.

Round 2 requests:
- Kimi and Qwen hit the 32,000-token limit on their first attempt. With their second answer they sent designs whose braces cross without a shared joint, and were disqualified.
- Grok broke the same rule both times and was also disqualified.
- GPT and DeepSeek passed the rules check on their first attempt.
- Claude's first attempt ended in a provider error (502 "Network connection lost", $0). Claude's design went into the repair attempt, and it was disqualified. *(Translator's note: the script treated the lost answer as Claude's first attempt, so the first design Claude actually sent was handled as its repair attempt. That design had crossing braces without a shared joint, so the script disqualified Claude. See `engine/runs/round2/claude/`: `errors_1.txt` is the empty answer, `errors_2.txt` lists the crossings.)*

### The user's decisions (2026-12-12 22:32 −0500)
1. **A repair attempt for Claude.** An outage in the model's infrastructure is not held against it, the same as the 429 with Gemini. Claude got one repair attempt. Its request history: the prompt, its design, the list of errors, with no trace of the outage. It is saved in runs/round2/claude/request_3_после_502.json; the earlier disqualification note is in DISQUALIFIED_после_502. The decision was made by the user, not by Claude, because Claude is itself a contestant.
2. **Final result.** Only the Round 2 result counts. A model disqualified in Round 2 gets no final place.
