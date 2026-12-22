# Sample sheet · jee-math-12-integrals · 20 of 42 factory sets (v2)

## 1. ∫ 1 dx = x + C  ·  L10 (formula)  ·  `mf-wc-math12-i-v3-007`
- level reason: Simplest integration rule for beginners.
- why: Computes the simplest integral, often appearing in multi-term problems.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-007

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Matches power rule for n=0 | 25 | This is the simplest case of the power rule where n = 0, as x^0 = 1. | wc-math12-i-v3-007 | yes / yes / yes / yes | pro (number, identity) | clean |  |
| 2 | Represents area of rectangle | 30 | Geometrically, this represents finding the area of a rectangle with a constant height of 1 | wc-math12-i-v3-007 | yes / yes / yes / yes | flash  | clean |  |

## 2. ∫ [f(x) + g(x)] dx  ·  L15 (process)  ·  `mf-wc-math12-i-v3-004`
- level reason: Basic operational property taught early in calculus.
- why: Allows breaking down complex integrals into simpler components.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-004

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | ∫ f(x) dx + ∫ g(x) dx | 15 | ∫ [f(x) + g(x)] dx = ∫ f(x) dx + ∫ g(x) dx | wc-math12-i-v3-004 | yes / yes / yes / yes | flash  | clean |  |
| 2 | Integration is linear | 40 | Integration is a linear operator, meaning it distributes over addition. | wc-math12-i-v3-004 | yes / yes / yes / yes | flash  | clean |  |

## 3. Even function: f(−x) = f(x)  ·  L15 (concept)  ·  `mf-wc-math12-i-v3-065`
- level reason: Foundational property for calculus and function theory.
- why: Identifies y-axis symmetry to simplify integration and graphing.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-065

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Graph: y-axis symmetry | 15 | Geometrically, this means if the point (x, y) is on the graph, then (-x, y) is also on the graph, creating a mirror image across the y-axis. | wc-math12-i-v3-065 | yes / yes / yes / yes | flash  | clean |  |
| 2 | Examples: cos(x), sec(x) | 25 | Common even functions include x to the power of any even integer, cos(x), sec(x), and any function of the form g(\|x\|). | wc-math12-i-v3-065 | yes / yes / yes / yes | flash  | clean |  |
| 3 | Constant functions are even | 30 | Constant functions are also technically even. | wc-math12-i-v3-065 | yes / yes / yes / yes | flash  | clean |  |

## 4. ∫ sin x dx  ·  L20 (formula)  ·  `mf-wc-math12-i-v3-009`
- level reason: Standard trigonometric integral with high trap potential.
- why: Fundamental for periodic functions; crucial to note the negative sign.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-009

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | x must be in radians | 40 | This formula assumes x is in radians. If x is in degrees, a conversion factor must be included. | wc-math12-i-v3-009 | yes / yes / yes / yes | flash  | clean |  |
| 2 | ∫ sin x over period is 0 | 45 | The integral of a sine wave over one full period (0 to 2π) is zero | wc-math12-i-v3-009 | yes / yes / yes / yes | pro (number) | clean |  |

## 5. ∫ₐ^b f(x) dx  ·  L20 (concept)  ·  `mf-wc-math12-i-v3-047`
- level reason: Introduction to definite integration
- why: Represents the net signed area bounded by a curve and the x-axis.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-047

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Value: F(b) − F(a) | 15 | if F is an antiderivative of f, the integral is F(b) − F(a) | wc-math12-i-v3-047 | yes / yes / yes / yes | pro (sign) | clean |  |
| 2 | Is signed area | 25 | representing the signed area between the curve and the x-axis | wc-math12-i-v3-047 | yes / yes / yes / yes | flash+calib  | clean |  |

## 6. ∫ 1/(a² + b²x²) dx  ·  L20 (formula)  ·  `mf-wc-math12-i-v3-143`
- level reason: Standard rational function integration
- why: Basic form for integrating rational functions with a sum of squares denominator.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-143

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Result: (1/(ab)) tan⁻¹(bx/a) + C | 15 | The antiderivative is (1/ak)tan⁻¹(kx/a). Here, a=2 and k=3 | wc-math12-i-v3-143 | yes / yes / yes / yes | pro (number, ratio, sign) | clean |  |
| 2 | Coeff: 1/(a·b) before tan⁻¹ | 40 | the coefficient in front of tan⁻¹ is 1/(a·b) | wc-math12-i-v3-143 | yes / yes / yes / yes | pro (flash_no, number, ratio, trap) | clean |  |

## 7. ∫ dx/√(x² − a²)  ·  L25 (formula)  ·  `mf-wc-math12-i-v3-027`
- level reason: Standard logarithmic integral form in Class 12
- why: Solves integrals involving hyperbolic-like geometry using logarithmic forms.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-027

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | log\|x + √(x² − a²)\| + C | 20 | The integral of 1/√(x² - a²) is log\|x + √(x² - a²)\| + C | wc-math12-i-v3-027 | yes / yes / yes / yes | pro (sign) | clean |  |
| 2 | Sub: x = a secθ | 45 | we use x = a secθ. Then dx = a secθ tanθ dθ | wc-math12-i-v3-027 | yes / yes / yes / yes | pro (identity, trap) | clean |  |

## 8. ∫ dx / √(1 − x²)  ·  L25 (formula)  ·  `mf-wc-math12-i-v3-100`
- level reason: Foundational formula for inverse trig integration.
- why: The basic integral leading to inverse trigonometric functions.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-100

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | sin⁻¹ x + C | 20 | Consequently, the indefinite integral ∫ dx/√(1-x²) yields sin⁻¹x + C. | wc-math12-i-v3-100 | yes / yes / yes / yes | pro (sign) | clean |  |
| 2 | −cos⁻¹ x + C | 35 | Alternatively, it can be written as -cos⁻¹x + C'. | wc-math12-i-v3-100 | yes / yes / yes / yes | pro (sign) | clean |  |
| 3 | Valid for \|x\| < 1 | 30 | This integral is valid only for \|x\| < 1, as the square root of a negative number is not real | wc-math12-i-v3-100 | yes / yes / yes / yes | pro (number, order, condition_domain) | clean |  |

## 9. x = a sin θ  ·  L25 (process)  ·  `mf-wc-math12-i-v3-151`
- level reason: Core trigonometric substitution technique
- why: Standard substitution to remove the radical √(a² − x²).
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-151

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | dx = a cos θ dθ | 20 | Setting x = a sinθ implies dx = a cosθ dθ. | wc-math12-i-v3-151 | yes / yes / yes / yes | pro (identity) | clean |  |
| 2 | cos θ = √(a² − x²)/a | 40 | must back-substitute using the relation sinθ = x/a and cosθ = √(a² - x²)/a. | wc-math12-i-v3-151 | yes / yes / yes / yes | pro (ratio, sign, identity) | clean |  |

## 10. Improper Fraction  ·  L30 (process)  ·  `mf-wc-math12-i-v3-031`
- level reason: Pre-requisite logic for partial fractions
- why: Essential division step before applying partial fractions to rational functions.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-031

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | deg(P) ≥ deg(Q) | 20 | If the degree of P(x) is equal to or greater than Q(x), it is improper | wc-math12-i-v3-031 | yes / yes / yes / yes | pro (order) | clean |  |
| 2 | P/Q = T + R/Q | 15 | P(x)/Q(x) = T(x) + R(x)/Q(x) | wc-math12-i-v3-031 | yes / yes / yes / yes | pro (ratio, sign, identity) | clean |  |
| 3 | deg(R) < deg(Q) | 35 | The remainder R(x) always has a lower degree than Q(x) | wc-math12-i-v3-031 | yes / yes / yes / yes | pro (order) | clean |  |

## 11. ∫ f(ax + b) dx  ·  L35 (formula)  ·  `mf-wc-math12-i-v3-018`
- level reason: Essential time-saving rule for linear transformations.
- why: A rapid shortcut for integrating functions with a linear inner term.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-018

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Result: (1/a)F(ax + b) + C | 30 | the integral is the anti-derivative divided by the coefficient 'a'. | wc-math12-i-v3-018 | yes / yes / yes / yes | pro (number, ratio, sign) | clean |  |
| 2 | Needs linear inner function | 45 | It only works when the substitution is strictly linear; x² or √x would require different steps. | wc-math12-i-v3-018 | yes / yes / yes / yes | flash+calib  | clean |  |

## 12. ∫ e^x [f(x)+f'(x)] dx  ·  L35 (formula)  ·  `mf-wc-math12-i-v3-042`
- level reason: High-frequency JEE pattern
- why: Extremely common JEE shortcut for integrals involving exponential functions.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-042

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Result is e^x f(x) + C | 30 | ∫ e^x [f(x) + f'(x)] dx = e^x f(x) + C | wc-math12-i-v3-042 | yes / yes / yes / yes | pro (sign) | clean |  |
| 2 | Only applies for e^x | 55 | It only applies when the exponential is exactly e^x or can be converted to that form | wc-math12-i-v3-042 | yes / yes / yes / yes | pro (condition_domain) | clean |  |

## 13. f(g(x)) g'(x) Pattern  ·  L40 (process)  ·  `mf-wc-math12-i-v3-017`
- level reason: Pattern recognition skill essential for JEE Calculus.
- why: The primary template for identifying the best substitution in an integrand.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-017

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Integral becomes ∫f(t) dt | 40 | simply becomes dt, leaving us with the simpler integral ∫f(t) dt. | wc-math12-i-v3-017 | yes / yes / yes / yes | flash+calib  | clean |  |
| 2 | g'(x) must be a multiplier | 50 | notice that its derivative g'(x) is multiplying the whole expression. | wc-math12-i-v3-017 | yes / yes / yes / yes | flash+calib  | clean |  |

## 14. ∫ sin⁻¹ x dx  ·  L40 (formula)  ·  `mf-wc-math12-i-v3-041`
- level reason: Standard JEE integration method
- why: Example of integrating inverse trigonometric functions using the 'multiply by 1' method.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-041

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | x sin⁻¹ x + √(1 − x²) + C | 40 | ∫ sin⁻¹ x dx = x sin⁻¹ x + √(1-x²) + C | wc-math12-i-v3-041 | yes / yes / yes / yes | pro (number, sign) | clean |  |
| 2 | Use 1 as second function | 25 | use '1' as the second function for integration by parts | wc-math12-i-v3-041 | yes / yes / yes / yes | pro (number) | clean |  |

## 15. ∫ √(a² − m²x²) dx  ·  L40 (process)  ·  `mf-wc-math12-i-v3-164`
- level reason: Integration technique involving both substitution and standard formula application.
- why: Standardizes integrands where the squared variable has a coefficient other than one.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-164

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Factor 1/m outside result | 45 | If you have √(a² - m²x²), the final result will have a factor of 1/m outside the standard formula result. | wc-math12-i-v3-164 | yes / yes / yes / yes | pro (number, ratio) | clean |  |
| 2 | Scales area by 1/m | 55 | equivalent to a horizontal scaling of the graph, which scales the total area by the reciprocal of the factor. | wc-math12-i-v3-164 | yes / yes / yes / yes | pro (number, ratio) | clean |  |

## 16. Property P₅  ·  L45 (formula)  ·  `mf-wc-math12-i-v3-074`
- level reason: Intermediate property leading to more famous shortcuts.
- why: Folds the interval [0, 2a] to analyze symmetry about the midpoint x = a.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-074

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Lower limit must be zero | 45 | It applies strictly when the lower limit is zero. | wc-math12-i-v3-074 | yes / yes / yes / yes | pro (order, trap) | clean |  |
| 2 | Foundation for Property P₆ | 50 | It serves as the foundation for proving Property P6, where the result simplifies to twice the integral or zero. | wc-math12-i-v3-074 | yes / yes / yes / yes | flash  | clean |  |

## 17. ∫ √(a² − x²) dx  ·  L50 (formula)  ·  `mf-wc-math12-i-v3-045`
- level reason: Key formula in Application of Integrals
- why: Essential formula for finding the area of circles and ellipses.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-045

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | x/2 √(a²−x²) + a²/2 sin⁻¹(x/a) | 50 | ∫ √(a²-x²) dx = x/2√(a²-x²) + a²/2sin⁻¹x/a + C | wc-math12-i-v3-045 | yes / yes / yes / yes | pro (number, ratio, sign) | clean |  |
| 2 | Domain: x ∈ [−a, a] | 55 | The formula requires the variable x to be within the domain [-a, a] | wc-math12-i-v3-045 | yes / yes / yes / yes | pro (condition_domain) | clean |  |

## 18. f(x) = |x sin πx|  ·  L55 (concept)  ·  `mf-wc-math12-i-v3-090`
- level reason: Tests critical thinking about modulus splitting vs. global positivity.
- why: An example of a modulus function that remains positive without splitting on [−1, 1].
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-090

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | f(x) = x sin πx on [−1, 1] | 50 | \|x sin π x\| = x sin π x for x ∈ [-1, 1] | wc-math12-i-v3-090 | yes / yes / yes / yes | pro (number, identity) | clean |  |
| 2 | f(x) is even function | 40 | The function x sin πx is an even function because (-x) sin(-πx) = (-x)(-sin πx) = x sin πx | wc-math12-i-v3-090 | yes / yes / yes / yes | pro (flash_no) | clean |  |
| 3 | x ≤ 0, sin πx ≤ 0 on [−1, 0] | 45 | For x in [-1, 0], x is negative and sin πx is negative, making their product positive. | wc-math12-i-v3-090 | yes / yes / yes / yes | pro (number, order) | clean |  |

## 19. Leibniz Rule  ·  L60 (process)  ·  `mf-wc-math12-i-v3-068`
- level reason: Class 12 calculus topic, frequent in JEE Advanced.
- why: Differentiates integrals with variable limits, essential for functional equations.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-068

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Needs f to be continuous | 50 | It assumes f is continuous. | wc-math12-i-v3-068 | yes / yes / yes / yes | pro (condition_domain) | clean |  |
| 2 | Constant limit gives zero | 25 | If the lower limit is a constant, its contribution to the derivative is always zero. | wc-math12-i-v3-068 | yes / yes / yes / yes | flash  | clean |  |

## 20. ∫₀^(π/2) log(sin x) dx  ·  L75 (value)  ·  `mf-wc-math12-i-v3-071`
- level reason: High-level specific result used to solve harder integrals.
- why: A famous definite integral result frequently used as a shortcut in JEE.
- lint/fit: clean · schema: ok · sources: wc-math12-i-v3-071

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Value: −(π/2) log 2 | 70 | The integral of log(sin x) from 0 to π/2 is a standard JEE constant equal to -(π/2) log 2. | wc-math12-i-v3-071 | yes / yes / yes / yes | pro (number, ratio, limit_special) | clean |  |
| 2 | Equals ∫₀^(π/2) log(cos x) dx | 60 | Remember ∫ log(sin x) = ∫ log(cos x) = - (π/2) log 2 for limits [0, π/2]. | wc-math12-i-v3-071 | yes / yes / yes / yes | pro (number, ratio, limit_special) | clean |  |
