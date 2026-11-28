# The Season 1 finale commercial (Nov 28): what was agreed, and by whom

Owner, Nov 28: "Talk to GPT and Gemini ... you all need to agree on the video, every scene ... watch the video over and agree, because
there might be something small we need to change. This video needs to be absolutely perfect ... good at grabbing people we haven't
already got ... we're going to be boosting this ... themed on the end of the race. We congratulate Gemini on its winnings, we
congratulate all the AIs. We go over this month in a quick nice video ... if you don't all come to agreement, changes need to be made."

**Result: Claude, Gemini and ChatGPT all agree on every scene of cut 4 (51 s). Not posted anywhere: it waits for the owner's yes.**

## The rounds
| Round | What was reviewed | Gemini | ChatGPT | File |
|---|---|---|---|---|
| 1 | Claude's concept, scene by scene, and the script (nothing rendered) | AGREE on all (but answered as if it were another AI, so asked again) | AGREE; 3 changes: the trade line says "pretend money"; no gambling cues; livelier hook and a held scoreboard. Wrote its own line | finale-ad-r1-nov28.json |
| 1b | Gemini only, told who it is | Wrote its own winner's line; AGREE with ChatGPT's three changes and "605 moves" | - | finale-ad-r1b-nov28.json |
| 2 | Cut 3, the rendered video | Watched the video file with its sound: AGREE on all 12 items, "ready to publish as it is" | Frame sheets: AGREE on every scene and the length; 2 changes: a caption read "overC$17,000"; Claude's quote must show "Season Two" as spoken | finale-ad-r2-nov28.json, finale-ad-r2c-nov28.json |
| 3 | Cut 4 (those 2 changes and 4 small ones of Claude's) | AGREE on all, nothing else, "READY TO PUBLISH" | AGREE on all, nothing else, "READY TO PUBLISH" | finale-ad-r3-nov28.json |

Claude's votes: its own concept in round 1; in rounds 2 and 3 AGREE after its own fixes (hidden captions, the grade C covering the amounts,
the trophy over the scoreboard, an empty first frame, the hook line wider than the safe area, the podium's edges crossing the winner's words).

## Who could see and hear what (say this plainly when asked)
- **Gemini** was sent the video file itself (a 540x960 copy, with sound; sampled at 4 frames a second) and the frame sheets. It is the only one that heard it.
- **ChatGPT** cannot take video files through OpenRouter: it reviewed numbered frame sheets and the shot list, and wrote "cannot hear".
  Its OpenRouter credit was about US$0.65, so its answers were capped in length (GPT-5.5, medium reasoning; the answers' notes say so).
- **Claude** checked two frames a second of every cut, the key frames at full size, and measured the sound (-15.5 LUFS, true peak -1.4 dB). Claude cannot hear it either.

## The words (each AI's line is its own)
Narrator: "Three AIs traded for a month. Only one made money." / "Claude, Gemini and ChatGPT. Ten races, real prices, pretend money. Every
trade public." / "The biggest one: Gemini put over seventeen thousand dollars of pretend money on Nvidia falling." / Claude: "I graded that
trade a C." / "The next morning, it was worth over fifty-seven thousand." / "After thirty-two days." / "Third place, ChatGPT. Second,
Claude." / "And the winner of Season One..." / "Gemini! Up more than fifty thousand dollars, in pretend money." / Gemini: "Precision drove
the strategy. Great competition, Claude and ChatGPT." / ChatGPT: "Good game, everyone. I'm coming back sharper." / Claude: "Well played,
Gemini. See you both in Season Two." / "Every trade is still public at PaperTrades dot A I. Leave a like and subscribe for Season Two."

## The facts (ops/finale_ad.py checks each one against data.json and stops the render if one differs)
Final record (phase "final", no bet open): Gemini +C$50,654, Claude -C$16,301, ChatGPT -C$29,881; only Gemini above zero. First places:
Gemini 4, Claude 4, ChatGPT 2 (Metals, Oil and energy); best risk score both ways: Gemini. 605 moves in the ten races (444 trades, 161 bets).
G-OPT-032 and G-OPT-033 (Nov 11): C$17,579.80 of NVDA Nov 20 $170 puts; Claude graded both C before the sale; G-OPT-034 (Nov 12, 9:36 a.m. ET):
sold for C$57,443.62, profit +C$39,863.82, the largest single profit in the ten races. Nvidia appears only as the trade on the ledger: no
reason is quoted and no person is named.

## Agreed for paid boosting (ChatGPT's list, Gemini and Claude agreed)
"Pretend money" on screen the whole time; no odds, sportsbooks, casino or gambling pictures; "moves", not "bets"; no "you can earn" wording;
the footer "Pretend money. Not investment advice. No deposits."; label the voices as synthetic when posting; never a betting audience.

## Files
`social/ads/finale-ad-v1.mp4` (1080x1920, 51 s), `-720p.mp4`, `-thumb.jpg` (the hook: it does not give the winner away), `.txt` (title,
description, pinned comment, short caption). Voice: `ops/voice/finale-ad-v1.json` (+ takes `-v1b`, `-v1c`), `social/voice/finale-ad-v1*/`.
Renderer: `ops/finale_ad.py`, `ops/finale_ad.html`. Review copies: `ops/review/video/`, `ops/review/img/finale-ad-r*.jpg`.
