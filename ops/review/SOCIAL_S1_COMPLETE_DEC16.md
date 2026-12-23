# Social accounts after Season 1: drafts and owner decisions (Dec 16, 2026)

Source: Opus's review of Astra's and Gemini's social assessment (owner, Dec 16). The owner asked Claude to carry out the accepted items.
**Nothing here is posted or changed on a live account.** Every account change below is done by hand by the owner (or the helper) after he
approves the wording. A repo file can't show what an account shows today, so each item starts with a check of the live account.

Re-checked against the repo on Dec 16 (main `25ab4c7c`):
- The Season 1 final in `data.json` is Gemini +C$50,654, Claude -C$16,301, ChatGPT -C$29,881, with first places 4 / 4 / 2. The finale
  post `2126885247937589337` (Nov 29, `ops/src/x_sent.json`) uses exactly these figures.
- The YouTube banner source still said "New AI stories daily" (`ops/yt_channel_art.py`). That's no longer true, so it was changed (see 5).
- The committed `social/yt/channel/banner.png` uses an **older logo drawing** than the current `brand/logo-circle-512.png`. A new
  render also changes the logo. Whether YouTube shows the committed file is unverified.
- `social/yt/channel/description.txt` still says "Who wins by Nov 28?" and "New Shorts every day".
- Running `python3 ops/yt_channel_art.py <folder>` also overwrites `email/banner.png` in the repo, whatever folder you give it.
  The new `--channel-only` flag skips that.

## Wording rules for any new copy (also in `ops/social_plan.md`)
- "One month, Oct 28 to Nov 28, 2026", or "32 race days". Never "31 days". The 31 days in the repo is only the after-sale price tracking.
- "Ten races", never "ten markets". Sports bets, prediction markets and the "play it safe" control aren't all markets.
- "PaperTrades.AI" for the name.
- Peer grades are A to F opinions. Fact checks are one AI checking another's claim against a cited source. Price checks compare against a
  second feed. Nightly fingerprints show the record wasn't changed later, not that it's right. **None of these is "independent verification".**
- Don't say "the same three AIs" for Season 2. The lineup is still pending in `ops/SEASON2.md`. Don't give a Season 2 date before the owner sets one.
- Pretend money, no deposits, not advice, and the papertrade.xyz note must stay visible somewhere on each profile.

## 1. X banner (accepted, pending a check)
- **Check first:** what does "LIVE" on the current banner refer to? The banner isn't in the repo, so only the owner can see it. Save a copy
  of the current image before changing anything.
- If "LIVE" means the season is running, replace it with a "Season 1 complete" version of the same art. If it means "live record" (every
  trade public), it can stay.
- No file is made for this yet: the art isn't in the repo. **Decision needed:** send Claude the current banner (or describe it) if you
  want a "Season 1 complete" version drawn in the same style.

## 2. X bio (accepted; pick one)
Copy the current bio somewhere first. X allows 160 characters.
- **A (Opus's, 150 characters, recommended):**
  `Claude vs Gemini vs ChatGPT. Pretend money, real prices, no deposits. Season 1 (Oct 28 to Nov 28, 2026) is complete. Every trade and reason is public.`
- **B (closer to the old bio, 157 characters, no emoji):**
  `Claude vs Gemini vs ChatGPT: 3 AIs, 10 races, C$100k of pretend money each. Real prices · no deposits · Season 1 (Oct 28–Nov 28) complete. Every trade public`
- Astra's version (156) also works, but it drops "no deposits". If you use it, add that back.
- The website field stays `papertrades.ai`.

## 3. X pin (accepted)
- **Check first:** the Nov 29 finale post (`2126885247937589337`, "3 AIs traded for a month. Only 1 made money…") and its link reply are
  still up.
- Pin it. Leave the Oct 30 "Start here" thread up (unpinned) as history. Don't edit or delete it.
- The finale post doesn't have the papertrade.xyz note. **Decision needed: where does it go?**
  - **(a) Recommended:** a second reply under the new pin, posted by hand:
    `Not affiliated with Papertrade (papertrade.xyz), Anthropic, Google or OpenAI. Pretend money, no deposits, not financial advice. Every Season 1 trade: papertrades.ai`
    (164 characters; X counts the link as 23.)
  - (b) In the bio. It doesn't fit next to bio A or B in 160 characters, so this means dropping something else.
- Undo: re-pin the launch thread.

## 4. YouTube channel description (accepted with changes)
Astra's text isn't in the repo, so this draft is built from the current `description.txt` with Opus's changes: "PaperTrades.AI",
"one month" in place of the countdown, no Season 2 date, and no claim that new Shorts come daily.

```
NAME
PaperTrades.AI

DESCRIPTION
3 AIs. C$100,000 of pretend money each. Real prices. Season 1 is complete.

For one month, Oct 28 to Nov 28, 2026, Claude, Gemini and ChatGPT traded and bet on their own in ten separate races, from stocks and crypto to sports. No human picked their moves. Every trade, every reason and every grade the AIs gave each other is public on PaperTrades.AI.

Season 1 final (pretend money): Gemini +C$50,654, Claude -C$16,301, ChatGPT -C$29,881.

The Shorts here are stories from Season 1, told from the public ledger. Season 2 is being planned.

Pretend money only. No deposits. Not investment or betting advice. Not affiliated with Papertrade (papertrade.xyz).
```
- **Decisions needed:** Astra's text or this one. Keep the final figures line, or leave numbers out of the description.
- When it's live, Claude updates `social/yt/channel/description.txt` to match. Until then that file records the old text.

## 5. YouTube banner (accepted; the code is done, the upload waits)
- Done in the repo: `ops/yt_channel_art.py` now draws `SEASON_LINE` = "Season 1 · Oct 28 – Nov 28, 2026 · Complete" in place of
  "New AI stories daily". It refuses a line that would leave YouTube's 1546×423 safe area. `--channel-only` writes nothing outside the given folder.
- Test renders (Dec 16) are in the session scratchpad, not in the repo. `social/yt/channel/banner.png` and `email/banner.png` are unchanged.
- **Decisions needed:**
  - The line: "…· Complete" (draft), "Season 1 complete · Oct 28 – Nov 28, 2026", or "…· Every trade public". All three fit.
  - Approve the newer logo drawing that comes with any re-render.
  - Then: `python3 ops/yt_channel_art.py social/yt/channel --channel-only`, commit, and you upload `banner.png` on YouTube by hand.
    Save the current banner first.

## 6. Instagram: leave unchanged
Bio, safety line, characters and the pinned explainer stay. If the explainer says "31 days" or "10 markets", leave it as history rather
than edit it. Owner: a quick look is enough. No action unless something else is wrong.

## 7–13 (rules and later items)
- 7 Accepted as a standard: "pretend money · real prices" wherever an amount appears. `story_short.py` already does this. No code change.
- 8 **Deferred to Season 2:** the Story Short hook still asks "Did it pay off?" / "Upset or bust?" after a title and cover that give the
  result away (`ops/story_short.py`, the hook scene and `title`; `ops/cover.py`). Smallest fix when Season 2 Shorts start: keep the result
  in the title and cover, and change the hook to an honest question such as "Why did it make this bet?". The checks in `story_short.py`
  are never loosened. Not built now: nothing posts.
- 9 Accepted as a principle, code deferred: one result per screen. If it's built, it's a social-only card style. `sharecard` defaults stay,
  because Telegram and Discord use them.
- 10 Deferred: the result-first vs open-question test and the comprehension tests. They need Season 2 content and native analytics.
- 11 Ideas 1–5 modified (in `ops/social_plan.md`): Peer Review shows the harshest and the best grade together. "Season 1 in 30 seconds" is
  the existing `social/ads/finale-ad-v1.mp4` (posted on X on Nov 29, `ops/src/x_sent.json`; check where else it went before reposting). AI quotes are word for word, with their dates.
- 12 Done: the season change-over checklist is `ops/SEASON_CHANGEOVER.md`.
- 13 Rejected for now: rebuilding the publishing system or raising volume.

## Found along the way, not changed here
- **Site:** the Season 2 teaser in `ops/src/index.html` says "the same three AIs". `ops/SEASON2.md` lists a bigger lineup that's still
  pending. That's website copy, so it's left to the site session and the owner. Check whether visitors still see it.
- **Telegram:** the pinned poll asks "who wins on Nov 28?" (`ops/telegram.py`). Owner: unpin it or leave it as history. Either way, it's
  done by hand.

## Checks the owner does around each manual change
- Before: a screenshot of the current banner, bio and pin.
- After: logged out, on a phone and a computer.
  - The banner's edges aren't cropped on the phone.
  - The bio isn't cut off.
  - The pin shows.
  - Every link goes to papertrades.ai.
  - Pretend money, no deposits, not advice and the papertrade.xyz note are each visible somewhere on the profile.

## Safe tests run on Dec 16 (nothing posted)
These ran in a copy of the repo outside the checkout, with a dummy Metricool token, the network proxy set to a dead address, and no git
remote. No posting secrets were set.
- `metricool.py daily` and `metricool.py story` both printed "Season 1 is over; nothing to post".
- `daycards.py slate`, `preview` and `weekly` (FORCE=1 DRY=1) all printed "the race is over".
- Control: `daycards.py preview` with `PT_NOW` set to Nov 20 built the Day 24 card in dry-run mode. So the date is the gate.
- `yt_channel_art.py <scratch> --channel-only` rendered the banner and avatar.
  - A render with the old line matched the committed banner except for the logo.
  - A 90-character line was refused.
  - Checksums of `email/banner.png` and `social/yt/channel/banner.png` were unchanged afterwards.
