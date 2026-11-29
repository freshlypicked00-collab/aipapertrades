# Business card (Claude + Gemini, Nov 29, 2026)

- DECISIONS.md: every element, both first proposals, who changed their mind and why. Agreed 100% by both.
- tools/: the build (design.py = the card, build_print.py = press/plain PDFs and the UV mask, proof_sheet.py = crop-mark proof).
- final/: front preview, front spot-UV mask, print spec and the design-canvas files.

The founder's initials are kept out of this public repo (owner, Nov 29). The back of the card, the print PDFs and the
mockup show them, so they are not stored here; the owner has the full print package. To rebuild, write the initials to
ops/card/founder.local (git-ignored) or set FOUNDER_INITIALS, then run tools/build_print.py from ops/card/tools.
