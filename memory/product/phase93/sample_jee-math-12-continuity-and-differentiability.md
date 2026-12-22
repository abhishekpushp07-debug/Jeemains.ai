# Sample sheet · jee-math-12-continuity-and-differentiability · 20 of 65 factory sets (v2)

## 1. lim x→c sin x = sin c  ·  L15 (formula)  ·  `mf-wc-math12-cad-v3-014`
- level reason: Basic trigonometric continuity is taught early in Class 12.
- why: Confirms that sine and cosine are continuous over all real numbers.
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-014

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Continuous on (−∞, ∞) | 15 | They are continuous on the entire real line (-∞, ∞). | wc-math12-cad-v3-014 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | No breaks or jumps | 25 | This proof shows the graph has no breaks or jumps for any real input. | wc-math12-cad-v3-014 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 2. (u ± v)'  ·  L15 (formula)  ·  `mf-wc-math12-cad-v3-095`
- level reason: First rule students learn after the limit definition.
- why: Linearity allows differentiating expressions term-by-term.
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-095

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Equals: u' ± v' | 10 | (u ± v)' = u' ± v' | wc-math12-cad-v3-095 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Needs: u, v differentiable | 40 | provided they are differentiable at the point of interest | wc-math12-cad-v3-095 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 3. Polynomial p(x)  ·  L20 (structure)  ·  `mf-wc-math12-cad-v3-009`
- level reason: Basic class of functions encountered in early calculus.
- why: Guarantees continuity for a vast class of algebraic functions.
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-009

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | lim p(x) = p(c) | 20 | the limit of a polynomial as x approaches c is simply found by direct substitution: lim p(x) = p(c). | wc-math12-cad-v3-009 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | No vertical asymptotes | 30 | The lack of denominators or roots involving variables ensures there are no values of x that make the function undefined or cause vertical asymptotes. | wc-math12-cad-v3-009 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 4. d/dx(uv)  ·  L20 (formula)  ·  `mf-wc-math12-cad-v3-045`
- level reason: Foundational rule for algebraic differentiation.
- why: The derivative of the product of two functions is the first times the derivative of the second plus the second times the derivative of the f
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-045

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | udv/dx + vdu/dx | 10 | d/dx(uv) = udv/dx + vdu/dx | wc-math12-cad-v3-045 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | u,v must be differentiable | 40 | If both u and v are differentiable at a point x, then their product is also differentiable | wc-math12-cad-v3-045 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 5. f(x) = xⁿ  ·  L20 (concept)  ·  `mf-wc-math12-cad-v3-090`
- level reason: Introduces basic calculus and graphical intuition of functions.
- why: The basic building block of polynomial growth and power functions.
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-090

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | n ↑: Steeper if x > 1 | 25 | the steepness of the curve is directly proportional to the power n for values of x > 1 | wc-math12-cad-v3-090 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | n ↑: Flatter if 0 < x < 1 | 35 | For 0 < x < 1, the curve with the higher power is actually flatter | wc-math12-cad-v3-090 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 6. (u/v)'  ·  L25 (formula)  ·  `mf-wc-math12-cad-v3-046`
- level reason: Standard tool for quotients and trig derivatives.
- why: Differentiate a fraction by: (denominator × derivative of numerator - numerator × derivative of denominator) all over denominator squared.
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-046

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | (u'v − uv')/v² | 10 | (u/v)' = (u'v - uv')/v² | wc-math12-cad-v3-046 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Denominator v(x) ≠ 0 | 35 | The rule is valid at all points where the denominator function v(x) is non-zero | wc-math12-cad-v3-046 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 7. Jump discon­tinuity  ·  L25 (concept)  ·  `mf-wc-math12-cad-v3-118`
- level reason: Introductory calculus concept for limit non-existence.
- why: A function is discontinuous if the left-hand limit (LHL) and right-hand limit (RHL) at a point are not equal, creating a 'jump' in the graph
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-118

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | LHL ≠ RHL | 20 | Because the LHL ≠ RHL, the limit does not exist at 0. | wc-math12-cad-v3-118 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Limit does not exist | 25 | Because the LHL ≠ RHL, the limit does not exist at 0. | wc-math12-cad-v3-118 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Needs lifting the pen | 15 | Graphically, this manifests as a gap that cannot be traced without lifting the pen. | wc-math12-cad-v3-118 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 8. d/dx(sin⁻¹ x)  ·  L30 (formula)  ·  `mf-wc-math12-cad-v3-036`
- level reason: Standard Class 12 Inverse Trig derivative
- why: The rate of change of the arcsine function is the reciprocal of √(1-x²) for |x| < 1.
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-036

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Equals 1/√(1 − x²) | 15 | The rate of change of the arcsine function is the reciprocal of √(1-x²) | wc-math12-cad-v3-036 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Valid for \|x\| < 1 | 45 | This derivative is defined only on the open interval (-1, 1). | wc-math12-cad-v3-036 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 9. Circle Parametrics dy/dx  ·  L30 (process)  ·  `mf-wc-math12-cad-v3-079`
- level reason: Basic application of the chain rule in parametric differentiation.
- why: Determines the tangent slope for circular paths without converting to Cartesian form.
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-079

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | dy/dx = -cot θ | 30 | For the parametric circle, dy/dx = -cot θ | wc-math12-cad-v3-079 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | dx/dθ = −a sin θ | 15 | Differentiating with respect to θ, we get dx/dθ = -a sin θ | wc-math12-cad-v3-079 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | dy/dx = −1 / (y/x) | 45 | dy/dx is always the negative reciprocal of the local position’s slope (y/x). | wc-math12-cad-v3-079 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 10. lim x→c [−f(x)] = −f(c)  ·  L30 (concept)  ·  `mf-wc-math12-cad-v3-182`
- level reason: Application of the algebra of limits for continuity proofs.
- why: Multiplying a continuous function f by a constant λ = -1 results in a new function -f that is also continuous.
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-182

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | No new breaks or jumps | 20 | reflection of the continuous graph across the x-axis, which does not introduce any breaks or jumps | wc-math12-cad-v3-182 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | h(x) = -\|x\| is continuous | 35 | negated function h(x) is continuous at x = 0 | wc-math12-cad-v3-182 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 11. y = e^x vs y = ln x  ·  L35 (concept)  ·  `mf-wc-math12-cad-v3-055`
- level reason: Visual and functional symmetry of inverses.
- why: Visualises the inverse relationship through reflection in y = x.
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-055

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Reflect across y = x | 35 | The graphs of y = e^x and y = logₑ x are mirror images of each other reflected in the line y = x. | wc-math12-cad-v3-055 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | ln x has intercept (1, 0) | 30 | The y-intercept of e^x at (0, 1) corresponds to the x-intercept of ln x at (1, 0). | wc-math12-cad-v3-055 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 12. f(x) = |x − a| + |x − b|  ·  L35 (concept)  ·  `mf-wc-math12-cad-v3-144`
- level reason: Introduces the subtle difference between continuity and smoothness.
- why: Standard tool for creating functions with exactly two non-differentiable points (corners).
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-144

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Corners at x = a and x = b | 40 | we create a graph with two distinct corners at x = a and x = b. | wc-math12-cad-v3-144 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | LHD ≠ RHD at corners | 45 | point where the left-hand derivative and right-hand derivative do not match | wc-math12-cad-v3-144 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 13. f(x) = [x]  ·  L40 (concept)  ·  `mf-wc-math12-cad-v3-017`
- level reason: Standard JEE example for jump discontinuities.
- why: The prototypical example of a jump discontinuity at integers.
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-017

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | LHL = c − 1 at integer c | 40 | [c - r] = c - 1 (the integer below) | wc-math12-cad-v3-017 | yes / yes / yes / yes | pro (all_pro) | clean | → mf-wc-math12-cad-v3-018: For [x], LHL is c-1; for sgn(x), the LHL at 0 is always -1 regardless of c. |
| 2 | RHL = c at integer c | 40 | while [c + r] = c. | wc-math12-cad-v3-017 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Continuous on (n, n+1) | 45 | At any non-integer point c, the function is constant in a small neighborhood, so it is continuous. | wc-math12-cad-v3-017 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 14. |x| < 1  ·  L40 (concept)  ·  `mf-wc-math12-cad-v3-102`
- level reason: Focuses on domain constraints and differentiability limits.
- why: Restricts the domain of the arcsine derivative to ensure it is real and finite.
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-102

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Needs: 1 − x² > 0 | 35 | expression under the square root, 1 - x², must be strictly greater than zero | wc-math12-cad-v3-102 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Fails at: x = ±1 | 45 | If x = ±1, the denominator becomes zero, making the derivative undefined | wc-math12-cad-v3-102 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Open interval: (−1, 1) | 40 | implies that x must lie in the open interval (-1, 1) | wc-math12-cad-v3-102 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 15. sin⁻¹(sin θ) = θ  ·  L45 (concept)  ·  `mf-wc-math12-cad-v3-042`
- level reason: Crucial for avoiding range errors in differentiation.
- why: Simplifying f⁻¹(f(x)) to x is only valid if x lies within the principal value branch; otherwise, a transformation is required.
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-042

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | θ ∈ [−π/2, π/2] | 20 | this equality holds strictly only when θ is in the range [-π/2, π/2] | wc-math12-cad-v3-042 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | θ ∈ (π/2, 3π/2] ⇒ π − θ | 75 | if θ is in (π/2, 3π/2], then sin⁻¹(sin θ) = π - θ | wc-math12-cad-v3-042 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 16. y = cos⁻¹((1 − x²)/(1 + x²))  ·  L45 (formula)  ·  `mf-wc-math12-cad-v3-117`
- level reason: Involves inverse trig substitutions and domain awareness.
- why: The substitution x = tan θ reduces the function to y = 2 tan⁻¹ x for x > 0, making differentiation straightforward.
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-117

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Substitution: x = tan θ | 30 | By substituting x = tan θ, where θ = tan⁻¹ x, the expression becomes cos⁻¹(cos 2θ) | wc-math12-cad-v3-117 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | y = 2 tan⁻¹ x for x > 0 | 40 | For x > 0, cos⁻¹((1 - x²)/(1 + x²)) = 2 tan⁻¹ x. Just differentiate 2 tan⁻¹ x. | wc-math12-cad-v3-117 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 17. y = √(e^√x)  ·  L50 (formula)  ·  `mf-wc-math12-cad-v3-158`
- level reason: Focuses on the application of chain rule to nested radical functions
- why: Demonstrates nested chain rule application with radicals and exponentials.
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-158

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Domain: x ≥ 0 | 15 | For the function f(x) = √(e^√x), the square root in the exponent √x requires x ≥ 0 | wc-math12-cad-v3-158 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | y' = e^√x/(4√x√(e^√x)) | 55 | f'(x) = [1 / (2√(e^√x))] · [e^√x] · [1 / (2√x)] | wc-math12-cad-v3-158 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 18. dy/dx = −y/x  ·  L55 (formula)  ·  `mf-wc-math12-cad-v3-110`
- level reason: JEE trick involving identities to avoid long differentiation.
- why: Simplification when the product of parametric coordinates is constant.
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-110

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | xy = constant ⇒ y' = −y/x | 40 | Differentiating xy = C implicitly with respect to x gives x(dy/dx) + y(1) = 0. Solving this yields dy/dx = -y/x. | wc-math12-cad-v3-110 | yes / yes / yes / yes | pro (all_pro) | clean | → mf-wc-math12-cad-v3-079: For a circle, y' = -x/y. The -y/x result comes from xy = c. |
| 2 | t ∈ (−1, 1) | 45 | This specific relation holds for any t in the domain (-1, 1). | wc-math12-cad-v3-110 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 19. y'/y = Σ uᵢ'/uᵢ − Σ vⱼ'/vⱼ  ·  L65 (formula)  ·  `mf-wc-math12-cad-v3-062`
- level reason: Pattern recognition for advanced logarithmic differentiation.
- why: Streamlines differentiation for messy products and quotients.
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-062

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Numerator terms: + u'/u | 55 | Taking log y = log u + log v + log w and differentiating gives y'/y = u'/u + v'/v + w'/w. | wc-math12-cad-v3-062 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Denominator terms: − v'/v | 60 | Terms in the numerator add their u'/u to the sum; terms in the denominator subtract their v'/v. | wc-math12-cad-v3-062 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 20. f(c)=0 ⇒ f(x)g(x) may be cont.  ·  L70 (concept)  ·  `mf-wc-math12-cad-v3-021`
- level reason: Higher level logic, often tested as a trap in JEE.
- why: Shows how a zero-value continuous function can 'fix' a discontinuity.
- lint/fit: clean · schema: ok · sources: wc-math12-cad-v3-021

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | May be continuous at c | 50 | can be continuous at c. | wc-math12-cad-v3-021 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Example: x · sgn(x) = \|x\| | 55 | the function h(x) = x · sgn(x) is simply \|x\|, which is continuous everywhere. | wc-math12-cad-v3-021 | yes / yes / yes / yes | pro (all_pro) | clean |  |
