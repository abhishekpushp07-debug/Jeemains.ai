# Sample sheet · jee-math-11-permutations-and-combinations · 20 of 50 factory sets (v2)

## 1. Tree Diagram  ·  L10 (process)  ·  `mf-wc-math11-pac-v3-004`
- level reason: Introductory visualization method
- why: Visual tool to trace outcomes of successive choices in small-scale probability/counting.
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-004

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Root represents start | 10 | Starting from a single root point, we draw branches for each possible choice | wc-math11-pac-v3-004 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Total ways = leaf count | 15 | total number of terminal points (leaves) at the end of the diagram represents the total number of possible outcomes | wc-math11-pac-v3-004 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Prevents overlap or omission | 25 | visual method is highly effective for small numbers of choices to ensure no overlap or omission occurs | wc-math11-pac-v3-004 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 2. N = m₁ × m₂ × … × mₖ  ·  L15 (formula)  ·  `mf-wc-math11-pac-v3-003`
- level reason: Generalization of the basic multiplication principle
- why: Extends the multiplication principle to handle complex, multi-stage decision sequences.
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-003

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Total = Product of all ways | 15 | total number of distinct ways to complete the entire sequence is the product m₁ × m₂ × ... × mₒ | wc-math11-pac-v3-003 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Needs independent options | 35 | principle remains valid as long as the number of options at each stage is independent of the specific choice made | wc-math11-pac-v3-003 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 3. ⁿPₙ = n!  ·  L15 (formula)  ·  `mf-wc-math11-pac-v3-020`
- level reason: Basic simplification of the general P formula
- why: Represents the total linear orderings of a complete set of distinct items.
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-020

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Uses 0! = 1 | 25 | Since 0! is defined as 1, the result is n! | wc-math11-pac-v3-020 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | All n objects are unique | 15 | applies only when all n objects are unique and all are being used | wc-math11-pac-v3-020 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | 4! = 24 | 10 | Arranging 4 different books on a shelf: n = 4. Number of ways = 4! = 4 × 3 × 2 × 1 = 24 | wc-math11-pac-v3-020 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 4. Position Constraints  ·  L20 (process)  ·  `mf-wc-math11-pac-v3-028`
- level reason: Basic application of the Fundamental Principle of Counting
- why: Simplifies permutations by fixing specific objects at specific ranks.
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-028

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Fixed rank ways: 1 | 15 | If a position is fixed with a specific object, it has exactly 1 way to be filled | wc-math11-pac-v3-028 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Arranges n−k objects | 25 | The remaining 'n-k' objects are then arranged in the remaining 'r-k' slots | wc-math11-pac-v3-028 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Reduces degrees of freedom | 40 | Fixing a rank is like removing a degree of freedom from the system | wc-math11-pac-v3-028 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 5. ⁿCᵣ Formula  ·  L20 (formula)  ·  `mf-wc-math11-pac-v3-040`
- level reason: Introduction to combinations and the factorial formula.
- why: Fundamental formula for selecting items where order does not matter.
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-040

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | ⁿCᵣ = n! / (r!(n − r)!) | 15 | the expression for combinations becomes n! divided by the product of r! and (n - r)!. | wc-math11-pac-v3-040 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Condition: 0 ≤ r ≤ n | 25 | It is valid for 0 ≤ r ≤ n. | wc-math11-pac-v3-040 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 6. ⁿCᵣ = n!/(r!(n−r)!)  ·  L20 (formula)  ·  `mf-wc-math11-pac-v3-064`
- level reason: from the card's own fields
- why: A combination is a selection of objects where order is not important
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-064

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | To calculate nC2, use n(n−1)/2 | 25 | To calculate nC2, use n(n-1)/2 | wc-math11-pac-v3-064 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | For 4C2, it is 4 × 3 / 2 = 6 | 35 | For 4C2, it is 4 × 3 / 2 = 6 | wc-math11-pac-v3-064 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Thus, nCr = nPr / r! | 25 | Thus, nCr = nPr / r! | wc-math11-pac-v3-064 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 7. ⁿ·Cr = ⁿCn−r  ·  L25 (formula)  ·  `mf-wc-math11-pac-v3-041`
- level reason: Core property of combinations used for simplification.
- why: Symmetry simplifies calculations when selecting more than half of the set.
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-041

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Picking r = Rejecting n − r | 20 | Choosing r objects is mathematically equivalent to rejecting (n-r) objects. | wc-math11-pac-v3-041 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Swap r! and (n − r)! | 25 | r! and (n - r)! can be swapped without changing the result. | wc-math11-pac-v3-041 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Use if r > n/2 | 30 | If r > n/2, calculate nC(n-r) instead. | wc-math11-pac-v3-041 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 8. 12! / (10! × 2!)  ·  L25 (process)  ·  `mf-wc-math11-pac-v3-089`
- level reason: Core arithmetic skill for nCr calculations.
- why: Technique for simplifying factorial ratios found in combination problems.
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-089

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Result = 66 | 25 | The expression reduces to (12 × 11) / 2 = 6 × 11 = 66 | wc-math11-pac-v3-089 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Cancel largest factorial | 20 | identify the largest factorial in the denominator to cancel against the numerator | wc-math11-pac-v3-089 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Result must be integer | 30 | The result must always be an integer | wc-math11-pac-v3-089 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 9. Σᵣ₌₀ⁿ ⁿCᵣ = 2ⁿ  ·  L30 (formula)  ·  `mf-wc-math11-pac-v3-056`
- level reason: Basic binomial identity used across probability and set theory.
- why: The sum of all combinations nC0 + nC1 + ..
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-056

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Objects must be distinct | 35 | The result holds only for distinct objects. | wc-math11-pac-v3-056 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | 2 choices per object | 15 | For each individual object, there are exactly two choices: either it is selected or it is not selected. | wc-math11-pac-v3-056 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 10. ¹²P₂ = 132  ·  L30 (process)  ·  `mf-wc-math11-pac-v3-091`
- level reason: Fundamental application of permutations in distinct role scenarios.
- why: Calculating permutations when selecting for distinct roles like Chairman.
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-091

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Roles are distinct | 35 | In problems where roles are distinct, such as Chairman and Vice-Chairman, the order of selection matters | wc-math11-pac-v3-091 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Calculated: 12 × 11 | 20 | Ways to pick C = 12. Remaining for VC = 11. Total = 12 × 11 = 132 ways | wc-math11-pac-v3-091 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 11. Maximum of ⁿCᵣ  ·  L35 (concept)  ·  `mf-wc-math11-pac-v3-061`
- level reason: Important for finding middle terms in expansions and maximum probabilities.
- why: For a fixed n, the combination value nCr is greatest at the middle: r = n/2 for even n, or r = (n±1)/2 for odd n.
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-061

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Peak: r = n/2 (even n) | 20 | For an even n, the peak occurs exactly at r = n/2. | wc-math11-pac-v3-061 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | r = (n ± 1)/2 (odd n) | 25 | For an odd n, there are two equal maximum values at r = (n-1)/2 and r = (n+1)/2. | wc-math11-pac-v3-061 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Symmetry: ⁿCᵣ = ⁿCₙ₋ᵣ | 15 | This symmetry arises because nCr = nC(n-r). | wc-math11-pac-v3-061 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 12. n! / p!  ·  L40 (concept)  ·  `mf-wc-math11-pac-v3-022`
- level reason: Extension of permutations to non-distinct sets
- why: Corrects the permutation count when some objects are indistinguishable.
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-022

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | p items are of same kind | 40 | if p objects are of the same kind, swapping them amongst themselves does not create a new, distinct arrangement | wc-math11-pac-v3-022 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | EGG anagrams: 3! / 2! = 3 | 35 | Arranging the letters of 'EGG': n = 3, p = 2 (two Gs). Unique ways = 3! / 2! = 6 / 2 = 3 | wc-math11-pac-v3-022 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 13. Variation of nPr  ·  L40 (concept)  ·  `mf-wc-math11-pac-v3-035`
- level reason: In-depth understanding of the permutation function
- why: Describes how the count of permutations changes with r.
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-035

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Maximized at r = n | 40 | The sequence reaches its maximum when r = n-1 and r = n | wc-math11-pac-v3-035 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Increases as r increases | 25 | number of permutations nPr increases as the number of objects selected (r) increases | wc-math11-pac-v3-035 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 14. Ways = (n − 1)! / 2  ·  L45 (formula)  ·  `mf-wc-math11-pac-v3-031`
- level reason: Adds reflectional symmetry to circular permutations
- why: Used when clockwise/anticlockwise orders are indistinguishable.
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-031

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Applies to flipable items | 35 | rule applies to beads, garlands, or any scenario where the 'front' and 'back' are indistinguishable | wc-math11-pac-v3-031 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Mirror images are same | 40 | Flipping turns a clockwise sequence into its anticlockwise mirror image | wc-math11-pac-v3-031 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Not for dinner tables | 50 | You cannot 'flip' a dinner table to turn a clockwise neighbor into an anticlockwise one | wc-math11-pac-v3-031 | yes / yes / yes / yes | pro (all_pro) | clean | → mf-wc-math11-pac-v3-030: Dinner tables are circular but not flipable, so they use (n-1)! without dividing by 2. |

## 15. Permu­tation: Fixed Start  ·  L45 (process)  ·  `mf-wc-math11-pac-v3-069`
- level reason: Intermediate technique for constrained counting.
- why: Simplifies complex arrangements by reducing the effective set size.
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-069

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Uses (n−1) objects | 40 | The remaining (n-1) positions are filled using the remaining (n-1) objects. | wc-math11-pac-v3-069 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Divide by p₁! p₂!... | 45 | we must divide by the factorial of their frequencies to avoid overcounting. | wc-math11-pac-v3-069 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Case: 6! / (3! × 2!) | 50 | Remaining are {0, 2, 2, 2, 4, 4}. Count of 2s is 3, count of 4s is 2. | wc-math11-pac-v3-069 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 16. n! / (p₁! p₂! ... pₖ!)  ·  L50 (formula)  ·  `mf-wc-math11-pac-v3-023`
- level reason: Generalization for complex permutation problems
- why: General rule for arranging a set with multiple groups of identical objects.
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-023

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | pᵢ: size of identical group | 45 | p₁ items of type 1, p₂ of type 2, and so on | wc-math11-pac-v3-023 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Unique items: size 1 group | 55 | The objects not in these groups are treated as groups of size 1, where 1! = 1 | wc-math11-pac-v3-023 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 17. N = n! / (a!b!c!)  ·  L50 (formula)  ·  `mf-wc-math11-pac-v3-059`
- level reason: JEE-relevant topic involving multinomial partitions and labeling.
- why: The number of ways to divide n distinct items into groups of size a, b, and c is n! / (a!b!c!), provided a+b+c = n.
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-059

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Condition: a + b + c = n | 10 | The number of ways to divide n distinct items into groups of size a, b, and c is n! / (a!b!c!), provided a+b+c = n. | wc-math11-pac-v3-059 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Groups must be distinct | 45 | This formula applies when the groups are distinct (e.g., given to different people or labeled A, B, C). | wc-math11-pac-v3-059 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 18. Σ ⁿCᵣ = 2ⁿ − 1  ·  L50 (formula)  ·  `mf-wc-math11-pac-v3-080`
- level reason: Important property of the binomial coefficients sum.
- why: Calculates the total number of non-empty subsets possible from n items.
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-080

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Sum for r=1 to n | 40 | Σᵣ₌₁ⁿ ⁿCᵣ = 2ⁿ - 1 | wc-math11-pac-v3-080 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Excludes nC0 | 55 | Including the empty selection (nC0 = 1) and getting 64 instead of 63 | wc-math11-pac-v3-080 | yes / yes / yes / yes | pro (all_pro) | clean | → mf-wc-math11-pac-v3-056: The sum 2^n includes nC0, whereas 2^n - 1 explicitly excludes it. |

## 19. String Method  ·  L60 (process)  ·  `mf-wc-math11-pac-v3-026`
- level reason: Intermediate logic for constrained permutations
- why: Technique for calculating permutations where specific items must remain adjacent.
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-026

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Treat k items as 1 block | 55 | first treat those k as one unit. This leaves us with (n - k + 1) items to arrange | wc-math11-pac-v3-026 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Arrange units: (n − k + 1)! | 65 | This leaves us with (n - k + 1) items to arrange. The number of ways to arrange these is (n - k + 1)! | wc-math11-pac-v3-026 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 20. INDEPEN­DENCE  ·  L70 (process)  ·  `mf-wc-math11-pac-v3-094`
- level reason: Standard JEE Word-Arrangement problem involving repeats and blocks.
- why: Counting arrangements with repeating letters (N=3, E=4, D=2).
- lint/fit: clean · schema: ok · sources: wc-math11-pac-v3-094

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | P = 12!/(3! 4! 2!) | 65 | P = (12!)/(3! 4! 2!) = 1,663,200 | wc-math11-pac-v3-094 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Vowels together: 16,800 | 80 | Ways = (8! / (3! 2!)) × (5! / 4!) = 3360 × 5 = 16,800 | wc-math11-pac-v3-094 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Block count: 5!/4! | 70 | Inside the block, the 5 vowels can be arranged in 5!/4! ways | wc-math11-pac-v3-094 | yes / yes / yes / yes | pro (all_pro) | clean |  |
