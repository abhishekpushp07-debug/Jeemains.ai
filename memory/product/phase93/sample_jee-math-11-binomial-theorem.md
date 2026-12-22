# Sample sheet · jee-math-11-binomial-theorem · 20 of 35 factory sets (v2)

## 1. (a + b)²  ·  L5 (formula)  ·  `mf-wc-math11-bt-v3-005`
- level reason: Standard identity learned early in algebra.
- why: Standard quadratic expansion for simplifying expressions and completing the square.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-005

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Coefficients: 1, 2, 1 | 5 | The coefficients are derived from Row 2 of Pascal's Triangle: 1, 2, 1. | wc-math11-bt-v3-005 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Total terms = 3 | 10 | Here, the index n is 2, leading to 2 + 1 = 3 terms. | wc-math11-bt-v3-005 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 2. ⁿC₀ = 1  ·  L10 (concept)  ·  `mf-wc-math11-bt-v3-019`
- level reason: Simplest coefficient property
- why: Determines the coefficient of the first term in any binomial expansion.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-019

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | 0! is defined as 1 | 15 | Since 0! is defined as 1, this simplifies to n! / n!, which equals 1 | wc-math11-bt-v3-019 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | One way: choose only 'a' | 30 | this represents the single unique way to choose the term 'a' from every one of the 'n' factors | wc-math11-bt-v3-019 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 3. ⁿCᵣ = ⁿCₙ₋ᵣ  ·  L12 (formula)  ·  `mf-wc-math11-bt-v3-014`
- level reason: Symmetry is a foundational shortcut for calculating coefficients
- why: Explains the vertical symmetry of Pascal's Triangle and simplifies coefficient calculations.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-014

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Valid: positive integers n | 20 | It holds for all positive integral indices n | wc-math11-bt-v3-014 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Example: ⁴C₁ = ⁴C₃ = 4 | 15 | The 2nd coefficient (⁴C₁) is 4, which equals the 4th coefficient (⁴C₃) | wc-math11-bt-v3-014 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 4. (a + b)⁰ = 1  ·  L15 (value)  ·  `mf-wc-math11-bt-v3-003`
- level reason: Basic exponential identity applied to binomials.
- why: Defines the base case of binomial expansions and Pascal's Triangle.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-003

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Requires a + b ≠ 0 | 45 | It is important to note that the base (a + b) must not be zero | wc-math11-bt-v3-003 | yes / yes / yes / yes | pro (all_pro) | clean | → mf-wc-math11-bt-v3-037: 0⁰ is an indeterminate form in mathematics. |
| 2 | Pascal Row 0: 1 | 10 | This corresponds to the very top of Pascal's Triangle (Row 0), which contains only the number 1. | wc-math11-bt-v3-003 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 5. ⁿCᵣ + ⁿCᵣ₋₁ = ⁿ⁺¹Cᵣ  ·  L15 (formula)  ·  `mf-wc-math11-bt-v3-013`
- level reason: Core recursive identity of combinations used in Pascal's triangle
- why: This recursive property allows the construction of Pascal's Triangle by adding adjacent coefficients.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-013

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | n+1 row: sum adjacent row n | 15 | To find a coefficient in row n+1, you look at row n and add the adjacent entries | wc-math11-bt-v3-013 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Example: 1 + 2 = 3 in row 3 | 12 | To find the second entry in row 3, you add the first and second entries of row 2 (1 + 2 = 3) | wc-math11-bt-v3-013 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 6. Binomial Theorem  ·  L20 (formula)  ·  `mf-wc-math11-bt-v3-002`
- level reason: Foundation of algebraic expansions in Class 11.
- why: Provides a systematic shortcut to expand (a + b)ⁿ for any positive integer n without manual multiplication.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-002

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Total terms = n + 1 | 15 | The expansion consists of n + 1 terms where the coefficients follow the pattern | wc-math11-bt-v3-002 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | General term: ⁿCᵣ a^(n−r) b^r | 25 | The general term is given by nCr a^(n-r) b^r. | wc-math11-bt-v3-002 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Sum of powers = n | 20 | The sum of powers of a and b in every term always equals the total index n. | wc-math11-bt-v3-002 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 7. (a+b)⁵ coefficients  ·  L20 (value)  ·  `mf-wc-math11-bt-v3-015`
- level reason: Standard expansion row used in binomial applications
- why: Standard coefficients for n=5 used frequently in school and entrance exams.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-015

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Values: 1, 5, 10, 10, 5, 1 | 15 | The coefficients for the expansion of (a+b)⁵ are 1, 5, 10, 10, 5, 1 | wc-math11-bt-v3-015 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Expansion has 6 terms | 10 | When n = 5, we have 6 terms | wc-math11-bt-v3-015 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Sum of coefficients = 2⁵ | 25 | The sum of coefficients in any row 'n' of Pascal's triangle is always 2ⁿ | wc-math11-bt-v3-015 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 8. (a+b)⁷ coefficients  ·  L20 (value)  ·  `mf-wc-math11-bt-v3-022`
- level reason: Intermediate example of binomial properties
- why: Illustrates symmetry and term counting for higher odd-indexed powers.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-022

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | 8 terms in expansion | 10 | the Binomial Theorem states there will be 7 + 1 = 8 terms | wc-math11-bt-v3-022 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Central peak: 35, 35 | 25 | the central coefficients 35 and 35 are the peak | wc-math11-bt-v3-022 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | ⁷C₂ = 21 | 20 | Calculate ⁷C₂: (7 × 6) / (2 × 1) = 21 | wc-math11-bt-v3-022 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 9. Middle Term (Even n)  ·  L20 (formula)  ·  `mf-wc-math11-bt-v3-041`
- level reason: Core calculation skill for CBSE Class 11/JEE binomial theorem.
- why: Calculates the unique central term when the index n is an even integer.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-041

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Position: (n/2) + 1 | 15 | For even n, the middle term is at the position (n/2 + 1). | wc-math11-bt-v3-041 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Index r = n/2 | 20 | For even n, index r for the middle term is simply half of n. | wc-math11-bt-v3-041 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Powers of a and b are equal | 40 | In this term, the power of 'a' and 'b' are equal, both being n/2. | wc-math11-bt-v3-041 | yes / yes / yes / yes | pro (all_pro) | clean | → mf-wc-math11-bt-v3-042: Powers of a and b are only equal when n is even; if n is odd, the powers differ by 1. |

## 10. (1+x)ⁿ ≈ 1 + nx  ·  L20 (formula)  ·  `mf-wc-math11-bt-v3-054`
- level reason: Foundational approximation used across Physics and Math.
- why: Used to estimate high powers of decimals or prove inequalities when x is small.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-054

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Condition: x << 1 | 15 | When x is very small (x << 1), higher-order terms like x², x³, etc., become progressively negligible. | wc-math11-bt-v3-054 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Accuracy: more terms help | 25 | The accuracy increases as more terms are included, provided the series converges. | wc-math11-bt-v3-054 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 11. Pascal's via Combi­nations  ·  L25 (structure)  ·  `mf-wc-math11-bt-v3-021`
- level reason: Connects visual patterns with rigorous mathematics
- why: Bridges the visual triangle with formal algebraic combination notation.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-021

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Top vertex is ⁰C₀ | 15 | The top vertex is ⁰C₀ | wc-math11-bt-v3-021 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | First element always nC0 | 25 | the first element of every row is always nC0 (r=0) | wc-math11-bt-v3-021 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 12. Summation Index Bounds  ·  L30 (process)  ·  `mf-wc-math11-bt-v3-024`
- level reason: Nuances of sigma notation boundaries
- why: Ensures no terms are missed when using sigma notation for expansions.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-024

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | k = 0 gives aⁿ | 25 | the lower limit k=0 is crucial because it corresponds to the term where the second variable 'b' has a power of zero | wc-math11-bt-v3-024 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | k = n gives bⁿ | 25 | The process stops at the upper limit k=n, which gives the term nCn a⁰ bⁿ, simplifying to bⁿ | wc-math11-bt-v3-024 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | n + 1 distinct k values | 20 | There are (n + 1) distinct values for k (0, 1, 2, ..., n) | wc-math11-bt-v3-024 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 13. (a + b)¹ = a + b  ·  L30 (process)  ·  `mf-wc-math11-bt-v3-027`
- level reason: Part of formal mathematical induction proof required for class 11.
- why: The starting step of the induction proof verifies the formula for the simplest power, n = 1.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-027

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | n = 1: coefficients are 1 | 10 | Calculating the coefficients, 1C0 = 1 and 1C1 = 1. | wc-math11-bt-v3-027 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | n = 1 gives 2 terms | 15 | For n=1, there are 1+1=2 terms, and both coefficients are 1. | wc-math11-bt-v3-027 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 14. (1 + x)ⁿ  ·  L30 (formula)  ·  `mf-wc-math11-bt-v3-037`
- level reason: Standard form for power series in calculus and algebra.
- why: (1 + x)ⁿ = ⁿC₀ + ⁿC₁x + ⁿC₂x² + ..
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-037

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Power of x equals r | 20 | the power of x in any term is exactly equal to the 'r' value | wc-math11-bt-v3-037 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Starts with ⁿC₀ = 1 | 25 | Forgetting the first term ⁿC₀ (which is 1); students often start | wc-math11-bt-v3-037 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 15. Max ⁿCᵣ (n is odd)  ·  L30 (value)  ·  `mf-wc-math11-bt-v3-059`
- level reason: Complements the even-index case for completeness.
- why: Identifies the two equal greatest coefficients in an odd expansion.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-059

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Two central terms exist | 30 | This means there is no single middle term; instead, there are two central terms with equal coefficients. | wc-math11-bt-v3-059 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Values are identical | 25 | Because of the symmetry nCr = nC(n-r), these two values are mathematically identical. | wc-math11-bt-v3-059 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 16. r! | Product of r integers  ·  L40 (concept)  ·  `mf-wc-math11-bt-v3-060`
- level reason: Number theory property linked to binomial coefficients.
- why: Ensures binomial coefficients are always whole numbers.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-060

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | nCr is an integer | 35 | Since nCr = [n(n-1)...(n-r+1)] / r! must be an integer (as it counts the number of ways to pick objects) | wc-math11-bt-v3-060 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Requires positive integral r | 40 | It fails if r is not a positive integer. | wc-math11-bt-v3-060 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 17. (1 + x)ⁿ > 1 + nx  ·  L45 (formula)  ·  `mf-wc-math11-bt-v3-047`
- level reason: Application of binomial theorem for value comparison, common in competitive exams.
- why: Estimates the magnitude of large powers using the first two terms of the expansion.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-047

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | x > 0, n > 1 | 40 | Since all terms in this expansion are positive for positive x, we can say (1 + x)ⁿ > ⁿC₀ + ⁿC₁x. | wc-math11-bt-v3-047 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Expansion terms are positive | 50 | Since all terms in this expansion are positive for positive x, we can say (1 + x)ⁿ > ⁿC₀ + ⁿC₁x. | wc-math11-bt-v3-047 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 18. ⁿCᵣ = n/r · ⁿ⁻¹Cᵣ₋₁  ·  L45 (formula)  ·  `mf-wc-math11-bt-v3-057`
- level reason: Key algebraic manipulation for series and calculus integration.
- why: Reduces the order of a binomial coefficient to simplify summations.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-057

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Condition: r ≥ 1 | 35 | It holds for all positive integers n and r where r is at least 1. | wc-math11-bt-v3-057 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Fails if r = 0 | 40 | The result fails if r is zero as division by zero is undefined. | wc-math11-bt-v3-057 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 19. Remainder of aⁿ mod k  ·  L50 (process)  ·  `mf-wc-math11-bt-v3-061`
- level reason: Application of binomial theorem to competitive number theory.
- why: Standard method to find remainders of large powers using Binomial expansion.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-061

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Rewrite a as (kd ± 1) | 45 | This is most effective when a = 1 or -1, as 1^n is simply 1. | wc-math11-bt-v3-061 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Remainder of aⁿ is rⁿ mod k | 50 | the remainder of x^n is the same as the remainder of a^n divided by d. | wc-math11-bt-v3-061 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Correction: −1 mod 13 = 12 | 55 | In mathematics, if you get -1 mod 13, the actual remainder is 13 - 1 = 12. | wc-math11-bt-v3-061 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 20. NGT  ·  L65 (process)  ·  `mf-wc-math11-bt-v3-048`
- level reason: Advanced JEE topic involving inequalities and absolute values.
- why: Identifies the term with the largest absolute value in a binomial expansion.
- lint/fit: clean · schema: ok · sources: wc-math11-bt-v3-048

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | \|Tᵣ₊₁ / Tᵣ\| ≥ 1 | 40 | The NGT is the term with the largest absolute value, found by solving the inequality \|Tᵣ₊₁ / Tᵣ\| ≥ 1. | wc-math11-bt-v3-048 | yes / yes / yes / yes | pro (all_pro) | clean | → mf-wc-math11-bt-v3-054: This ratio test defines the Greatest Term, not the Linear Approximation formula. |
| 2 | r ≤ (n+1)\|b\| / (\|a\|+\|b\|) | 60 | This gives r ≤ (n+1)\|b\| / (\|a\|+\|b\|). Let the RHS be m. | wc-math11-bt-v3-048 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | m is integer: Tₘ, Tₘ₊₁ equal | 75 | If m is an integer, both Tₘ and Tₘ₊₁ are equal and greatest. | wc-math11-bt-v3-048 | yes / yes / yes / yes | pro (all_pro) | clean |  |
