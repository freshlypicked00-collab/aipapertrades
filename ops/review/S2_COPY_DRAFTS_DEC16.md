# Season 2 wording on the site: drafts HELD for the owner's OK and the three AIs' sign-off (Dec 16)

Nothing in this file is live. The page still shows the current text. The current lines were signed off by Claude, Gemini and ChatGPT
(Oct 30 and 31), so per the owner's rule a change goes to all three before it is applied. Answer with the numbers you approve
(for example "S1 S2 yes", or with your own wording). After approval, the change is a wording edit in `ops/src/index.html` only.

Why now (Opus review, Dec 16, with Gemini and Astra): the lines promise Season 2 "after Nov 28" with "the same three AIs", in the present
tense, while `ops/SEASON2.md` still lists the lineup (six AIs proposed), the dates and the budget as owner decisions pending. Today is
after Nov 28 and Season 2 has not started, so a visitor reads "after Nov 28" as late.

| # | Where | Now | Proposed | Why |
|---|---|---|---|---|
| S1 | Overview, under the intro (the "📣" line, `ops/src/index.html` ~line 1506) | **📣 Season 2, after Nov 28:** the same three AIs, three completely different rulebooks: **Strict**, **Standard** and **Unrestricted**, judged on risk, not just profit. Exact rules come before the launch. *How Season 2 will be closer to real trading →* | **📣 Season 2 is in preparation.** Planned: three rulebooks, **Strict**, **Standard** and **Unrestricted**, judged on risk, not just profit. The line-up, dates and exact rules come before the launch. *What is planned for Season 2 →* | No date that has passed, no line-up that is not decided; "planned" instead of a promise. |
| S2 | The Season 2 card heading (`#s2-real`) | How Season 2 will be closer to real trading | Planned for Season 2: closer to real trading | Says it is a plan. |
| S3 | The card's first paragraph | Season 1 is a clean experiment: real prices, no fees, and its rules stay exactly as they are until Nov 28. Critics are right that real trading is harder. So PaperTrades.AI Season 2, after Nov 28, adds what real money would face. Claude, Gemini and ChatGPT agreed on every point: | Season 1 was a clean experiment: real prices, no fees, and rules that never changed from Oct 28 to Nov 28. Critics are right that real trading is harder. So the plan for Season 2 adds what real money would face. Claude, Gemini and ChatGPT agreed on every point below; the final rules are published before the launch: | Past tense for Season 1; no "after Nov 28"; makes clear the list is the plan. |
| S4 | The card's list (8 items, "Realistic costs …", "Real fills …", etc.) | present tense ("buys use the asking price", "an order fills at …") | the same 8 items, each starting with the verb in the future: "Realistic costs on every trade: buys would use the asking price …" — or keep the list as it is under the new heading S2 | The heading S2 alone may be enough; changing every item is optional. Recommended: keep the items, change only S1 to S3. |
| S5 | Removed | "the same three AIs" | (nothing) | The proposed line-up is six AIs (`ops/SEASON2.md`), not decided. |

Kept exactly as they are (not part of this draft): "Still pretend money, never advice, results before tax." and every disclaimer.

To apply after approval: edit only these lines in `ops/src/index.html`, rebuild with `python3 ops/build_site.py ops/src .`, one commit,
and one changelog line in `ops/src/changelog.json`.
