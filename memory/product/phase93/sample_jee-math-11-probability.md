# Sample sheet · jee-math-11-probability · 20 of 31 factory sets (v2)

## 1. P(E) ≥ 0  ·  L10 (concept)  ·  `mf-wc-math11-p-v3-027`
- level reason: The most basic axiom of valid probability.
- why: Ensures probability is a non-negative measure of an event's chance.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-027

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Axiom 1: Non-negativity | 10 | the probability assigned to any event E cannot be a negative number. | wc-math11-p-v3-027 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | P(E) = 0 for impossibility | 15 | a natural lower bound of zero (representing impossibility). | wc-math11-p-v3-027 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 2. P(A) = n(A) / n(S)  ·  L10 (formula)  ·  `mf-wc-math11-p-v3-065`
- level reason: The most basic and essential definition of probability for beginners.
- why: The probability of an event with equally likely outcomes is the number of favorable outcomes divided by the total number of outcomes.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-065

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Outcomes are equally likely | 10 | In an experiment with equally likely outcomes, the probability of an event A is given by P(A) = n(A) / n(S) | wc-math11-p-v3-065 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Each outcome prob: 1/n | 10 | the probability of each outcome is 1/n. | wc-math11-p-v3-065 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 3. Event  ·  L10 (concept)  ·  `mf-wc-math11-p-v3-123`
- level reason: Basic conceptual definition in probability.
- why: Formal definition of an event in probability theory.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-123

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Event is a subset of S | 10 | An event is formally defined as any subset of S. | wc-math11-p-v3-123 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Occurs if outcome is in subset | 15 | An event occurs if the actual outcome of the experiment is an element of that subset. | wc-math11-p-v3-123 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 4. P(S) = 1  ·  L15 (formula)  ·  `mf-wc-math11-p-v3-004`
- level reason: Core axiom encountered early in probability studies.
- why: The probability of a sure event is always maximum because it covers all outcomes.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-004

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | S is a Sure Event | 10 | S is termed a 'sure event' because its occurrence is certain. | wc-math11-p-v3-004 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | S is a subset of S | 20 | The set S itself is a subset of S, representing every possible outcome. | wc-math11-p-v3-004 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 5. E = φ or E = S  ·  L15 (concept)  ·  `mf-wc-math11-p-v3-005`
- level reason: Sets the limits for the probability scale [0, 1].
- why: Defines the theoretical boundaries of impossible and certain events.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-005

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | φ: Impossible Event | 15 | The empty set φ is a subset of every set and represents an 'Impossible Event' because it contains no outcomes | wc-math11-p-v3-005 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | P(φ) = 0 | 15 | the probability of φ is 0 | wc-math11-p-v3-005 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 6. P(E ∪ F) = P(E) + P(F)  ·  L15 (formula)  ·  `mf-wc-math11-p-v3-029`
- level reason: Introduction to the third axiom of probability.
- why: Fundamental addition axiom for the probability of mutually exclusive events.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-029

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Condition: E ∩ F = φ | 15 | This axiom applies only when events E and F are disjoint, meaning they cannot happen at the same time (E ∩ F = φ). | wc-math11-p-v3-029 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Fails if not mutually exclusive | 30 | If the events are not mutually exclusive, this simple addition fails because the intersection would be counted twice. | wc-math11-p-v3-029 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 7. Σ P(ωᵢ) = 1  ·  L15 (formula)  ·  `mf-wc-math11-p-v3-032`
- level reason: Standard requirement for a valid probability distribution.
- why: Normalization condition ensuring the total probability space is exactly one.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-032

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Holds for discrete experiments | 20 | This holds for any discrete random experiment. | wc-math11-p-v3-032 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | ΣP ≠ 1 is invalid | 25 | If the sum is less than 1, some probability is 'missing'; if greater than 1, the outcomes are not properly defined | wc-math11-p-v3-032 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 8. Simple and Compound Events  ·  L15 (concept)  ·  `mf-wc-math11-p-v3-125`
- level reason: Essential terminology for higher-level probability problems.
- why: Classification of events based on the number of sample points.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-125

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Simple: exactly 1 point | 10 | A 'Simple Event' contains exactly one sample point, | wc-math11-p-v3-125 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Compound: > 1 point | 10 | A 'Compound Event' contains more than one point. | wc-math11-p-v3-125 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 9. Non-occur­rence  ·  L20 (concept)  ·  `mf-wc-math11-p-v3-003`
- level reason: Essential binary logic in probability trials.
- why: Represents the failure of an outcome to satisfy a defined event condition.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-003

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | E fails if ω ∉ E | 20 | If the outcome ω of a random experiment is not an element of the event set E (ω ∉ E), then event E did not happen. | wc-math11-p-v3-003 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Same as E' occurred | 30 | This is equivalent to saying the complementary event E' (or 'not E') has occurred. | wc-math11-p-v3-003 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 10. Disjoint Sets  ·  L20 (concept)  ·  `mf-wc-math11-p-v3-016`
- level reason: Connecting set theory visuals to probability values.
- why: Visual and algebraic representation of events with zero overlap.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-016

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Prob: P(A ∩ B) = 0 | 20 | competitive exams, this is often tested by asking if P(A ∩ B) = 0. | wc-math11-p-v3-016 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Zero overlap in Venn | 10 | represented by disjoint sets in a Venn diagram, showing zero overlap between them. | wc-math11-p-v3-016 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Singletons are disjoint | 40 | Simple events (singletons) are always pairwise disjoint. | wc-math11-p-v3-016 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 11. nCr Combi­nations  ·  L20 (process)  ·  `mf-wc-math11-p-v3-108`
- level reason: Foundational tool for probability in discrete sample spaces.
- why: Calculates ways to select items when the order of selection does not matter.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-108

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | n! / [r!(n − r)!] | 20 | nCr = n! / [r!(n-r)!], where order does not matter. | wc-math11-p-v3-108 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Order does not matter | 15 | In probability problems involving card games, we often select a subset of cards where the order of selection is irrelevant. | wc-math11-p-v3-108 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 12. A' (Not A)  ·  L30 (concept)  ·  `mf-wc-math11-p-v3-009`
- level reason: Critical tool for simplifying complex probability calculations.
- why: Calculates the probability of an event failing, often easier than finding success.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-009

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | A ∪ A' = S | 30 | The union of an event and its complement always yields the entire sample space (A ∪ A' = S) | wc-math11-p-v3-009 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | A ∩ A' = ∅ | 30 | their intersection is always empty (A ∩ A' = ∅). | wc-math11-p-v3-009 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 13. n(S) = N^k  ·  L30 (process)  ·  `mf-wc-math11-p-v3-059`
- level reason: Introduces independence in multi-stage experiments.
- why: In sampling with replacement, every draw is independent because the item is returned, keeping the sample space size constant.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-059

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Every draw is independent | 25 | every draw is independent because the item is returned | wc-math11-p-v3-059 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | P(type) remains identical | 20 | probability of picking a specific type of item remains identical | wc-math11-p-v3-059 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 14. Multi-Wheel Lock  ·  L30 (structure)  ·  `mf-wc-math11-p-v3-096`
- level reason: Covers both repeating and non-repeating sequence models.
- why: Models probabilities in security sequences with or without repetition.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-096

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Repeats: n(S) = kⁿ | 25 | If there are n wheels and each has k digits, the total outcomes are k multiplied by itself n times (k^n). | wc-math11-p-v3-096 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | P(Guess) = 1/n(S) | 20 | probability of guessing the correct sequence is 1 divided by the total number of possible sequences. | wc-math11-p-v3-096 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 15. P(E) = Length(E)/Length(S)  ·  L35 (formula)  ·  `mf-wc-math11-p-v3-055`
- level reason: Extension of classical probability to continuous intervals.
- why: The probability of a point falling in a sub-interval is the ratio of the sub-interval's length to the total interval's length.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-055

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | S is an interval [a, b] | 20 | sample space S is an interval [a, b] of length (b - a) | wc-math11-p-v3-055 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Needs uniform distribution | 40 | Assuming all points are equally likely (uniform distribution) | wc-math11-p-v3-055 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | E is sub-interval of S | 25 | event E is a sub-interval [c, d] within S | wc-math11-p-v3-055 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 16. A − B = A ∩ B'  ·  L40 (formula)  ·  `mf-wc-math11-p-v3-014`
- level reason: Advanced set operation used for problem simplification.
- why: Fundamental set identity used to decompose complex compound events.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-014

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | A ∩ B' is 'A and not B' | 35 | It represents the logical condition 'A AND NOT B'. | wc-math11-p-v3-014 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | n(A−B) = n(A) − n(A∩B) | 45 | To find A - B, simply subtract the intersection (A ∩ B) from the set A. | wc-math11-p-v3-014 | yes / yes / yes / yes | pro (all_pro) | clean | → mf-wc-math11-p-v3-040: This uses cardinal numbers (n), but the anchor is for probability (P). |

## 17. P(A − B) = P(A) − P(A ∩ B)  ·  L40 (formula)  ·  `mf-wc-math11-p-v3-040`
- level reason: Application of set differences to probability calculations.
- why: Probability of occurrence of event A exclusively without event B.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-040

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Means A occurs without B | 30 | The event 'A but not B' is denoted by the set difference (A - B) or (A ∩ B'). | wc-math11-p-v3-040 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Only A = Total A − Both | 45 | 'Only A' = Total A - Both. It is NOT P(A) - P(B). | wc-math11-p-v3-040 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 18. P(A∩B) = P(A)P(B|A)  ·  L40 (process)  ·  `mf-wc-math11-p-v3-060`
- level reason: Requires conditional probability understanding and updated sample spaces.
- why: In dependent draws, the total outcomes n(S) decrease by one after each selection, altering subsequent probabilities.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-060

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | n(S) decreases by one | 20 | total outcomes n(S) decrease by one after each selection | wc-math11-p-v3-060 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Events are dependent | 30 | sampling without replacement. This makes events dependent | wc-math11-p-v3-060 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 19. Bonferroni's Inequality  ·  L45 (formula)  ·  `mf-wc-math11-p-v3-063`
- level reason: Advanced inequality derived from the addition rule and probability axioms.
- why: The minimum possible probability for the intersection of two events is Max(0, P(A) + P(B) - 1).
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-063

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | P(A∩B) ≥ P(A) + P(B) − 1 | 45 | P(A ∩ B) ≥ max(0, P(A) + P(B) - 1) | wc-math11-p-v3-063 | yes / yes / yes / yes | pro (all_pro) | clean | → mf-wc-math11-p-v3-091: Bonferroni inequality: P(A∩B)≥P(A)+P(B)−1 (since P(A∪B)≤1). |
| 2 | P(A∩B) must be ≥ 0 | 15 | Because probability must be non-negative (Axiom i), the lower bound is the larger of 0 or this value. | wc-math11-p-v3-063 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 20. Symmetric Difference  ·  L50 (concept)  ·  `mf-wc-math11-p-v3-103`
- level reason: Common JEE problem type for exclusive events.
- why: Calculates the probability that exactly one of two events happens.
- lint/fit: clean · schema: ok · sources: wc-math11-p-v3-103

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | P is P(E)+P(F) − 2P(E ∩ F) | 45 | The probability that exactly one of two events occurs is P(E) + P(F) − 2P(E ∩ F). | wc-math11-p-v3-103 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Event: (E−F) ∪ (F−E) | 55 | the event 'only one' is (E − F) ∪ (F − E). In set theory, this is the symmetric difference. | wc-math11-p-v3-103 | yes / yes / yes / yes | pro (all_pro) | clean |  |
