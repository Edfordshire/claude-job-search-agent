<!-- template: unfilled -->
# Target Criteria

> This is the file the agent uses to score every job posting. Edit it freely — changes take effect on the next run.
>
> Run `/job-setup` in Claude Code to fill this in by conversation instead of by hand. The example values below are from an MBA candidate targeting AI PM / Strategy / GTM roles. **Replace all of them with yours.** Vague criteria produce a vague, generalist job list, which is exactly what this system exists to avoid.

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

- **Have:** 7 years pre-MBA, MBA graduating 07/2026
- **Best fit:** roles asking for 5–8 YoE
- **Stretch but okay:** 8–10 YoE
- **Skip:** 10+ YoE required, or 0–3 YoE

### Your demonstrated strengths

> The three to six things your resume actually proves. Be honest — this is what the Fit score is built on, and inflating it just produces documents that fall apart in interviews.

- P&L ownership and turnaround (reversed a loss-making unit to profit)
- Scaling operations at a startup through hypergrowth (10 → 1,000+ people)
- Pricing and commercial strategy
- Building an agentic AI workflow end to end
- Strategy consulting in financial services

### Domains where your background is a real advantage (+1 to Fit)

- Logistics / supply chain
- Consumer / CPG
- Financial services / fintech
- Emerging markets
- VC / investment workflows

---

## Part 2 — Target: what you actually want

> This answers **"do you want this job?"** — independent of whether you'd get it. Kept separate from Fit on purpose: the roles you can obviously get and the roles you actually want are rarely the same list, and collapsing them into one number hides that.

### Role Archetypes (any of these counts as a match)

> Two to four is the sweet spot. One is too narrow to fill a pipeline; five means you haven't decided.

1. **AI Product Manager** — PM roles at AI-native companies, or AI-focused PM roles at established companies. Includes Senior PM, Principal PM, Group PM.
2. **Strategy** — corporate strategy, BizOps, Chief of Staff, strategic finance at high-growth tech.
3. **GTM** — go-to-market lead, GTM strategy, head of revenue/commercial, GTM PM, head of growth, founding GTM at early-stage companies.

### Seniority Range

- **Sweet spot:** Senior Manager / Senior PM / Principal-track / Director (post-MBA)
- **Acceptable:** PM II → Director
- **Reject:** Junior PM, Associate PM, VP+ requiring 10+ YoE, C-suite

### Company stage and type you're aiming for

> Rank these. A Series B role and a FAANG role can score identically on Fit and be nowhere near each other on Target.

1. Series B–D AI-native companies
2. Pre-seed to Series A, if the role is founding-team scope
3. Large tech, only for a genuinely senior product or strategy role

### Geography

> The tailoring skill also uses this list to decide whether it may set your resume's header location to the job's city. It only does that for geographies you list here.

- **Primary:** New York, NY (US citizen)
- **Secondary:** Remote US, San Francisco Bay Area
- **Open with relocation support:** London, Paris, Singapore
- **Skip:** anywhere not listed, unless the fit is exceptional

### Compensation Floor

- Total comp expectation: $180K+ base for post-MBA roles. Use this as a filter signal only — do **not** reject roles that don't disclose comp, since many strong ones don't.

### What you're deliberately moving away from

> As useful as what you want. Roles that look adjacent to your history but that you don't want next.

- Pure finance roles
- Operations roles with no product or strategy scope

---

## Hard Deal-Breakers (auto-reject, Overall → 0)

- Requires work authorization you don't have
- 100% individual-contributor sales roles with no strategy or product component
- Roles requiring fluency in a language you don't speak
- _Add anything you'd decline even at a dream company_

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
