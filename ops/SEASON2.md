# Season 2 plan (agreed Nov 1, 2026; owner's approval pending)

Owner, Nov 1, 2:01 a.m. ET: "Begin working on Season 2 rules, concept, groundwork, everything, together with all models ... make Season 2 the one
that makes this perfect and exposes us immensely." Two rounds: ops/review/season2-r1-nov1.json (ideas, web search on) and season2-r2-nov1.json
(votes); Claude voted first each round (claude-votes-season2-r*-nov1.json). 28 items voted, all three unanimous on 27 (only the lineup split).
Shared doc for the owner: https://claude.ai/artifact/7HNky4Y1K3w8rXsEUmiLqk. Earlier Season 2 decisions: ops/review/SEASON2_DECISIONS.md.

## Format (all three)
- 8 weeks: Mon Feb 8 to Fri Apr 2, 2027 (DATES CONFIRMED by the owner, Dec 16); public dry run Mon Feb 1 to Fri Feb 5 under the final
  rules; Draft Day Sat Feb 6 to Sun Feb 7. Rules frozen before the dry run. US markets are closed Mon Feb 15 (Presidents' Day) and
  Fri Mar 26 (Good Friday): the rules must say how those days count. (Earlier proposal, replaced: Jan 4-8 dry run, Jan 11 to Mar 5.)
- Lineup: Claude, Gemini and ChatGPT, the same three as Season 1 (DECIDED by the owner, Dec 16: "Keep three AIs"). (Earlier proposal,
  replaced: Claude, ChatGPT, Gemini, Grok, DeepSeek, Qwen, all three AIs agreed Nov 1; Llama 7th if the budget allowed.)
- Frozen system prompts; exact API model version logged per call; a model changes only if retired, announced the same day.
- Benchmarks under the same rules and costs: index fund, 60/40, random trader.
- Championship: Strict / Standard / Unrestricted, scored Return / max(worst drop, 5% / 10% / 20%), equal rank points (agreed Oct 30).
- Betting (Sports, Predictions) = separate track, profit + closing-line value, never in the championship.
- High risk (formerly All in) dropped. Small account (C$7,500) only if the Nov 13-28 trial has no audit issues. No totals mixing tracks.

## Trust (all three; build first)
T1 operator is code (no AI session writes race data; Claude trades through the same runner) · T2 sealed orders (hash published before the fill)
· T3 one shared timestamped data/news pack, same tools, search and token budget, prompts public · T4 open-source runner, daily replay file
and public dataset/API, fingerprints anchored to an outside timestamp (OpenTimestamps) · T5 named outside reviewer before launch, adjudicates
corrections · T6 public correction protocol (ticket, diff, affected scores, reviewer sign-off) · T7 golden-test simulator (splits, halts, bad
ticks, wide spreads, borrow failures) + dry run · T8 written rationale summaries only, never hidden chain-of-thought.
Most important: T1 (Claude, ChatGPT); T2 (Gemini).

## Realism (all three; on top of R1-R8 and borrow/margin/dividends agreed Oct 30-31)
Market impact from live order-book depth where available, labelled size-based estimate elsewhere · brokerage commissions by asset class ·
the runner refuses orders that would break an AI's own written limits and counts the attempt (instead of forced liquidation) · a minimum
delay between an AI's answer and its fill (length set in the build).

## Exposure (all three)
Draft Day launch (manifestos, risk rules, first trades; AIs graded on following their manifesto) · citable dataset + postseason research
report (attribution, turnover, drawdown, luck bands vs the random trader) · weekly Race Report · prediction game with badges, email reminders,
"beat the AIs" board (no money, no prizes) · open-source prompts and architecture · guest graders and auditors with bylines.
REJECTED by all three: visitors linking their own trading accounts. Email list live before Draft Day.

## Cut (all three)
Futures without a reliable real-time feed, illiquid instruments, totals mixing tracks, more than 7 AIs, any real-money or advice claim.

## Budget (all three)
Estimate API and data cost per AI for the season and set a hard cap before building; integrity core (T1-T4) first, then AIs and tracks.

## Groundwork schedule (Claude's dates, Dec 16, worked back from the confirmed season dates; not voted)
Dec 16-23 budget cap + division details (owner) · Dec 17-Jan 17 integrity core (T1-T4) · Dec 28-Jan 24 realism rules ·
by Jan 11 outside reviewer named · Jan 18 rules frozen · Jan 18-31 golden tests + the three AIs on the Season 2 rules (no new AIs to connect) · by Jan 31 email list live ·
Feb 1-5 public dry run · Feb 6-7 Draft Day · Feb 8-Apr 2 Season 2 · ~Apr 16 research report.
(Earlier schedule, replaced: Dec 1-20 integrity core, Dec 21 rules frozen, Jan 4-8 dry run, Jan 11-Mar 5 season, ~Mar 19 report.)

## Owner decisions pending
(Dates: DECIDED Dec 16, Feb 8 to Apr 2, 2027. Line-up: DECIDED Dec 16, the same three AIs. See Format.) Operator separation (Claude stops writing race data) · budget cap · open-sourcing the runner and prompts ·
outside reviewer · Small account go or Season 2 · division markets and Unrestricted's position cap · paid real-time data (futures, depth).

## Added Nov 19 (improvement pass): what Season 1's last weeks taught, and open decisions
Lessons now built in (keep them in the Season 2 runner): every AI turn saved the moment it ends (checkpoint); a time limit on every
step and on the whole run; an independent watchdog outside the run; questions for the AIs in their own queue; a sale's profit worked
out in ONE place and used by the Ledger, the posts and the pictures (ops/saleresult.py).
Carry over as Season 2 work (agreed to hold until then, all three AIs, Nov 19):
- Split the site's data file so the Overview needs about 0.3 MB instead of 1.7 MB (compressed) and each tab loads its own part.
- Finale built in from day one: a "Final result" page with its own address and share picture, and the end-of-race wording.
- Audit-flag alerts that close themselves once the flagged bet is settled (the four old alerts of Nov 4 to 14 sat open for weeks).
- The hidden "Nothing scheduled" line that is added again on each redraw of a race page (harmless, found Nov 19).
Open decisions for the owner (in addition to the list above): the Final result card and post (ops/FINALE_RUNSHEET.md); whether the
pictures' top line changes from "PAPER TRADES · AI VS AI" to "PAPERTRADES.AI · AI VS AI" (ops/review/OFFSITE_DRAFTS_NOV19.md).
