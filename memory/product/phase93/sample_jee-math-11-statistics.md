# Sample sheet · jee-math-11-statistics · 20 of 28 factory sets (v2)

## 1. Variance (σ²)  ·  L15 (formula)  ·  `mf-wc-math11-s-v3-081`
- level reason: Standard introductory formula for statistics.
- why: Standardizes the measure of scatter by calculating the average squared deviation.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-081

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Is always non−negative | 25 | This value indicates how much, on average, the observations deviate from the center. It is always non-negative. | wc-math11-s-v3-081 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Units are squared | 30 | Variance is expressed in the square of the original units; for example, if xᵢ is in meters, σ² is in square meters. | wc-math11-s-v3-081 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 2. Assumed Mean a  ·  L15 (concept)  ·  `mf-wc-math11-s-v3-140`
- level reason: Standard parameters for grouping data.
- why: Choosing a central value as the origin reduces large data to smaller, manageable deviations.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-140

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | a is near the middle | 10 | The assumed mean 'a' is chosen from the data, often near the middle. | wc-math11-s-v3-140 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | a is where uᵢ is zero | 25 | In a table, 'a' is the xᵢ value where the step-deviation dᵢ is zero. | wc-math11-s-v3-140 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 3. Dispersion  ·  L20 (concept)  ·  `mf-wc-math11-s-v3-002`
- level reason: Introductory concept for variability in Class 11 Statistics
- why: It quantifies the variability and spread of observations around a center.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-002

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Measures scatter or spread | 10 | Dispersion measures the scatter or spread of observations in a distribution | wc-math11-s-v3-002 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Small: high consistency | 25 | A small dispersion suggests that the data points are very close to the center, indicating high consistency | wc-math11-s-v3-002 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Large: less predictability | 25 | A large dispersion indicates a wide variety in the data, suggesting less predictability | wc-math11-s-v3-002 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 4. Median (M)  ·  L20 (process)  ·  `mf-wc-math11-s-v3-004`
- level reason: Standard positional measure of center
- why: It splits sorted data into two equal halves, resisting outliers.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-004

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Pos: (n+1)/2 if n is odd | 20 | If the number of observations n is odd, the median is the value at position (n+1)/2 | wc-math11-s-v3-004 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Not affected by outliers | 30 | The median is a measure of central tendency that is not affected by extreme outliers | wc-math11-s-v3-004 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Requires sorted data | 15 | observations must first be arranged in ascending or descending order | wc-math11-s-v3-004 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 5. x = (Σ fᵢ xᵢ)/N  ·  L20 (formula)  ·  `mf-wc-math11-s-v3-022`
- level reason: Application of the mean to frequency-based datasets.
- why: The mean is the weighted average where each value xi is multiplied by its frequency fi, summed, and then divided by the total N.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-022

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | fᵢ acts as a weight | 25 | The frequency fi acts as a weight | wc-math11-s-v3-022 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Σ fᵢ xᵢ is the total sum | 20 | sum of these products, Σ(fi * xi), gives the total sum | wc-math11-s-v3-022 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 6. Σn²  ·  L20 (formula)  ·  `mf-wc-math11-s-v3-079`
- level reason: Fundamental identity used as a building block for variance.
- why: Essential for calculating variance and sums of squares in sequences and statistics.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-079

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Σᵢ₌₁ⁿ i² = n(n+1)(2n+1)/6 | 15 | The sum 1² + 2² + ... + n² is calculated using the algebraic formula n(n+1)(2n+1)/6. | wc-math11-s-v3-079 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Condition: starts at 1 | 35 | It applies only when the sequence begins at 1 and increases by 1. | wc-math11-s-v3-079 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Grows proportional to n³ | 25 | The sum grows faster than the sum of natural numbers, proportional to n³, because each new term is a square. | wc-math11-s-v3-079 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 4 | For n = 10, sum is 385 | 20 | Memorize the result for small n: n=10 is 385, n=5 is 55. | wc-math11-s-v3-079 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 7. uᵢ = (xᵢ − a)/h  ·  L20 (formula)  ·  `mf-wc-math11-s-v3-139`
- level reason: Introduces the standard step-deviation method for frequency distributions.
- why: Scaling and shifting data simplifies arithmetic when calculating the mean of large values.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-139

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | uᵢ: Step-deviation | 15 | Step-deviation is a refinement of the shortcut method. After shifting the origin by 'a', we divide the resulting deviations by the class width 'h' | wc-math11-s-v3-139 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Represents change of scale | 25 | we divide the resulting deviations by the class width 'h', where dᵢ = (xᵢ - a) / h. This represents a change of scale. | wc-math11-s-v3-139 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 8. Consistency  ·  L25 (concept)  ·  `mf-wc-math11-s-v3-007`
- level reason: Practical application of dispersion in data analysis
- why: High consistency (low dispersion) indicates reliable and stable data.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-007

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Low dispersion: consistent | 25 | When the dispersion is low, the observations are very close to the mean, implying that the central tendency is a highly accurate representation | wc-math11-s-v3-007 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Zero spread: values same | 15 | For a set where all values are identical, the dispersion is zero | wc-math11-s-v3-007 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 9. Coeff. of M.D.  ·  L30 (formula)  ·  `mf-wc-math11-s-v3-031`
- level reason: Introduces relative measures after absolute measures.
- why: Allows comparison of variability between datasets with different units or magnitudes.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-031

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Is a dimensionless number | 25 | Since both the numerator and denominator have the same units, the units cancel out, leaving a pure number | wc-math11-s-v3-031 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Lower: more concentrated | 40 | A lower coefficient indicates that the data is more concentrated around the central value relative to its magnitude | wc-math11-s-v3-031 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 10. Median (Grouped)  ·  L30 (formula)  ·  `mf-wc-math11-s-v3-141`
- level reason: Core interpolation method for continuous statistics.
- why: Calculates the central value in continuous data where observations are spread across intervals.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-141

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | l: lower limit of class | 10 | 'l' is the lower limit of the median class. | wc-math11-s-v3-141 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | f: median class frequency | 10 | 'f' is the frequency of the median class itself | wc-math11-s-v3-141 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | l < Median < l + h | 35 | Always check that l < Median < l+h. If not, you picked the wrong class or variable. | wc-math11-s-v3-141 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 4 | Make data continuous | 55 | one must first convert it into a continuous frequency distribution by subtracting a value from the lower limit and adding the same value | wc-math11-s-v3-141 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 11. Σ fᵢ |xᵢ − x|  ·  L35 (formula)  ·  `mf-wc-math11-s-v3-034`
- level reason: Conceptual hurdle: understanding why we use absolute values vs simple sums.
- why: The numerator of Mean Deviation representing total geometric distance from the center.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-034

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Is total absolute dispersion | 25 | Summing these across all observations gives the total absolute dispersion | wc-math11-s-v3-034 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | fi \|xi − x\| for grouped data | 30 | For grouped data, we multiply each distance by its frequency fi to find the total distance | wc-math11-s-v3-034 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 12. M.D. = 0  ·  L40 (concept)  ·  `mf-wc-math11-s-v3-032`
- level reason: Critical understanding of the properties of absolute values in sums.
- why: Identifies the limiting case of zero variability in a dataset.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-032

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Needs all xᵢ to be identical | 40 | Mean Deviation is zero if and only if all observations in the dataset are identical | wc-math11-s-v3-032 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | M.D. > 0 if any xᵢ differs | 45 | If even a single data point differs from the rest, the M.D. will strictly be greater than zero | wc-math11-s-v3-032 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Σ\|xᵢ − a\| must be zero | 35 | For M.D. to be exactly zero, the sum of absolute deviations Σ\|xᵢ - a\| must be zero | wc-math11-s-v3-032 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 13. M.D.(M) for Discrete  ·  L40 (process)  ·  `mf-wc-math11-s-v3-035`
- level reason: Combines median calculation with dispersion measurement.
- why: Procedure to find dispersion about the median in frequency-based datasets.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-035

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Find c.f. ≥ N/2 | 40 | we find the first observation whose c.f. is greater than or equal to N/2 | wc-math11-s-v3-035 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | M.D.(M) = 1/N Σ fᵢ\|xᵢ − M\| | 35 | calculate the absolute deviations \|xi - M\| for every value, multiply by their respective frequencies | wc-math11-s-v3-035 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 14. x = A + hȳ  ·  L40 (process)  ·  `mf-wc-math11-s-v3-100`
- level reason: Intermediate method for calculating central tendency.
- why: The Step-Deviation method for efficiently calculating the mean of large or continuous datasets.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-100

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | yᵢ = (xᵢ − A)/h | 35 | We define yᵢ = (xᵢ - A)/h. This 'codes' the data into smaller, easier numbers. | wc-math11-s-v3-100 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | h: common class width | 30 | a common factor 'h' (usually class width). | wc-math11-s-v3-100 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Mean is a linear operator | 55 | Because the mean is a linear operator, the relationship ̄x = A + hȳ holds. | wc-math11-s-v3-100 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 15. Mean Deviation  ·  L50 (concept)  ·  `mf-wc-math11-s-v3-162`
- level reason: Focuses on theoretical limitations and advanced properties of MD.
- why: Measures average absolute distance from a center, though mathematically limited.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-162

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Not differentiable at 0 | 75 | the absolute value function is not differentiable at zero, it complicates theoretical work. | wc-math11-s-v3-162 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Standard Deviation is better | 45 | Standard Deviation, which squares deviations to remove signs, is preferred for most scientific | wc-math11-s-v3-162 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 16. Var(X ± C) = Var(X)  ·  L55 (formula)  ·  `mf-wc-math11-s-v3-107`
- level reason: Core property used to simplify statistical computations.
- why: Formal statement of variance independence from changes in the origin.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-107

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | yᵢ = xᵢ − C | 45 | if we define yᵢ = xᵢ - C, then the mean ȳ is also shifted | wc-math11-s-v3-107 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Uses Assumed Mean method | 50 | subtract a large 'Assumed Mean' from every data point to make the numbers easier to square | wc-math11-s-v3-107 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 17. σ²(x + a) = σ²(x)  ·  L60 (concept)  ·  `mf-wc-math11-s-v3-105`
- level reason: Important theoretical property of dispersion measures.
- why: Variance is invariant under translation, meaning shifting data doesn't change its spread.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-105

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | yᵢ = xᵢ + a | 40 | every observation xᵢ in a set is increased by a constant value 'a' | wc-math11-s-v3-105 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Variance is origin blind | 55 | Only the mean changes; the variance is 'blind' to origin shifts. | wc-math11-s-v3-105 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 18. min Σ |xᵢ − a| ⇒ a = Median  ·  L65 (concept)  ·  `mf-wc-math11-s-v3-026`
- level reason: Crucial JEE property involving optimization in statistics.
- why: The sum of absolute deviations Σ|xᵢ - a| is minimized when 'a' is the median of the dataset.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-026

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | f(a) has global minimum | 60 | function f(a) = Σ\|xᵢ - a\| reaches its global minimum when 'a' equals the median | wc-math11-s-v3-026 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Not for squared deviations | 75 | does not hold for squared deviations, which are minimized by the mean | wc-math11-s-v3-026 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 19. Unknown Obser­vations  ·  L65 (process)  ·  `mf-wc-math11-s-v3-189`
- level reason: Common multi-step algebraic application of statistical formulas.
- why: Solve for two missing values using the linear sum from the mean and the sum of squares from the variance.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-189

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Mean gives sum x+y | 40 | The mean provides a linear equation for the sum of the missing values. | wc-math11-s-v3-189 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | σ² gives sum of squares | 50 | The variance, which measures the average squared deviation, provides a second-degree equation involving the sum of their squares. | wc-math11-s-v3-189 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Solve t² − St + P = 0 | 75 | Then solve the quadratic t² - St + xy = 0 to find the two observations. | wc-math11-s-v3-189 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 20. Data Correction  ·  L75 (process)  ·  `mf-wc-math11-s-v3-109`
- level reason: Common JEE problem type involving multi-step correction.
- why: Method to fix mean and variance when specific observations are found to be incorrect.
- lint/fit: clean · schema: ok · sources: wc-math11-s-v3-109

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Σ xnew = Σ xold − xw + xc | 60 | subtract the wrong value from the incorrect total sum and add the right value | wc-math11-s-v3-109 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Find incorrect Σxi² first | 75 | first find the incorrect sum of squares (Σxi²) using the incorrect variance and mean. | wc-math11-s-v3-109 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Correct Σxi²: −xw² + xc² | 80 | subtracting the square of the wrong observation and adding the square of the correct one. | wc-math11-s-v3-109 | yes / yes / yes / yes | pro (all_pro) | clean |  |
