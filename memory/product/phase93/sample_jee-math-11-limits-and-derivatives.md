# Sample sheet · jee-math-11-limits-and-derivatives · 20 of 68 factory sets (v2)

## 1. Scalar Multiple Rule  ·  L10 (formula)  ·  `mf-wc-math11-lad-v3-018`
- level reason: Introductory level property of linear operators.
- why: Simplifies limit problems by removing constant factors from the operator.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-018

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | lim [k·f(x)] = k·lim f(x) | 10 | A constant factor can be moved outside the limit operator. | wc-math11-lad-v3-018 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | k is a real number constant | 15 | When a function is multiplied by a real number constant k | wc-math11-lad-v3-018 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 2. Secant slope  ·  L15 (concept)  ·  `mf-wc-math11-lad-v3-006`
- level reason: Geometric foundation for rates of change.
- why: Visualizes the average rate of change between two points on a curve.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-006

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | m = (y₂ − y₁)/(x₂ − x₁) | 10 | calculated as the vertical rise (change in s) divided by the horizontal run (change in t) | wc-math11-lad-v3-006 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Equals average velocity | 20 | is numerically equal to the average velocity over that interval | wc-math11-lad-v3-006 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 3. d/dx(cot x)  ·  L15 (formula)  ·  `mf-wc-math11-lad-v3-060`
- level reason: Standard NCERT derivative of a trigonometric function.
- why: Fundamental trigonometric derivative needed for integration and calculus-based physics.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-060

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Value: −csc² x | 15 | The derivative is -1 / sin² x, or -csc² x. | wc-math11-lad-v3-060 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Exists where sin x ≠ 0 | 40 | It exists everywhere except where sin x = 0. | wc-math11-lad-v3-060 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 4. −1 ≤ sin x ≤ 1  ·  L15 (concept)  ·  `mf-wc-math11-lad-v3-138`
- level reason: Standard properties of trigonometric functions.
- why: Defines the bounded range of the sine function for all real x.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-138

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Period is 2π | 15 | The graph of y = sin x is a periodic wave with a period of 2π. | wc-math11-lad-v3-138 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | x = π/2: sin x = 1 | 20 | the graph shows that as we move along the x-axis from either side toward π/2, the height of the curve converges to exactly 1. | wc-math11-lad-v3-138 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Continuous: no breaks | 30 | Because the curve is continuous and has no breaks, the limit at any point is simply the y-coordinate | wc-math11-lad-v3-138 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 5. Quotient Rule for Limits  ·  L18 (formula)  ·  `mf-wc-math11-lad-v3-017`
- level reason: Foundational rule for rational function analysis.
- why: Essential for evaluating limits of rational functions where the divisor is non-zero.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-017

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | lim f/g = (lim f)/(lim g) | 15 | The limit of a ratio is the ratio of the limits | wc-math11-lad-v3-017 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Denominator limit ≠ 0 | 40 | the limit of the divisor g(x) must be non-zero. | wc-math11-lad-v3-017 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 6. lim(x→0) sin(ax)/(bx) = a/b  ·  L20 (formula)  ·  `mf-wc-math11-lad-v3-044`
- level reason: Entry-level calculus limit evaluation.
- why: When the sine argument and the denominator have different coefficients, the limit is the ratio of those coefficients.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-044

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Value is ratio a/b | 15 | leaving the constant ratio a/b. This technique of balancing coefficients is the primary method | wc-math11-lad-v3-044 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Condition: x → 0 | 40 | Forgetting that this rule only works when x approaches zero. | wc-math11-lad-v3-044 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Substitute: sin(kx) → kx | 25 | for x→0, replace sin(kx) with kx directly in the fraction and simplify. | wc-math11-lad-v3-044 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 7. P(a, f(a)), Q(a+h, f(a+h))  ·  L20 (structure)  ·  `mf-wc-math11-lad-v3-086`
- level reason: Geometric setup for the derivative
- why: Sets up the coordinates for the geometric definition of a derivative.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-086

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | h: horizontal distance | 10 | The horizontal distance between them is h | wc-math11-lad-v3-086 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Δf: vertical distance | 10 | the vertical distance is f(a+h) - f(a) | wc-math11-lad-v3-086 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 8. Equality of Limits  ·  L25 (concept)  ·  `mf-wc-math11-lad-v3-030`
- level reason: Theoretical basis for the most common limit-solving technique.
- why: Allows cancelling factors that cause 0/0 forms by ignoring the single point of failure.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-030

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | f(x)=g(x) ∀ x≠a ⇒ limf=limg | 20 | f(x) = g(x) ∀ x ≠ a ⇒ limx → a f(x) = limx → a g(x) | wc-math11-lad-v3-030 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Justifies 0/0 cancellations | 40 | This principle justifies the common practice of 'canceling' common factors that evaluate to 0/0. | wc-math11-lad-v3-030 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 9. d/dx(sin x) = cos x  ·  L25 (formula)  ·  `mf-wc-math11-lad-v3-057`
- level reason: Standard trigonometric derivative.
- why: The rate of change of the sine function at any point x is exactly equal to the cosine of that value.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-057

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | f'(0) = 1 | 25 | Find the derivative of f(x) = sin x at x = 0. f'(0) = cos(0) = 1. | wc-math11-lad-v3-057 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Slope is 0 at peaks | 30 | At the peaks and troughs of sin x, the slope is 0 | wc-math11-lad-v3-057 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 10. Graphical Limit  ·  L25 (concept)  ·  `mf-wc-math11-lad-v3-176`
- level reason: Graphical method for checking limit existence.
- why: Visualizes convergence and continuity at a specific point on a curve.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-176

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Limit: height graph intends | 25 | The limit is the height the graph 'intends' to reach, regardless of whether there is a hole at that point or not. | wc-math11-lad-v3-176 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | LHL = RHL on graph | 30 | This visual convergence confirms that the left-hand limit and right-hand limit are identical. | wc-math11-lad-v3-176 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Continuous: lim f(x) = f(a) | 35 | In continuous functions like this, the limit coincides with the point (2, 6) on the graph. | wc-math11-lad-v3-176 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 11. lim(sin x)/x = 1  ·  L30 (formula)  ·  `mf-wc-math11-lad-v3-041`
- level reason: Foundational trigonometric limit for Class 11 and JEE.
- why: Fundamental trigonometric limit; handles 0/0 indeterminate forms in calculus.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-041

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Requires x in radians | 40 | The limit of sin x / x as x tends to 0 is 1, provided x is measured in radians. | wc-math11-lad-v3-041 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Angle must match denominator | 45 | the sine argument and denominator must match before applying the limit. | wc-math11-lad-v3-041 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 12. s = 4.9t²  ·  L30 (formula)  ·  `mf-wc-math11-lad-v3-134`
- level reason: Classic physics context for calculus limits
- why: Standard free-fall distance relation used in calculus rate-of-change problems.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-134

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Assumes zero initial velocity | 25 | This formula assumes zero initial velocity and ignores air resistance | wc-math11-lad-v3-134 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Continuous for t ≥ 0 | 35 | This function is continuous and differentiable for all t ≥ 0 | wc-math11-lad-v3-134 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Distance grows with t² | 20 | The square of time means distance grows faster as time passes; the body doesn't just fall, it speeds up | wc-math11-lad-v3-134 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 13. Instant­aneous velocity  ·  L35 (concept)  ·  `mf-wc-math11-lad-v3-003`
- level reason: Key transition from algebra to differential calculus.
- why: Determines the exact velocity at a single moment by shrinking the time interval.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-003

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Requires smooth behavior | 45 | assumes that the function's behavior is smooth and predictable as the interval vanishes | wc-math11-lad-v3-003 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Exists if avg v converges | 50 | If the average velocities do not converge to a single value, the instantaneous velocity does not exist | wc-math11-lad-v3-003 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 14. f'(a) = limh→0 [Δf/h]  ·  L40 (formula)  ·  `mf-wc-math11-lad-v3-008`
- level reason: Introduction to formal calculus definitions.
- why: The formal definition of a derivative from first principles using a vanishing interval.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-008

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Uses interval h → 0 | 35 | taking the limit of this expression as h approaches zero | wc-math11-lad-v3-008 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | h can be positive or negative | 55 | h can be positive (approaching from the right) or negative (approaching from the left) | wc-math11-lad-v3-008 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 15. f'(a) = tan ψ  ·  L40 (concept)  ·  `mf-wc-math11-lad-v3-087`
- level reason: Geometric interpretation of differentiation
- why: Connects the analytical derivative to the geometry of tangents.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-087

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | ψ: angle of tangent | 40 | f'(a) = tan ψ | wc-math11-lad-v3-087 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | f'(a) = 0: tangent is horizontal | 30 | If the tangent is horizontal, the derivative is 0 | wc-math11-lad-v3-087 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Chord → Tangent as h → 0 | 35 | As h tends to 0, point Q approaches P, and the chord PQ approaches the tangent line at P | wc-math11-lad-v3-087 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 16. Solving Parameters  ·  L45 (process)  ·  `mf-wc-math11-lad-v3-038`
- level reason: Common JEE problem type requiring algebraic manipulation of limits.
- why: Uses LHL = RHL to find unknown constants in piecewise functions.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-038

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Set LHL = RHL | 40 | Setting LHL = RHL creates a linear equation. | wc-math11-lad-v3-038 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Uses transition point x = c | 35 | We calculate the LHL by taking the limit of the branch defined for x < c | wc-math11-lad-v3-038 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 17. 0/0 form resolution  ·  L45 (process)  ·  `mf-wc-math11-lad-v3-191`
- level reason: Standard technique for JEE rational function limits.
- why: Method to evaluate rational limits when direct substitution fails.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-191

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Factor out (x − a) | 40 | According to the Factor Theorem, both polynomials must contain (x-a) as a factor. | wc-math11-lad-v3-191 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | x ≠ a allows cancellation | 50 | Since the limit process examines x approaching a but never x=a, we can safely cancel the common factors. | wc-math11-lad-v3-191 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 18. f'(a) = lim [f(x)−f(a)]/[x−a]  ·  L50 (formula)  ·  `mf-wc-math11-lad-v3-081`
- level reason: Advanced limit recognition using calculus definitions
- why: Converts complex 0/0 limits into simple derivative evaluations.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-081

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Matches x → a limit | 45 | If f is differentiable at x = a, then the limit of [f(x) - f(a)] / [x - a] as x → a is f'(a) | wc-math11-lad-v3-081 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | lim (sin x)/x = cos 0 | 50 | limit of (sin x / x) as x → 0 is simply the derivative of sin x at x = 0 | wc-math11-lad-v3-081 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 19. Multiplicity of (x − a)  ·  L55 (concept)  ·  `mf-wc-math11-lad-v3-192`
- level reason: Advanced comparison of polynomial vanishing rates.
- why: Determines the outcome of a 0/0 limit based on the dominance of terms.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-192

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Undefined if k < l | 50 | If the denominator has a higher power of the vanishing factor (k < l), the expression behaves like 1/(x-a)^(l-k). | wc-math11-lad-v3-192 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Non-zero const if k = l | 45 | If k = l, the limit is a non-zero constant. | wc-math11-lad-v3-192 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 20. lim [x] at integers  ·  L70 (concept)  ·  `mf-wc-math11-lad-v3-027`
- level reason: Requires understanding of piece-wise functions and directional limits.
- why: Demonstrates limit non-existence due to step discontinuities.
- lint/fit: clean · schema: ok · sources: wc-math11-lad-v3-027

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Limit does not exist at k | 65 | limit of [x] does not exist at any integer k because the left-hand and right-hand limits are always different. | wc-math11-lad-v3-027 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | LHL = k − 1 | 70 | approach k from the left (x < k), the value is constant at k - 1. | wc-math11-lad-v3-027 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | RHL = k | 70 | approach k from the right (x > k), the value is constant at k. | wc-math11-lad-v3-027 | yes / yes / yes / yes | pro (all_pro) | clean |  |
