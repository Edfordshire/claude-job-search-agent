<!-- template: unfilled -->
# Warm Network

> The agent scans this file for every job posting to find warm-intro paths.
> Three tiers, ranked by strength:
> 1. **Direct Contacts** — people who work AT a company you'd apply to
> 2. **Super-Connectors** — people who can broker intros into many companies at once (investors with portfolios, well-networked operators)
> 3. **Affiliation Signals** — organizations that produce useful alumni networks (no specific named person)
>
> **Quality beats quantity.** A short, accurate list beats a sprawling stale one.
>
> **Start with Tier 2.** Most people fill in Tier 1 and stop, but a single super-connector — an investor, a well-networked operator, an advisor — opens dozens of companies at once and is usually the highest-leverage entry in this file. If you know one investor who will make intros, that relationship can reshape the whole search. Run `/job-setup` and it will walk you through finding them.
>
> **Only list people who have actually offered.** An assumed intro scores the same as no intro and wastes a slot in your ranking.
>
> **Strength scale (applies to all tiers):**
> - `A` = would reach out today; owes you a favor or is a close friend
> - `B` = warm acquaintance; would respond to a thoughtful note
> - `C` = mutual connection; would need a re-introduction

---

## Tier 1 — Direct Contacts

> People who work AT a specific company you'd apply to. The agent matches `Current Company` (and `Prior Companies`) against each job posting.

| Name | Current Company | Title | Prior Companies | Schools | Strength | Notes |
|------|-----------------|-------|-----------------|---------|----------|-------|
| _A. Example_ | _[Company]_ | _Senior PM_ | _[prior employer]_ | _[their schools]_ | _A_ | _How you know them, and how recently you spoke_ |

> _Delete the example row once you add real entries._

**Boosts the agent applies:** VP / Director / Head → +3 · mid-level (PM, Manager, Sr PM) → +2 · junior → +1 · contact who *used* to work there → +1.

---

## Tier 1b — Companies where you have a contact but haven't named them yet

> Until a name and title are filled in, the agent applies only a conservative +1 boost. The +2 and +3 boosts require a named person and their seniority.

| Company | Careers page | Contact name | Title | Strength | Boost applied |
|---------|--------------|--------------|-------|----------|---------------|
| _Acme_ | _https://acme.com/careers_ | _TBD — fill in_ | _TBD_ | _TBD_ | +1 (provisional) |

---

## Tier 2 — Super-Connectors

> People who have **explicitly offered to make intros** — investors, well-connected operators, advisors. These are often as valuable as a Tier 1 contact because they cover dozens of companies at once.
>
> **Intro Scope** is the key field — what universe of companies can this person open?
> - `Portfolio: <Fund Name>` — the agent matches the job's company against that fund's portfolio (general knowledge, flagged as "likely portfolio match — confirm")
> - `Specific: A, B, C` — an explicit list of companies they've said they'll intro to
> - `Broad: <description>` — an open network across some domain or geography; the agent flags it as a universal fallback

| Name | Their Org & Role | Intro Scope | Strength | Last Contacted | Notes |
|------|------------------|-------------|----------|----------------|-------|
| _R. Patel_ | _Foo Ventures — Partner_ | _`Portfolio: Foo Ventures`_ | _A_ | _2026-04-15_ | _Offered to intro to any portfolio company; ask with a specific, short request_ |
| _S. Kim_ | _Senior PMM at Acme — close friend_ | _`Broad: NY tech operators`_ | _A_ | _add date_ | _Also list her current company above as a Tier 1 contact_ |

**If a connector gives you an explicit list of companies**, paste it as a table right under their row and mark it "confirmed `Specific:` list." Confirmed lists get the full +3 with no "confirm portfolio" caveat, and the agent should rank those postings at the top.

> **How to use this table well:**
> - Add only people who have **actually said** they'll make intros. Aspirational connectors don't belong here.
> - For investors, name the fund explicitly so the agent can match portfolio companies.
> - For broad networks, describe the network's shape ("operators at Series A–C fintechs"), not just "lots of people."
> - Keep `Last Contacted` current so you don't burn the same connector with back-to-back asks.

---

## Tier 3 — Affiliation Signals

> If a company likely employs someone with one of these affiliations, the agent flags a "potential alumni intro" even without a named contact. **Always confirm on LinkedIn before reaching out.** Worth +0.5.

### Schools
- _Your MBA program (and graduation date)_
- _Your undergrad_

### Prior Employers
- _Employer 1 (team, office, years)_
- _Employer 2_

### Programs / Fellowships
- _Any fellowship or accelerator cohort_

### Communities
- _Any AI/PM/industry communities you're active in_

---

## Search Heuristics for the Agent

When evaluating a job at Company X, search in this order and report the **strongest** path found (also report secondary paths if they exist):

1. **Tier 1 direct contact at Company X** — strength depends on their title: VP+ / Director / Head → strongest; mid-level → very strong; junior → useful but weaker.
2. **Tier 2 super-connector whose Intro Scope explicitly includes Company X** — as strong as a Tier 1 VP.
   - `Portfolio: <Fund>` entries: check whether Company X is in that fund's known portfolio. If yes, strong. If uncertain, flag "likely portfolio match — confirm with connector."
   - `Specific:` entries: exact match only.
3. **Tier 1 contact at a prior or related company** — moderate signal; useful for asking whether they still have ties.
4. **Tier 2 broad-network connector** — always available as a fallback. Score as a last-resort path.
5. **Tier 3 affiliation match** — "Likely alumni intro available; search LinkedIn to identify and confirm."
6. **No path identified** — apply cold; lower priority unless the score is very high.

**Confirm every intro on LinkedIn before reaching out.** The agent must never claim a person works somewhere it hasn't read from this file.
