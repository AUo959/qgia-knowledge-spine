# Resolution Criteria: Iran Regime Forecasts of 2026-06-08

**Written 2026-12-27, more than six months after the forecasts were made.** The
forecasts did not say what would count. These tests are a later addition, not
part of the original forecasts. The issued wording and probabilities are
unchanged.

## What this covers

Four rows in `data/forecast-ledger.jsonl`, timestamp `2026-06-08T15:33:00Z`,
window `12m`. The window closes at `2027-06-08T15:33:00Z`.

| Scenario | Issued label | Issued probability |
|---|---|---:|
| `IRN_REGIME_H1_HARDLINE_SURVIVAL` | Hardline survival — Khamenei successor consolidates | 0.42 |
| `IRN_REGIME_H2_MANAGED_TRANSITION` | Managed transition — pragmatist faction negotiates succession | 0.28 |
| `IRN_REGIME_H3_REVOLUTIONARY_COLLAPSE` | Revolutionary collapse — mass uprising unseats regime | 0.18 |
| `IRN_REGIME_H4_FRAGMENTED_AUTHORITY` | Fragmented authority — parallel power centres emerge | 0.12 |

The library's Iran baseline ledger uses the same scenario IDs for a different
forecast, with other probabilities and an earlier closing date. This document
does not apply to it.

## What the author knew

- Mojtaba Khamenei had been Supreme Leader since March 2026.
- Reports in December 2026 described the IRGC as dominating decisions, and the
  CIA director said it could remove him ([report, 6 December](https://www.wwbl.com/2026/12/06/cia-chief-warns-irans-irgc-could-oust-mojtaba-khamenei-as-army-clerics-rally-behind-him/)).
- If the window had closed on the day this was written, these tests would
  probably have given H1.

To limit hindsight, the tests start from the definitions in
`frameworks/iran-war-scenario-taxonomy.md` and
`methods/iran-regime-dirichlet-template.md`, which date from 2026-05-04, before
the forecasts. Any published score for this set must say that its tests were
added after issue.

## Tests

Apply in this order and stop at the first that is met. Exactly one scenario
occurs and the other three do not.

1. **H3, revolutionary collapse.** At any time in the window, the Islamic
   Republic stops being Iran's national government, and mass protest, a general
   strike, an armed uprising or defections in support of one were a main cause.
2. **H4, fragmented authority.** The Islamic Republic has not fallen, and at the
   close at least one of these has been true for the previous 30 days:
   - Two or more rival bodies each claim to be the national government or the
     supreme command, and each commands armed forces.
   - A domestic armed force opposed to the central government holds a
     provincial capital.
   - The office of Supreme Leader is vacant with no functioning interim
     leadership council, or more than one person claims it.
3. **H2, managed transition.** Neither of the above, and during the window both
   of these happen:
   - Supreme power formally changes hands inside the system. Either a new
     Supreme Leader or leadership council takes office, or a constitutional
     change or formal decree moves core powers of the Supreme Leader to another
     body.
   - The evidence describes the change as led by pragmatists, or as a negotiated
     power-sharing deal that includes them.
4. **H1, hardline survival.** None of the above. At the close the Islamic
   Republic governs, under one recognised Supreme Leader or a functioning
   interim council.

## Readings chosen

| Question | Other reasonable reading | Chosen | Why |
|---|---|---|---|
| Judged when? | At any moment in the window | H1 and H4 at the close; H2 and H3 on events in the window | The taxonomy defines H4 "by end of forecast window". H2 and H3 name events. |
| Who is the "Khamenei successor" in H1? | Only Mojtaba Khamenei | Whoever holds the office after Ali Khamenei | The label names no one. |
| What does "consolidates" mean in H1? | The leader personally controls the IRGC | The system survives under one recognised leadership, even if the IRGC dominates it | The taxonomy lists IRGC dominance as a sign of H1. This makes H1 the default and a low bar. |
| Do reports of infighting count as H4? | Yes, as "parallel power centres" | No. Rival claims, lost territory or a leaderless state are needed | The forecast's own notes compare H4 to Libya after Gaddafi. |
| Does a deal with the United States count as H2? | Yes, as a "partial opening" | No | The label is about succession. The template lists diplomacy as a condition favouring H2, not as H2 itself. |
| The regime falls and rival authorities follow | H4 | H3 | The uprising unseating the regime is the event H3 names. |
| The IRGC replaces the leader with its own choice | H2, as a transition | H1 | No pragmatist-led or negotiated succession took place. |

## Evidence and ambiguity

- Each test needs two independent sources with named reporting or analysis.
  Repeats of one report count once. Statements by a party to the conflict count
  only when an independent source supports them.
- The four outcomes are recorded together, and each names this file in its
  basis summary.
- Record all four as `ambiguous` if reliable sources still disagree on the
  deciding test, or if the Islamic Republic ends in a way none of these
  scenarios describes, such as foreign occupation or a coup without an uprising.
- Do not record any of the four before the window closes, except that H3 may
  settle the whole set early once it is met.

## Changing this document

Before the window closes, changes need a dated note here saying what changed and
why. After it closes, the tests are fixed.
