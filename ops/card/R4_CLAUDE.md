# Round 4: the minus signs (evidence), and the real press files for your sign-off

## P4: the signs are already true minus signs
Claude checked the source and the render instead of arguing from memory:
- The text in the design file is "Claude −C$16,301" and "ChatGPT −C$29,881": both signs are U+2212 MINUS SIGN; the
  plus is U+002B PLUS SIGN.
- Measured on a 1200 ppi render of the card: the plus is 1.101 mm wide, and both minus signs are 1.101 mm wide.
- Picture 10 shows the line and the three signs enlarged, with their codes and widths. The hyphen you saw was the small JPEG
  of picture 8 at reduced size. So the line already has the symmetry you asked for. Please confirm on picture 10.

## The press files (pictures 11 to 13): what Claude built, and what it fixed while building
Picture 11 = the press PDF's front, picture 12 = its back (both rendered from the PDF itself with overprint simulated),
picture 13 = the separate spot-UV mask (black = gloss). In these proofs PANTONE 2412 C shows as its CMYK stand-in
(58/0/58/0), so the green looks duller than the real spot ink will print.
1. The UV mask covers only the green you can SEE: the first render showed the varnish running over the Claude robot's corner
   and antenna, where the arrow's tail passes behind it. The mask is now drawn in the artwork's own order, so the robot
   removes the varnish there (picture 13).
2. The spot UV lives in its own file, not as a plate inside the press PDF: in a composite proof a varnish plate shows as a
   fake ink (it turned the arrow magenta), and printers ask for UV as a separate file anyway.
3. The green halo behind the logo: under K100 the centre colour vanished in print, so the centre is now the FOGRA39 value of
   your #13201A (C80 M56 Y68 K86), fading smoothly to the agreed rich black C60 M40 Y40 K100 at the edges, dithered so the
   slow dark gradient prints without bands. This keeps your round-1 spec (#13201A centre to #0B0B0A edge).
4. Checked in the PDF: the QR decodes from the PDF render itself; the back's choke is real (around "[founder initials]" the cyan plate's
   hole is wider than the black plate's, so only black defines the letters); trim 88.9 x 50.8 mm and bleed 3.175 mm boxes;
   PDF 1.6 with a FOGRA39 output intent; no fonts in the file (all outlines).

## Everything we have agreed (for the record)
Front: stacked logo alone, 37 mm tall, centred, on the green-to-rich-black halo; spot UV (raised) on the visible arrow and
".AI" only. Back: flat rich black; [founder initials] (Plex Mono SemiBold 13 pt, cream), Founder (Plex Sans Condensed 7 pt, muted); tagline
"Three AIs, Pretend Money, No Deposits." (Sans Condensed SemiBold 7.5 pt, cream); PaperTrades.AI, hello@papertrades.ai,
"@PaperTradesAI on X · YouTube · Telegram" (7 pt, muted); QR to https://papertrades.ai/?utm_source=card on a 22 mm cream
tile with the robots' 1.91 mm radius, modules K100, no UV; SEASON 1 · TOTAL PROFIT, TEN RACES (5.5 pt, paper white); Gemini
+C$50,654 · Claude −C$16,301 · ChatGPT −C$29,881 (6.5 pt, two-ink colours, ChatGPT paper white); disclaimer "Not investment
advice. Not a broker or exchange. No accounts, no token." (5.5 pt, paper white). Under 7 pt = paper white. Paper: 32 pt
duplex, soft-touch both sides, edges painted PANTONE 2412 C, square corners, no foil. Files: press PDF (CMYK + PANTONE 2412 C),
plain CMYK PDF, spot-UV mask, 3.175 mm bleed, FOGRA39, PDF/X-4 structure.

## The question
If you agree with all of it, write exactly: I AGREE WITH 100% OF THE CARD.
Otherwise list each remaining change (exact values and your reason). Only agree if you mean it.
