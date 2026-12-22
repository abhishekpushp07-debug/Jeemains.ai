# Sample sheet · jee-math-12-probability · 20 of 56 factory sets (v2)

## 1. E ∩ F  ·  L10 (concept)  ·  `mf-wc-math12-p-v3-019`
- level reason: Basic set notation used in early probability.
- why: The event E ∩ F denotes that both E and F occur at once, equivalent to the intersection of their respective outcome sets.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-019

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | EF: simultaneous occurrence | 10 | the intersection E ∩ F (often written simply as EF) represents the simultaneous occurrence of two events | wc-math12-p-v3-019 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Contains common outcomes | 10 | the event EF contains only those outcomes common to both | wc-math12-p-v3-019 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 2. Mutual exclusivity  ·  L15 (concept)  ·  `mf-wc-math12-p-v3-029`
- level reason: Fundamental set concept in probability.
- why: Means two events cannot occur simultaneously; their sets have no common elements.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-029

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | E ∩ F = ∅ | 15 | their intersection is the empty set, E ∩ F = ∅ | wc-math12-p-v3-029 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | P(E ∩ F) = 0 | 10 | their intersection is the empty set, E ∩ F = ∅, so P(E ∩ F) = 0. | wc-math12-p-v3-029 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 3. P(E|M) = n(E ∩ M)/n(M)  ·  L15 (formula)  ·  `mf-wc-math12-p-v3-177`
- level reason: Standard introductory Class 12 probability application.
- why: Calculates conditional probability by restricting the sample space to the given condition.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-177

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | n(M): sum of category counts | 20 | P(A\|B) = (Value in cell A ∩ B) / (Sum of row/column B) | wc-math12-p-v3-177 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Defines sub-population | 10 | conditional probability is calculated by identifying the sub-population that satisfies the given condition | wc-math12-p-v3-177 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 4. E ∪ E' = S  ·  L20 (concept)  ·  `mf-wc-math12-p-v3-042`
- level reason: Simplest partition case taught early in Class 12 probability.
- why: The simplest partition, dividing the universe into 'Yes' and 'No' outcomes.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-042

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Binary split: Yes/(No) | 10 | Complementary events represent a perfect 'Yes/No' split of the universe of possibilities. | wc-math12-p-v3-042 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Partition uses 1 − P(E) | 25 | Whenever you have one probability P(E), you automatically have a partition using 1 - P(E). | wc-math12-p-v3-042 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 5. Random Variable  ·  L20 (concept)  ·  `mf-wc-math12-p-v3-104`
- level reason: Introductory definition for probability distributions.
- why: Maps qualitative outcomes to real numbers for quantitative analysis.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-104

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Is a real-valued function | 15 | A random variable X is a real-valued function whose domain is the sample space S | wc-math12-p-v3-104 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Domain is sample space S | 20 | domain is the sample space S of a random experiment. | wc-math12-p-v3-104 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Maps ω to real number X(ω) | 25 | Each outcome ω in S is mapped to a real number X(ω). | wc-math12-p-v3-104 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 6. P(A|B) = P(A ∩ B)/P(B)  ·  L20 (formula)  ·  `mf-wc-math12-p-v3-146`
- level reason: First key concept in Class 12 Probability.
- why: Calculates probability within a restricted sample space defined by event B.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-146

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Denominator: 'given' event | 20 | In 'given that' problems, the 'given' part always goes in the denominator. | wc-math12-p-v3-146 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Numerator is P(A ∩ B) | 30 | Using P(A) instead of P(A ∩ B) in the numerator of the conditional probability formula. | wc-math12-p-v3-146 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 7. Urn Model  ·  L25 (process)  ·  `mf-wc-math12-p-v3-090`
- level reason: Foundation for understanding dependent multi-stage trials.
- why: Classic setup for dependent events and changing sample spaces.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-090

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | P(R) depends on composition | 20 | Urn problems define a starting state of balls, where probabilities of drawing a color depend on the current composition. | wc-math12-p-v3-090 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Total n must be updated | 40 | Forgetting to update the total number of balls in the denominator when calculating the second draw's probability. | wc-math12-p-v3-090 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 8. P(E|F) = P(E ∩ F)/P(F)  ·  L30 (formula)  ·  `mf-wc-math12-p-v3-002`
- level reason: Introduction to conditional probability and its core formula.
- why: Calculates the updated likelihood of an event given new information.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-002

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Condition: P(F) > 0 | 25 | It only exists if the condition F is a possible event | wc-math12-p-v3-002 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | P(E\|F) ≠ P(F\|E) | 30 | Confusing P(E\|F) with P(F\|E). They are generally not equal. | wc-math12-p-v3-002 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 9. Partition Choice  ·  L30 (concept)  ·  `mf-wc-math12-p-v3-044`
- level reason: Conceptual flexibility required for solving JEE word problems.
- why: A sample space can be sliced in many ways; choice depends on available data.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-044

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | No single correct partition | 25 | There is no single correct partition for a sample space S. A partition consists of events | wc-math12-p-v3-044 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Depends on the problem | 30 | The choice of partition depends on the problem, such as choosing between different bags | wc-math12-p-v3-044 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 10. Bernoulli Trial  ·  L30 (process)  ·  `mf-wc-math12-p-v3-122`
- level reason: Fundamental distribution for independent binary trials
- why: Models experiments with exactly two outcomes and independent trials.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-122

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Exactly 2 outcomes | 15 | applicable when there are only two outcomes (success/failure) | wc-math12-p-v3-122 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Trials are independent | 20 | trials are independent with constant probability | wc-math12-p-v3-122 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 11. P(A|B) = P(B|A)  ·  L30 (concept)  ·  `mf-wc-math12-p-v3-178`
- level reason: Theoretical property derived from conditional probability definitions.
- why: A symmetry condition that implies two events are equally likely.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-178

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Result: P(A) = P(B) | 25 | If the conditional probability of A given B equals that of B given A, then the individual probabilities P(A) and P(B) must be equal | wc-math12-p-v3-178 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Condition: P(A ∩ B) ≠ 0 | 40 | If the intersection probability P(A ∩ B) is non-zero, we can divide both sides by it | wc-math12-p-v3-178 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Does NOT imply A = B | 45 | Sets A and B only need to have the same probability, they don't need to be the same set | wc-math12-p-v3-178 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 12. P(A|E) = 0  ·  L35 (concept)  ·  `mf-wc-math12-p-v3-089`
- level reason: Useful shortcut for simplifying multi-branch probability problems.
- why: Impossible outcomes simplify probability sums by removing entire branches.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-089

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Branch contribution is zero | 30 | If an outcome is impossible under a specific condition, its contribution to the total probability of that event is zero. | wc-math12-p-v3-089 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Path vanishes in P(A) sum | 40 | Consequently, the term P(T₄)P(Late\|T₄) in the summation vanishes. | wc-math12-p-v3-089 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 13. P(A|B) = 1  ·  L35 (concept)  ·  `mf-wc-math12-p-v3-118`
- level reason: Intermediate logic connecting set theory to conditional probability
- why: Defines the condition for certainty: if B happens, event A must have happened.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-118

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Condition: B ⊂ A | 25 | the other set must be entirely contained within it, i.e., B ⊂ A | wc-math12-p-v3-118 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | P(A ∪ B) = P(A) | 40 | If P(A ∪ B) = P(A), then B is inside A, so P(A\|B) = 1 | wc-math12-p-v3-118 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | P(B) = P(A ∩ B) | 45 | P(B) - P(A ∩ B) = 0 implies P(B) = P(A ∩ B) | wc-math12-p-v3-118 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 14. P(A ∩ Ei) = P(Ei)P(A|Ei)  ·  L40 (formula)  ·  `mf-wc-math12-p-v3-049`
- level reason: Fundamental computational tool for all Total Probability and Bayes' problems.
- why: The multiplication rule used to calculate 'path' probabilities in trees.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-049

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Needs P(Ei) > 0 | 35 | This rule is valid only when P(Eᵢ) > 0. | wc-math12-p-v3-049 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Prob(path) × Prob(on path) | 25 | (Probability of choosing the path) × (Probability of moving along that path). | wc-math12-p-v3-049 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 15. P(E|F) via Tree  ·  L40 (process)  ·  `mf-wc-math12-p-v3-153`
- level reason: Teaches a crucial visual method for non-uniform probability spaces.
- why: Systematic method for calculating conditional probability in experiments with multi-stage, unequal outcomes.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-153

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Path P: product of branches | 40 | probability of any outcome (a specific path) is the product of the probabilities of the branches along that path | wc-math12-p-v3-153 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Sum of terminal branches = 1 | 30 | sum of probabilities of all terminal branches in a probability tree must always equal 1 | wc-math12-p-v3-153 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 16. Knowledge vs Guessing  ·  L45 (process)  ·  `mf-wc-math12-p-v3-092`
- level reason: Popular NCERT/JEE application of Bayes' Theorem.
- why: Distinguishes between a correct answer from mastery versus luck.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-092

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Events E₁ and E₂ are disjoint | 35 | knowing the answer (E₁) or guessing (E₂). Bayes' Theorem allows us to calculate P(E₁\|A). | wc-math12-p-v3-092 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Guesser's P(A\|E₂) = 1/n | 40 | For a guesser, the probability of being correct is typically 1/n for n options. | wc-math12-p-v3-092 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | P(Correct\|Know) = 1 | 30 | A student knows an answer with probability 3/4 and guesses with 1/4. If guessing, they are correct with probability 1/4. | wc-math12-p-v3-092 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 17. Coin-Die Sample Space  ·  L45 (process)  ·  `mf-wc-math12-p-v3-174`
- level reason: Tests the ability to handle non-uniform sample spaces.
- why: An example of a sample space with unequal weights based on the first outcome.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-174

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Outcomes: unequal weights | 40 | the resulting 8 outcomes occupy different proportions of the probability space. | wc-math12-p-v3-174 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | P(H,H) = 1/4 | 30 | In this specific experiment, the first toss yields Head (H) or Tail (T) with probability 1/2 each. If H occurs, a second coin toss leads to (H,H) or (H,T). | wc-math12-p-v3-174 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | P(T,k) = 1/12 | 30 | For the tail branch, each die outcome like P(T,1) = (1/2) × (1/6) = 1/12. | wc-math12-p-v3-174 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 18. Risk Reduction  ·  L55 (process)  ·  `mf-wc-math12-p-v3-115`
- level reason: Real-world application of conditional probability frequently seen in word problems.
- why: Calculates adjusted conditional probability after a fractional decrease.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-115

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Pnew = Pold × (1 − r) | 50 | conditional probability of an attack given the drug is used is 0.40 × (1 - 0.25) = 0.30. | wc-math12-p-v3-115 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Reduction is relative | 60 | Subtracting the reduction as an absolute amount (0.40 - 0.25 = 0.15) instead of taking 25% | wc-math12-p-v3-115 | yes / yes / yes / yes | pro (all_pro) | clean | → mf-wc-math12-p-v3-089: This is absolute reduction; risk reduction is relative: P(A) * (1-0.25). |

## 19. Likelihood Ratio  ·  L60 (concept)  ·  `mf-wc-math12-p-v3-068`
- level reason: Statistically nuanced view of Bayesian updating.
- why: Quantifies how new evidence shifts the relative odds between two competing hypotheses.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-068

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Ratio: P(A\|E₁)/P(A\|E₂) | 55 | ratio P(A\|E₁)/P(A\|E₂) dictates how much the observed evidence A shifts the initial odds | wc-math12-p-v3-068 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | New Odds = Old × Likelihood | 60 | New Odds = Old Odds × Likelihood Ratio. This is the fastest way to calculate updates | wc-math12-p-v3-068 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Neutral evidence: Ratio = 1 | 40 | If the likelihood ratio is 1, the evidence A is neutral and doesn't change our relative belief | wc-math12-p-v3-068 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 20. Bayes Theorem  ·  L65 (formula)  ·  `mf-wc-math12-p-v3-156`
- level reason: Core JEE concept requiring deep understanding of causes and effects.
- why: Determines the posterior probability of a specific cause given that an effect has been observed.
- lint/fit: clean · schema: ok · sources: wc-math12-p-v3-156

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | P(Tᵢ\|E) = (PᵢP(E\|Tᵢ))/Σ PⱼP(E\|Tⱼ) | 65 | P(Tᵢ\|E) = (P(Tᵢ)P(E\|Tᵢ))/(Σ P(Tⱼ)P(E\|Tⱼ)) | wc-math12-p-v3-156 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Causes must be disjoint | 70 | caused by one of several mutually exclusive events T₁, T₂, ..., Tₙ | wc-math12-p-v3-156 | yes / yes / yes / yes | pro (all_pro) | clean |  |
