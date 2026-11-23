# LoadAndDuty design

From the logo: two rising route lines (signal orange) and an amber dot on near-black.

| Token | Value | Role |
|---|---|---|
| ink | #18171C | header, hero, result card, footer |
| signal | #FF5236 | graphics only (logo, route lines, active marks) |
| signal-ink | #C2381F | links and buttons on light backgrounds (4.5:1+) |
| amber | #FFA514 | the dot: focus ring, result accent, notices |
| paper | #F2F3F5 | page background |
| card | #FFFFFF | panels, tables |

- System font stack, no web fonts; CSS inlined into every page; no images except inline SVG.
- Calculator layout: inputs panel left, dark sticky result card right (stacks on mobile).
- Every tool shows its rule, source and "last checked" date, and an estimate disclaimer.
