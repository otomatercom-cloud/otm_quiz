# Otomater Quiz MCQ

Animated public MCQ quiz, rendered directly from Odoo (same pattern as
`otm_webinar_deck` and `otm_onam_word_search` — no separate hosting, no
CORS, install and share the link).

## Install

```
python odoo-bin -c <conf> -d <db> -i otm_quiz --stop-after-init
```

Requires `openpyxl` on the server for the bulk question upload (usually
already present; if not: `pip install openpyxl`).

On first install, it seeds one ready-to-use sample quiz — **Sample
Aptitude & GK Quiz** (slug `sample-aptitude-gk`) — with 20 real MCQs
covering logistics, HR, accounting, and reasoning, plus three score bands
(0–40% Keep Practicing, 40–70% Good Effort, 70–100% Excellent Score), so
you can see the whole flow working immediately at `/quiz/sample-aptitude-gk`.

## Set up a quiz

**Quiz MCQ → Quizzes → New**
- Name, Slug (e.g. `commerce-2026`), Title, Subtitle, Logo
- **Submit Animation** toggle — on/off, controls the confetti-burst effect
  on the result screen
- **Result Valid For (days)** — used to compute "Valid Until" on each result
- **Time Limit (minutes)** — 0 = no limit. Once the student starts, a
  countdown shows on the quiz screen; hitting zero auto-submits whatever
  is answered so far.
- **Max Attempts per Phone** — 0 = unlimited. Checked both before the quiz
  starts (so a repeat student sees this immediately) and again on submit
  (server-enforced either way).
- **Availability Window** — Start Date / End Date. Outside this window the
  public page shows "hasn't opened yet" / "has closed" instead of the quiz,
  and submission is rejected server-side even if someone already has the
  page open.
- **Score Bands** tab — set percentage ranges with a label and message,
  e.g. `0–40 → "Keep Practicing"`, `70–100 → "10% Scholarship Earned!"`

Then either:
- Add questions one at a time via the **Questions** smart button, or
- Click **Bulk Upload Questions** in the header and upload an Excel file
  with columns: `Question, Option A, Option B, Option C, Option D, Correct`
  (Correct = A/B/C/D). First row is treated as a header.

The **Public Link** field on the quiz form shows the live URL:
```
https://anjion.otomater.com/quiz/commerce-2026
```

## Access

Only users in the **Quiz: Admin** group can see the backend menu or edit
anything. The public `/quiz/<slug>` page and its APIs stay reachable by
anyone with the link.

## What happens on submit

- Student's Name, Phone, Place, Email are captured before results are shown
- Score/percentage computed server-side (correct answers are never sent to
  the browser before submission)
- A registration ID is generated (`REG00001`, ...) and a matching score
  band is picked based on the percentage
- The attempt is synced into Custom Leads (matched by phone number, same
  as `otm_kit_access`) so every quiz taker becomes a lead automatically
- Every attempt + its per-question answers are viewable under
  **Quiz MCQ → All Attempts**, or from a specific quiz's **Attempts**
  smart button

## Note

I built and syntax/logic-validated this against your `erp_tooling`
checker (`validate_odoo19_module.py --strict` and `check_forward_refs.py`
both come back clean), but I don't have a live Odoo 19 instance to
actually install it in this environment — worth a test install on a dev
database before pointing real traffic at it.

One gap worth knowing about in `check_forward_refs.py`: it only flags
`ref="xmlid"` attributes, not the `%(xmlid)d` interpolation pattern used
inside a button's `name` attribute (e.g. smart buttons opening another
action) — that's the exact pattern that broke `otm_webinar_deck`'s install
twice, and it slipped past this checker silently on this module too until
I caught it by hand. Worth extending the checker's ref_pattern regex to
also match `%\([a-zA-Z_][a-zA-Z0-9_.]*\)[ds]` if you want that class of
bug caught automatically going forward.
