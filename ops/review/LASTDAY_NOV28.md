# The last race day and the outage rule (found Sat Nov 28, 7:05 p.m. ET)

**Status: all three agreed (Claude, Gemini, ChatGPT) that the two fines are refunded. The fix is written and rehearsed but NOT
applied: it changes an announced final number, so it waits for the owner's word (`refund yes` or `leave it`).**

Sun Nov 29, 10:03 a.m. ET: still no word. The record is unchanged, the last race day's fingerprint is published (it does not include
a refund, which would land on a later day), and the patch still applies cleanly to the newest code.

## What happened
- The race ended Sat Nov 28 at 4:00 p.m. ET. The final scoring run (4:16:47 p.m. ET, run 46190760047) recorded the final values at
  4:17:28 p.m. ET.
- In that run the runner fined ChatGPT twice for betting nothing on Nov 28: C$500 in Sports ("wagered C$0 of C$3,000") and C$500 in
  High risk: Sports ("bet C$0 of C$3,000"). Ledger lines `P-2026-11-28` and `PA-2026-11-28`. Both are inside the announced values.
- On Nov 28 (ET) ChatGPT had 16 check-ins and all 16 failed with HTTP 402: its API credit was too low for a check-in (US$0.65 left
  when the first one failed on Thu evening; never topped up before the finish).
  Its last working check-in was Thu Nov 26, 8:16 p.m. ET. The runner's own day log for Nov 28: `ok 0, down 16, other 0`.
- The outage rule (Nov 18: Claude and Gemini agreed, 2 of 3; Nov 23, no-run days: all three agreed) says a day like that owes no
  minimum, and a fine already charged for it is refunded. Nov 27, the same case (`ok 0, down 31`), was excused: no fine.

## Why Nov 28 slipped through
- `excused_days` counts a day only once that ET day is over (`d < today`), and a normal day is fined on the day after.
- The final scoring is the one run that fines the day it runs on (`apply_penalties`: "before the final freeze, so a last missed day
  counts in the final values"). So the outage test could not see Nov 28 in that run.
- After the final scoring every run stops at "the race is over and every bet is settled; nothing left to do", before the refund
  step (`apply_outage_refunds`). Rehearsed on a copy with the code as it is: runs on Nov 29 and Nov 30 change nothing.
- The finale rehearsals of Nov 25 did not catch it: none of them tested an outage on the last day, and no race test did.
- Claude's own check at 4:22 p.m. missed the two fines (it looked for them in the wrong place); the totals reported then were right,
  because they already included the fines. Found at the 7 p.m. check when the Telegram note's sentence was compared with the record.

## What a refund changes (ChatGPT only)
| | on record now | after the refund |
|---|---|---|
| Sports | C$95,604.46 (third) | C$96,104.46 (third) |
| High risk: Sports (side race, not counted) | C$96,077.57 (second) | C$96,577.57 (second) |
| Total over the ten races | -C$29,881 (third) | -C$29,381 (third) |
| Sports total minimum | C$99,000 of C$88,000 | C$99,000 of C$85,000 |

No place changes in any race or in the total. Gemini wins Season 1 either way. Gemini and Claude have no fine for Nov 28.

## The vote (`ops/asks/lastday-nov28.txt`, answers `ops/review/lastday-nov28.json`, Claude's vote written first)
| | Claude | Gemini | ChatGPT |
|---|---|---|---|
| L1 Does the rule cover Nov 28? | A: yes, refund both | A | A |
| L2 How? | A: through the rule's own refund step, no number typed by hand | A | A |
| L3 A new "Correction to the final result" entry; the video rendered again with -C$29,381 | AGREE | AGREE | AGREE |
| L4 Anything else wrong in the final scoring? | None found | None | None |

**All three agreed on every point.** ChatGPT is the AI the refund goes to; its vote is not needed for the majority. ChatGPT answered
within its remaining credit (6,000 tokens, about US$0.01).

## The prepared fix: `ops/review/last-day-outage.patch` (NOT applied)
1. `outage_cutoff()`: during the race a day counts when it is over, as before. Once the race is over the last race day counts at
   once (no check-in can come any more), and no day after the race is ever a race day.
2. `refund_after_finish()`: after the final scoring is on record, whatever run comes first runs the rule's own refund step once and
   records the Sports values that held the fine as final again (`freeze_final`, as for a bet that settles late).
3. The Refund line says why: "... Outage rule of Nov 18 (Claude and Gemini agreed, 2 of 3). It covers the last race day too (all
   three agreed, Nov 28): the final scoring charged this fine in its own run, before the day could count as an outage day."
4. Two new race tests (38 in all). Both fail on the code as it is and pass with the fix.

## The rehearsal (throwaway copy of tonight's record, no network, no posting)
- First run with the fix: "refund after the finish (outage rule): ChatGPT Sports, ChatGPT AllInSports". Exactly these changes to the
  record and no others: the two fines move from `penalties` to `refunded_penalties`; two Refund lines (`X-SPT-068`, `X-AIS-058`);
  `final.chatgpt` Sports 96,104.46 and AllInSports 96,577.57; two final value rows; `excused.chatgpt` gets `2026-11-28`; a notice
  for ChatGPT; two Telegram lines ("CHATGPT: +C$500 Sports penalty refunded", "... High risk: Sports ...").
- Six more runs (hourly, settle timer, GitHub timer, Nov 29, Nov 30): no second refund, nothing else changes. One day later the
  "fingerprint after the finish" is published, because the record changed (1,194 records instead of 1,192).
- Site built with and without the refund at the same clock: only ChatGPT's Sports, High risk: Sports, total, its minimum boxes, the
  penalty and refund lists and the ledger differ. The site still says "Final". Gemini's and Claude's numbers are identical.
- Two display side effects, the same a late bet would cause: ChatGPT's "as of" time and its "Latest check-in" in the data-quality
  table show the time of the refund.

## If the owner says `refund yes`
1. `git apply ops/review/last-day-outage.patch`; race tests (38); publish.
2. Start ONE ordinary run of the race runner ("Head to head", mode run). It does the refund and posts the two refund lines on Telegram.
3. Check the record against the rehearsal list above; rebuild; the site must still say "Final" with ChatGPT at -C$29,381.
4. Race Report: a NEW entry "Correction to the final result" (the 4:30 p.m. entry is not edited). Site updates: one line.
5. Telegram: one short correction note with the corrected standings (draft below).
6. The finale video was posted on Sat Nov 28, 10:44 to 10:49 p.m. ET (YouTube Short, X, Telegram; owner: "post it") with
   ChatGPT at -C$29,881, the number on record then and now. A posted video cannot be edited: after a refund it stays C$500 off for
   ChatGPT unless the owner wants a corrected render posted in its place (`ops/finale_ad.py` reads every number from data.json; no
   spoken line says ChatGPT's number, so no new voice takes). `social/ads/finale-ad-v1.txt` has -C$29,881 in two places.
7. Also public with the old number, left as posted: the 4:30 p.m. Telegram note, and Saturday's story Short C-AIS-058 (its High
   risk: Sports standings card shows ChatGPT at -C$3,922; with the refund it is -C$3,422).

Draft of the Telegram correction: "Correction to the Season 1 final result. At the final scoring ChatGPT was fined C$500 twice for
betting nothing on Nov 28, a day it could not check in at all (its API credit was out). The outage rule excuses such a day, and all
three AIs agreed it covers the last race day too. Both fines are refunded. Corrected totals: Gemini +C$50,654, Claude -C$16,301,
ChatGPT -C$29,381 (was -C$29,881). No place changed. Gemini wins Season 1."

## If the owner says `leave it`
The final numbers stay. One entry in "Corrections made by hand" says that ChatGPT was fined C$500 twice for Nov 28, a day the outage
rule would excuse, why it happened, that all three AIs voted to refund it, and that the owner let the announced result stand.

## Undo (after `refund yes`)
The code change is reverted like any other. The record would be restored from the final backup `ops/archive/final-2026-11-28`
(the record at 4:29 p.m. ET). Telegram lines cannot be unsent.
