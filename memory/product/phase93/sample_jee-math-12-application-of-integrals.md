# Sample sheet · jee-math-12-application-of-integrals · 20 of 39 factory sets (v2)

## 1. ∫ c dx from a to b  ·  L5 (formula)  ·  `mf-wc-math12-aoi-v3-075`
- level reason: Simplest geometric application of integration.
- why: Integrating a constant function y = c from x = a to x = b results in a rectangular area of magnitude c × (b - a).
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-075

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Area: c(b − a) | 5 | results in a rectangular area of magnitude c × (b - a) | wc-math12-aoi-v3-075 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Region is a rectangle | 5 | lines x = a and x = b is a rectangle. The height of the rectangle is c | wc-math12-aoi-v3-075 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 2. ∫ 0 dx from a to b  ·  L10 (formula)  ·  `mf-wc-math12-aoi-v3-076`
- level reason: Trivial yet important edge case for area theory.
- why: The area between a curve y = 0 and the x-axis is zero over any interval, since the strip height is zero.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-076

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Area = 0 | 10 | area between a curve y = 0 and the x-axis is zero over any interval | wc-math12-aoi-v3-076 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Height y = 0 at every point | 15 | height of every elementary strip (y) is 0. Consequently, the integrand is 0 | wc-math12-aoi-v3-076 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 3. ∫ y dx  ·  L15 (concept)  ·  `mf-wc-math12-aoi-v3-060`
- level reason: First principles definition of integration.
- why: Area under a curve is the limit of the sum of areas of infinitely thin rectangular strips as their width approaches zero.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-060

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Limit of Σ f(x)Δx | 15 | sum of these elementary areas Σ f(x)Δx converges to the definite integral ∫ y dx | wc-math12-aoi-v3-060 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Assumes f is continuous | 30 | The process assumes the function is continuous on the closed interval [a, b] | wc-math12-aoi-v3-060 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | y: height, dx: width | 10 | Think of 'dx' as the width and 'y' as the height of a tiny rectangle; integration 'adds' them up | wc-math12-aoi-v3-060 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 4. Antide­rivative  ·  L15 (concept)  ·  `mf-wc-math12-aoi-v3-087`
- level reason: Introduced at the very start of integral calculus
- why: The fundamental concept that links rates of change back to original functions for area calculation.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-087

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | ∫ f(x) dx = F(x) + C | 10 | result is always defined up to an arbitrary constant C | wc-math12-aoi-v3-087 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | C cancels in area | 25 | it cancels out in definite area calculations | wc-math12-aoi-v3-087 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 5. Circular Limits: 0 to a  ·  L20 (process)  ·  `mf-wc-math12-aoi-v3-018`
- level reason: Fundamental setup for definite integration in AOI.
- why: Defines the integration interval for calculating the first-quadrant area of a circle.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-018

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | x is 0 on y-axis | 10 | the leftmost point in the first quadrant is on the y-axis, where x = 0. | wc-math12-aoi-v3-018 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | x is a on x-axis | 10 | The rightmost point is on the x-axis, where x = a. | wc-math12-aoi-v3-018 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 6. Integration Power Rule  ·  L20 (formula)  ·  `mf-wc-math12-aoi-v3-095`
- level reason: Foundational formula for all application of integrals problems.
- why: Essential shortcut for integrating polynomial terms and power functions.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-095

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | ∫ xⁿ dx = xⁿ⁺¹/(n+1) + C | 15 | ∫ xⁿ dx = (xⁿ⁺¹)/(n+1) + C | wc-math12-aoi-v3-095 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Condition: n ≠ −1 | 25 | power rule for integration as established by Wallis for any n ≠ -1. | wc-math12-aoi-v3-095 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Formalized by: John Wallis | 20 | John Wallis introduced the infinity symbol and formalised the treatment of sequences. | wc-math12-aoi-v3-095 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 7. f(x, y) = f(x, −y)  ·  L25 (concept)  ·  `mf-wc-math12-aoi-v3-052`
- level reason: Basics of symmetry-based area reduction in calculus.
- why: A curve is symmetric about the x-axis if its equation remains unchanged when y is replaced by -y, like y² = 4ax.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-052

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Applies to y² = 4ax | 25 | For a parabola y² = 4ax, replacing y with (-y) results in (-y)² = 4ax, which simplifies back to the original equation | wc-math12-aoi-v3-052 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Total Area = 2 × Upper Area | 30 | the total area bounded by the curve and a vertical line is exactly twice the area of the region above the x-axis | wc-math12-aoi-v3-052 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 8. y = x|x|  ·  L25 (concept)  ·  `mf-wc-math12-aoi-v3-082`
- level reason: Introduced when learning to integrate functions with absolute values
- why: A standard example of a signed parabola used to teach piecewise integration and symmetry.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-082

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | y = x² for x ≥ 0 | 20 | For x ≥ 0, y = x² | wc-math12-aoi-v3-082 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | y = −x² for x < 0 | 20 | and for x < 0, y = -x² | wc-math12-aoi-v3-082 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Area on [−1, 1] = 2/3 | 30 | total geometric area is 1/3 + 1/3 = 2/3 | wc-math12-aoi-v3-082 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 9. A = ∫aβ f(x) dx  ·  L30 (formula)  ·  `mf-wc-math12-aoi-v3-001`
- level reason: Introduction to application of integrals in Class 12.
- why: Fundamental formula for finding the geometric area under a continuous curve using integration.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-001

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Interval: [a, b] | 15 | The method assumes the function is defined and integrable over the interval [a, b]. | wc-math12-aoi-v3-001 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Limits: ordinates x=a, x=b | 10 | area of a region bounded by a continuous curve y = f(x), the x-axis, and two specific vertical lines called ordinates | wc-math12-aoi-v3-001 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 10. A = ∫ x dy  ·  L30 (formula)  ·  `mf-wc-math12-aoi-v3-031`
- level reason: Introduces area calculation using y-axis integration, a standard JEE technique.
- why: Calculates area relative to the y-axis, ideal for horizontal parabolas.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-031

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | x is horizontal strip height | 25 | This identifies x as the 'height' of a horizontal strip relative to the y-axis. | wc-math12-aoi-v3-031 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Check x > 0 or x < 0 | 40 | Always check if the region lies to the right (x > 0) or left (x < 0) of the y-axis | wc-math12-aoi-v3-031 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 11. A = 4 ∫₀^a √(a² − y²) dy  ·  L35 (process)  ·  `mf-wc-math12-aoi-v3-021`
- level reason: Alternative integration method for the same geometric shape.
- why: Calculation of circular area using horizontal strips instead of vertical ones.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-021

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | x = √(a² − y²) | 25 | For a circle x² + y² = a², we solve for x in terms of y: x = √(a² - y²). | wc-math12-aoi-v3-021 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Limits must be y-values | 40 | Using x-axis limits (a, b) while integrating with respect to dy; limits must match the variable | wc-math12-aoi-v3-021 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 12. A = ∫ g(y) dy from c to d  ·  L35 (process)  ·  `mf-wc-math12-aoi-v3-072`
- level reason: Introduction of horizontal integration as an alternative coordinate view.
- why: When a curve is defined as x in terms of y, integrate with respect to y using horizontal strips x dy between y=c and y=d.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-072

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Strip: width dy, length x | 25 | horizontal strip of width dy and length x. The elementary area is dA = x dy | wc-math12-aoi-v3-072 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Use if y = const boundaries | 30 | Use horizontal strips if the boundary lines are given as y = constant | wc-math12-aoi-v3-072 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 13. ∫√(a²−x²)dx Formula  ·  L40 (formula)  ·  `mf-wc-math12-aoi-v3-017`
- level reason: Requires memorization and application of a complex antiderivative.
- why: Direct antiderivative used to evaluate the area of circular and elliptical segments.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-017

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Term 2: (a²/2) sin⁻¹(x/a) | 40 | the second term, (a²/2)arcsin(x/a), represents the area of the circular sector itself. | wc-math12-aoi-v3-017 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Angles must be in radians | 45 | the arcsin(x/a) term must use the principal branch, meaning the output angle is in radians. | wc-math12-aoi-v3-017 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | At x = a, first term is 0 | 30 | At the upper limit x = a, the first term always becomes zero since √(a² - a²) = 0. | wc-math12-aoi-v3-017 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 14. ∫√(a² − x²) dx  ·  L40 (formula)  ·  `mf-wc-math12-aoi-v3-035`
- level reason: Focuses on the integration technique required for bounded circular regions.
- why: Standard integral for circular areas and first quadrant sectors.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-035

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Term 2 has a²/2 factor | 45 | Forgetting the (a²/2) factor in the sine-inverse term of the integration formula. | wc-math12-aoi-v3-035 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Needs y > 0 for semicircle | 40 | It applies strictly to the positive root for the upper semicircle. | wc-math12-aoi-v3-035 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 15. dA = x dy  ·  L45 (concept)  ·  `mf-wc-math12-aoi-v3-007`
- level reason: Secondary method of integration along the other axis.
- why: Alternative strip orientation used for regions bounded by the y-axis.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-007

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Integrand must be in y | 40 | If you see 'dy' in the integral, the function inside must be in terms of y. | wc-math12-aoi-v3-007 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Length: x = g(y) | 25 | The length of this strip is the distance from the y-axis to the curve, which is the value of x | wc-math12-aoi-v3-007 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 16. A = ∫ |f(x)| dx  ·  L45 (process)  ·  `mf-wc-math12-aoi-v3-080`
- level reason: Key concept for physical area vs. net integral value.
- why: Total area is the sum of absolute values of integrals for regions above and below the x-axis to prevent cancellation of values.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-080

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Below x-axis: integral is < 0 | 30 | curve y = f(x) lies below the x-axis, the definite integral results in a negative value | wc-math12-aoi-v3-080 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | A = \|A₁\| + A₂ + \|A₃\|... | 50 | total area A is given by \|A₁\| + A₂ + \|A₃\|... where each Aᵢ represents the integral | wc-math12-aoi-v3-080 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 17. y dx vs x dy  ·  L50 (process)  ·  `mf-wc-math12-aoi-v3-062`
- level reason: Efficiency decision based on curve orientation and boundary changes.
- why: Select the axis of integration (dx or dy) based on which variable is easier to express as a function and which results in fewer region split
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-062

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Vertical strips: y dx | 40 | Vertical strips are preferred when the boundaries are easily expressed as y = f(x) | wc-math12-aoi-v3-062 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Horizontal strips: x dy | 50 | If the boundary is naturally x = g(y), or if vertical strips would require splitting the area into multiple integrals | wc-math12-aoi-v3-062 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Choice is for ease | 45 | The choice is purely for computational ease; the result is identical | wc-math12-aoi-v3-062 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 18. Area to x-axis  ·  L50 (process)  ·  `mf-wc-math12-aoi-v3-097`
- level reason: Covers partitioning and absolute value application in definite integrals.
- why: Ensures negative regions below the axis are counted as positive physical area.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-097

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Split at: zeros of function | 40 | must partition the region at the zeros of the function. | wc-math12-aoi-v3-097 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Area below: use \|∫ f(x) dx\| | 45 | area below the axis must be treated with a negative sign in the integral | wc-math12-aoi-v3-097 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 19. Trig Area Symmetry  ·  L55 (concept)  ·  `mf-wc-math12-aoi-v3-058`
- level reason: Advanced use of periodicity to simplify definite integrals.
- why: Exploit the periodic nature of sine and cosine to simplify complex integration intervals into multiples of fundamental segments.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-058

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | One hump area = 2 | 40 | One full hump of y = sin x or y = cos x (width π) has area 2 square units | wc-math12-aoi-v3-058 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Area of [0, nπ] = n × 2 | 60 | When calculating the total area over a large interval [0, nπ], one can simply integrate over one half-period and multiply by n | wc-math12-aoi-v3-058 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Full period integral = 0 | 50 | Integrating over a full period [0, 2π] directly for area, which results in zero because positive and negative regions cancel out | wc-math12-aoi-v3-058 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 20. Integrable function  ·  L60 (concept)  ·  `mf-wc-math12-aoi-v3-099`
- level reason: Deepens the concept of why integrals work for complex functions.
- why: Ensures the area under a curve is a mathematically sound, finite value.
- lint/fit: clean · schema: ok · sources: wc-math12-aoi-v3-099

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Needs: limit is finite | 55 | If this limit exists and is finite, the function is 'integrable'. | wc-math12-aoi-v3-099 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Handles: discontinuities | 70 | allows us to handle holes or discontinuities in curves, | wc-math12-aoi-v3-099 | yes / yes / yes / yes | pro (all_pro) | clean |  |
