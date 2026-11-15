# Get a job — brand direction

## The idea

**Less paperwork. More possibility.** A personal application workspace that takes care of repeat typing so people can focus on their next move. The product is a capable, calm companion. It should feel useful before it feels clever.

Keep **Get a job** as the product name for this first direction. The lowercase wordmark **get a job.** gives the blunt name a little confidence; the surrounding language should always feel supportive. This is a design direction, not a naming or trademark clearance.

## Positioning and promises

- Fill applications from facts, answers and documents the person has saved.
- Explain what was filled, kept, left blank or needs review.
- Keep the person in control. The app never submits an application.
- Store saved information on the person's computer. Do not claim that data never leaves it: filling employer forms transmits values and attachments, and optional cover-letter generation sends the disclosed evidence to Anthropic.
- Do not promise interviews, offers, ATS scores, universal site support or invented time savings.

## Visual identity

The existing paper-and-ink direction becomes warmer and more distinctive. A rising arrow represents the next move. Its rounded tile and readable serif wordmark form the signature; use the arrow alone for a favicon. The small vermilion disc is retained as an editorial accent.

| Role | Light | Dark | Token |
| --- | --- | --- | --- |
| Workspace | `#F6F4EF` | `#191B1B` | `--page` |
| Paper | `#FFFEFA` | `#222524` | `--sheet` |
| Primary ink | `#282F2C` | `#F2F1E8` | `--ink` |
| Secondary ink | `#505B54` | `#C1C9BF` | `--ink-2` |
| Vermilion | `#AE412B` | `#F0A082` | `--sun` |
| Primary action | `#AD422D` | `#EB9B7E` | `--button` |
| Action text | `#FFFEFA` | `#251F1B` | `--on-button` |

Display type uses the local Iowan Old Style / Palatino / Georgia stack. UI type uses Segoe UI / system sans-serif. No web-font requests. Use generous spacing, quiet borders, 14px panel corners and 44px minimum controls. Reserve the paper shadow for the decorative illustration.

## Voice

Friendly, direct and quietly optimistic. Use “you” and practical verbs. Small moments of personality belong in introductions; controls and error states should stay literal.

| Place | Example |
| --- | --- |
| Welcome | Big possibilities. Less paperwork. |
| Product line | A little less application. A little more possibility. |
| Primary action | Open application |
| Control promise | You review. You submit. |
| Setup | A little prep goes a long way. |

Avoid scolding language, urgency tactics, “AI magic,” hustle slogans and unsupported outcome claims.

## Product hierarchy

1. **Apply** is the default destination. One primary action opens a real application.
2. **Applications** and **Cover letters** support the current search.
3. **Profile**, **Documents** and **Saved answers** are reusable essentials.
4. The first-use view explains the three-step flow and links directly to preparation screens. It contains no fabricated progress counters or completion claims.
5. Once an application opens, the functional field report takes priority over the welcome content.

## Accessibility and implementation

- Navigation has visible labels, local decorative icons and `aria-current` on the active link.
- A keyboard skip link targets the main region. Focus indicators remain visible.
- Status words and icons accompany color; colors alone never communicate results.
- Mobile navigation wraps into two rows instead of hiding destinations in horizontal overflow.
- Honor OS light/dark mode and reduced motion. Use `data-theme` only for explicit overrides or isolated QA.
- All application colors and font sizes live in `frontend/src/theme/tokens.css`; the favicon mirrors the mark's light colors.
- Preserve routes, API calls, matching rules, form validation and the no-submit behavior during this visual pass.

See the [design screenshots and verification notes](design/README.md).
