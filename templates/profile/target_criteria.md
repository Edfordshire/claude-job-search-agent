<!-- template: unfilled -->
# Target Criteria

> This is the file the agent uses to score every job posting. Edit it freely — changes take effect on the next run.
>
> Run `/job-setup` in Claude Code to fill this in by conversation instead of by hand.
>
> Everything below is a **placeholder example** written for an imaginary candidate. Replace all of it with yours. Vague criteria produce a vague, generalist job list, which is exactly what this system exists to avoid.

---

## Settings

> The agent reads these values directly. Change the numbers, keep the key names.

```yaml
# How many roles you want to see. The agent ranks everything it finds
# but surfaces only the best ones, so a run is a short list you actually read.
daily_max: 10          # most roles surfaced in one run
weekly_max: 20         # most roles surfaced in any rolling 7 days

# How the overall score is built from your two sub-scores.
# Raise fit_weight if you want realistic matches; raise target_weight
# if you would rather see the roles you want and fight for them.
fit_weight: 0.5
target_weight: 0.5

# How far the tailoring skill may go when rewriting your resume.
#   conservative — never changes a job title; reorders bullets and lightly
#                  aligns wording. What you send is what you wrote.
#   balanced     — adjusts titles where the level and domain words defensibly
#                  map to the work you did; rewrites bullets in the JD's
#                  vocabulary. Recommended.
#   aggressive   — retitles every role to mirror the JD wherever the work
#                  supports it. Maximum ATS keyword coverage.
tailoring_mode: balanced

# When a surfaced role gets documents generated automatically.
auto_tailor_min_overall: 8               # with no intro path
auto_tailor_min_overall_with_intro: 7    # when a named warm intro exists
```

---

## Part 1 — Fit: what you're good at

> Scored from `resume_master.md` and `voice_and_context.md`. This answers **"could you do this job, and would a recruiter believe it from your resume?"**
>
> You don't write the Fit score yourself. You write the raw material here so the agent scores it consistently.

### Years of Experience

- **Have:** _[N] years, plus [any degree in progress and its completion date]_
- **Best fit:** roles asking for _[N–N]_ YoE
- **Stretch but okay:** _[N–N]_ YoE
- **Skip:** _[N]_+ YoE required, or _[N]_– YoE

### Your demonstrated strengths

> The three to six things your resume actually proves. Be honest — this is what the Fit score is built on, and inflating it just produces documents that fall apart in interviews.

_Examples of the right shape — replace with yours:_

- _Owning a P&L, with the outcome you delivered_
- _Scaling a team or function through a specific growth stage_
- _A functional specialty you'd be asked about in an interview (pricing, forecasting, onboarding)_
- _A thing you built end to end, and what it did_
- _The industry where you have the most pattern recognition_

### Domains where your background is a real advantage (+1 to Fit)

_The industries where your background is a genuine edge, not just an interest:_

- _Industry you worked in_
- _Adjacent industry where the same problems appear_
- _A market or geography you know unusually well_

---

## Part 2 — Target: what you actually want

> This answers **"do you want this job?"** — independent of whether you'd get it. Kept separate from Fit on purpose: the roles you can obviously get and the roles you actually want are rarely the same list, and collapsing them into one number hides that.

### Role Archetypes (any of these counts as a match)

> Two to four is the sweet spot. One is too narrow to fill a pipeline; five means you haven't decided.

_Name each archetype and define its boundaries, so the agent can tell a match from a near-miss:_

1. **_[Archetype one]_** — _which titles count, at what kind of company, and which seniority variants to include._
2. **_[Archetype two]_** — _same._
3. **_[Archetype three]_** — _same._

### Seniority Range

- **Sweet spot:** _[the level you're targeting]_
- **Acceptable:** _[the range you'd consider, floor to ceiling]_
- **Reject:** _[too junior], [too senior], [anything you'd decline on level alone]_

### Company stage and type you're aiming for

> Rank these. A Series B role and a FAANG role can score identically on Fit and be nowhere near each other on Target.

1. _[your first-choice stage and type]_
2. _[second choice, and the condition that makes it work]_
3. _[third choice, and the condition that makes it work]_

### Geography

> The tailoring skill also uses this list to decide whether it may set your resume's header location to the job's city. It only does that for geographies you list here.

- **Primary:** _[city, and your work authorization there]_
- **Secondary:** _[other cities or remote regions you'd take today]_
- **Open with relocation support:** _[cities you'd move to for the right role]_
- **Skip:** anywhere not listed, unless the fit is exceptional

### Compensation Floor

- Total comp expectation: _[your number]_. Use this as a filter signal only — do **not** reject roles that don't disclose comp, since many strong ones don't.

### What you're deliberately moving away from

> As useful as what you want. Roles that look adjacent to your history but that you don't want next.

- _[a function you've done and don't want more of]_
- _[a role shape that looks like your history but points backwards]_

---

## Hard Deal-Breakers (auto-reject, Overall → 0)

- Requires work authorization you don't have
- _[a role type you would never take]_
- _[a language, certification, or credential requirement you can't meet]_
- _[anything you'd decline even at a dream company]_

---

## Scoring

Every posting gets three numbers.

### Fit Score (1–10) — can you do it, and does your resume show it?

Scored against Part 1 and `resume_master.md`.

| Score | Meaning |
|-------|---------|
| 9-10 | Your resume reads like it was written for this posting. Every core requirement has direct evidence. |
| 7-8 | Strong. Most requirements have direct evidence; one is adjacent rather than exact. |
| 5-6 | Credible with a story. You'd need the cover letter to bridge a real gap. |
| 3-4 | A stretch. A recruiter screening on paper would likely pass. |
| 1-2 | No honest path from your resume to this role. |

Add +1 (capped at 10) when the role sits in one of your advantage domains.

### Target Score (1–10) — do you want it?

Scored against Part 2. Ignore whether you'd get it.

| Score | Meaning |
|-------|---------|
| 9-10 | You'd cancel plans to interview for this. Archetype, stage, and geography all land. |
| 7-8 | Genuinely want it. One dimension is off — the city, the stage, the exact function. |
| 5-6 | Would take the call. Wouldn't chase it. |
| 3-4 | Only for the right comp or the right team. |
| 1-2 | Adjacent to your history but not where you're going. |

### Warm-Intro Boost

Applied to the Overall score. Take the **highest** applicable boost — do not stack.

| Boost | Path |
|-------|------|
| +3 | Tier 1 VP+/Director-level direct contact at the company |
| +3 | Tier 2 super-connector with an explicit intro line into this company |
| +2 | Tier 1 mid-level direct contact (PM, Manager, Senior PM) |
| +1 | Tier 1 junior direct contact |
| +1 | Tier 2 broad-network connector (universal fallback) |
| +1 | Tier 1 contact at a related or parent company |
| +0.5 | Tier 3 affiliation match only (alum likely present; confirm on LinkedIn first) |
| 0 | No warm path identified |

### Overall

```
Overall = (fit_weight × Fit) + (target_weight × Target) + intro_boost
```

Capped at 10. A triggered deal-breaker sets Overall to 0 regardless of the sub-scores.

The Overall score decides what gets surfaced and what gets tailored. The sub-scores are what you read.

### Quadrant label

Every surfaced role also gets a label, from the two sub-scores:

| Label | Condition | What it means |
|---|---|---|
| **Core** | Fit ≥ 7 and Target ≥ 7 | Apply. This is the list you're building. |
| **Stretch** | Fit < 7 and Target ≥ 7 | You want it and your paper is thin. Do not apply cold — use the intro path or don't bother. |
| **Safety** | Fit ≥ 7 and Target < 7 | You'd probably get it. Decide whether you want it before spending a day on the application. |
| **Skip** | Fit < 7 and Target < 7 | Logged, not surfaced. |

If your list is all Safety, your target criteria are too conservative. If it's all Stretch, either the criteria are unrealistic or the resume is underselling you — and the second one is fixable.
