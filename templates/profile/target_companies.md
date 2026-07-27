<!-- template: unfilled -->
# Target Companies

> The agent crawls these companies on every run, looking for new roles that match `target_criteria.md`.
>
> Format: one company per line, with an optional hint for where their job board lives. The agent auto-detects Greenhouse / Lever / Ashby / Workday / custom boards. Hints help when detection is ambiguous.
>
> **This file is the whole point of the system.** A curated list of 20–40 companies you actually want beats scraping every board on the internet. Aim for companies where you'd take the interview if it were offered tomorrow.

---

## ⭐ Priority Tier 0 — Confirmed warm-intro path

> Companies where someone in `warm_network.md` has explicitly offered an intro. These get the full +3 boost and sort above everything else.
>
> If a connector gave you a portfolio list, paste the companies here and keep the full list with careers URLs in `warm_network.md`.

- _Acme_ – _https://acme.com/careers_ (via R. Patel, Foo Ventures)

## High-Priority (crawl every run, prioritize in ranking)

> Companies you'd genuinely love to work at. Aim for 15–30. More than 50 dilutes the signal and slows every run.

- OpenAI – https://openai.com/careers/search/
- Anthropic – https://www.anthropic.com/careers
- _Add yours…_

## Watchlist (crawl, but rank below High-Priority)

> Interesting but not top of list: companies you'd consider for the right role, adjacent industries, or firms you're still forming a view on.

- _Add yours…_

## Public Feeds (always crawled)

The agent also sweeps these on every run, filtered to your role archetypes:

- YC Work at a Startup — https://www.workatastartup.com/jobs
- Wellfound — https://wellfound.com/jobs

---

## Maintenance

- Check `discovery/_failures.log` every few runs. Companies that consistently fail to crawl usually have a login wall or a CAPTCHA — either fix the hint URL or drop them.
- Add a company the moment you hear about it from a friend or a connector. The list decays fast if you only update it monthly.
- Prune companies you've decided against. A stale list produces noisy discovery files, and noisy discovery files are the reason people stop reading them.
