# PaperTrades.AI business card: the agreement record (Claude and Gemini, Nov 29, 2026)

Owner's request: the best business card we can make, [founder initials] as founder, 100% agreed by Claude and Gemini, no forced agreements.
ChatGPT was not part of this one (the owner asked for Gemini).

Result: **both agree with 100% of the card.** Gemini, round 4: "I AGREE WITH 100% OF THE CARD." Claude agrees as well.
Four rounds (ops/review/card-r1.json to card-r4.json). Each concept was written independently first (CLAUDE_R1.md was
committed before Gemini answered round 1 and was not shown to it).

Nobody conceded to finish: every change of mind below came with a reason one side showed the other (a render, a measurement
or a primary source). Both changed their minds on several points (the last column says who moved and why), and one point
(the minus signs) was settled by a measurement that showed both already wanted the same thing.

| # | Element | Claude R1 | Gemini R1 | Agreed | Who moved, and why |
|---|---------|-----------|-----------|--------|--------------------|
| 1 | Idea | "Screen and paper": dark front, cream back | Premium dark-mode pass | Dark-mode card, both sides | Claude, after seeing both backs rendered side by side |
| 2 | Front | Wide lockup + CLAUDE · GEMINI · CHATGPT line | Stacked logo alone | Stacked logo alone | Claude: robot faces ~50 % bigger, one emblem |
| 3 | Front size | 74 mm wide lockup | 45 mm wide | 37 mm tall (35.8 mm wide), centred | Gemini: at 45 mm it was 46.5 mm tall and broke the safe area (render with safe lines) |
| 4 | Back colour | Cream #F2E9D8 | Flat dark #121210 | Flat rich black | Claude: the dark back looked premium and on-brand; cream looked like a document |
| 5 | Spot UV | Arrow + robot faces | Arrow + ".AI" | Visible arrow + ".AI" only ("green = gloss") | Claude: one clear rule |
| 6 | Paper | 32 pt, soft-touch, painted green edges, square corners | Same, duplexed, no foil | 32 pt duplex, soft-touch both sides, edges PANTONE 2412 C, square, no foil | Same idea from both |
| 7 | Green ink | Pantone 7479 C (unsure) | Pantone 2412 C | PANTONE 2412 C | Claude: Google's own Android brand page says "PMS 2412C" for #3ddc84 (primary source; Wikipedia says 7479 C) |
| 8 | Rich black | C60 M40 Y40 K100 | Same | Same; front halo from FOGRA39 #13201A (C80 M56 Y68 K86) to it | Gemini's R1 spec, made printable |
| 9 | QR colours | Dark on cream | Cream on dark, no box | Dark modules on a 22 mm cream tile | Gemini: the light-on-dark QR failed both OpenCV decoders |
| 10 | QR content | ?utm_source=card | Bare URL | https://papertrades.ai/?utm_source=card | Gemini: card scans become countable in GoatCounter |
| 11 | QR finish | Matte | Spot UV on modules | Matte, no UV | Gemini: gloss glare can spoil scans |
| 12 | QR modules ink | Not specified | K100 | K100 only, overprinting the tile | Claude took Gemini's prepress fix |
| 13 | QR tile corners | 11.5 % of the tile | The robots' exact radius | 1.91 mm (the robots' radius) | Claude: also keeps the quiet zone intact |
| 14 | Name | [founder initials], Mono SemiBold 15 pt | [founder initials], Mono Bold 11 pt | [founder initials], Mono SemiBold 13 pt, cream | Both moved: 11 pt looked smaller than the tagline |
| 15 | Title | Founder, Mono 7.5 pt | Founder, Sans Condensed 7 pt muted | Gemini's | Claude |
| 16 | Tagline | none | "Three AIs, Pretend Money, No Deposits." 8 pt | Same words, 7.5 pt | Claude took the tagline; Gemini the size |
| 17 | Website | PaperTrades.AI | papertrades.ai | PaperTrades.AI | Gemini: the owner's naming rule |
| 18 | Handles | @PaperTradesAI (X · YouTube · Telegram) | X / YouTube: @PaperTradesAI | "@PaperTradesAI on X · YouTube · Telegram" | Gemini: Telegram costs no extra line; "on" added by Claude in R3 |
| 19 | Left out | Discord, Instagram, Toronto, phone | Same + Telegram | Discord, Instagram, Toronto, phone | — |
| 20 | Season 1 line | Dark ticker band with arrows | Coloured names, "Season 1 Profit:" | "SEASON 1 · TOTAL PROFIT, TEN RACES"; Gemini +C$50,654 · Claude −C$16,301 · ChatGPT −C$29,881, coloured | Claude took the colours; Gemini took the clearer header, the minus signs and "·" |
| 21 | Signs | True minus | (R3: asked for them) | U+2212 minus, U+002B plus, both 1.101 mm wide | Settled by measurement (both wanted the same) |
| 22 | Disclaimer | In the ticker | 5 pt, the full sentence | "Not investment advice. Not a broker or exchange. No accounts, no token." 5.5 pt | Gemini: 5.5 pt and no repeats of the tagline |
| 23 | Small text | Muted tints | Paper white for tiny text | Under 7 pt = paper white (no ink), except the two-ink Season 1 colours | Both: Gemini's principle, Claude's threshold |
| 24 | Prepress | — | Rich black, outlines, PDF/X-4 | + 0.1 mm C/M/Y choke, 0.06 mm spreads, FOGRA39 intent, UV only where visible, UV as its own file | Gemini confirmed every detail |
| 25 | Glow raster | 600 ppi | 300 dpi | 600 ppi, dithered | Gemini |
| 26 | Versions | Press + plain | Press | Press (2412 C) + plain CMYK + UV mask + proof | Gemini |

Facts on the card, checked: hello@papertrades.ai, papertrades.ai and the handles are the site's own public ones; the Season 1
totals add up from the per-race finals at one USD/CAD rate (1.424 to 1.425; rounding); the QR decodes from the press PDF.
