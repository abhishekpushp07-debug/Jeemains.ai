# Sample sheet · jee-math-12-three-dimensional-geometry · 20 of 46 factory sets (v2)

## 1. Direction Cosines  ·  L15 (concept)  ·  `mf-wc-math12-tdg-v3-001`
- level reason: Introduction to 3D geometry coordinate components.
- why: Uniquely defines a line's orientation in 3D space relative to coordinate axes.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-001

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | l = cos α, m = cos β, n = cos γ | 10 | l = cos α, m = cos β, and n = cos γ, are known as direction cosines | wc-math12-tdg-v3-001 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Values are between −1 and 1 | 15 | The values of l, m, and n are always between -1 and 1. | wc-math12-tdg-v3-001 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 2. a₁/a₂ = b₁/b₂ = c₁/c₂  ·  L15 (formula)  ·  `mf-wc-math12-tdg-v3-035`
- level reason: Basic spatial relationship learned early in 3D geometry.
- why: Identifies when two lines share the same or opposite direction.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-035

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | b₁⃗ = λb₂⃗ | 20 | two lines are parallel if their direction vectors b₁ and b₂ satisfy b₁ = λb₂. | wc-math12-tdg-v3-035 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | sin θ = 0 | 30 | when ratios are proportional, the numerator becomes zero, leading to sin θ = 0. | wc-math12-tdg-v3-035 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 3. DRs of Point Pair  ·  L25 (formula)  ·  `mf-wc-math12-tdg-v3-008`
- level reason: Initial coordinate calculation for line direction.
- why: Calculating direction ratios directly from endpoint coordinates of a segment.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-008

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | a = x₂ − x₁, b = y₂ − y₁ | 20 | the simplest set of DRs is the difference between their respective coordinates. | wc-math12-tdg-v3-008 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Ratios are constant | 30 | These ratios remain constant for any two points chosen on the same straight line. | wc-math12-tdg-v3-008 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 4. d = 0  ·  L25 (concept)  ·  `mf-wc-math12-tdg-v3-039`
- level reason: Simple but important case of proximity in 3D.
- why: Indicates that two lines share a common point in space.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-039

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Lines are coplanar | 45 | If a calculation for SD yields zero, it serves as a definitive test that the lines are coplanar and non-parallel. | wc-math12-tdg-v3-039 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Shortest segment length: 0 | 15 | at the point of intersection this segment has a length of zero, the shortest distance (SD) is null. | wc-math12-tdg-v3-039 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 5. Normal­ization  ·  L30 (process)  ·  `mf-wc-math12-tdg-v3-006`
- level reason: Practical application of vector normalization to lines.
- why: Standard procedure to convert arbitrary direction ratios into unique direction cosines.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-006

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Results satisfy l²+m²+n²=1 | 35 | The results will always satisfy the l² + m² + n² = 1 condition. | wc-math12-tdg-v3-006 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Has two sets: ± signs | 40 | The '±' sign indicates that a line has two sets of DCs depending on the chosen direction. | wc-math12-tdg-v3-006 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 6. Image of a Point in a Line  ·  L30 (process)  ·  `mf-wc-math12-tdg-v3-045`
- level reason: Standard 3D geometry problem involving reflections and midpoints.
- why: Determines the reflection of a point across a 3D line acting as a mirror.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-045

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | F is midpoint of PQ | 25 | the foot F must be the midpoint of the segment joining P and Q | wc-math12-tdg-v3-045 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Midpoint formula: F = (P+Q)/2 | 30 | Use the midpoint formula: F = (P + Q)/2 to solve for the coordinates of Q | wc-math12-tdg-v3-045 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 7. ST⃗ = a⃗₂ − a⃗₁  ·  L30 (process)  ·  `mf-wc-math12-tdg-v3-071`
- level reason: Fundamental component for all 3D line-distance calculations.
- why: A connecting vector between any two points on two separate lines.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-071

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Bridge: uses position vectors | 20 | The vector ST = a2 - a1 is the simplest such bridge. | wc-math12-tdg-v3-071 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Projection is unique d | 50 | the projection of any such vector onto the common perpendicular will always yield the same unique shortest distance d. | wc-math12-tdg-v3-071 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 8. P = (x₁ + lr, y₁ + mr, z₁ + nr)  ·  L35 (formula)  ·  `mf-wc-math12-tdg-v3-018`
- level reason: Parametric distance form of a line in 3D.
- why: Finds a point at a specific distance r along a line from a given point.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-018

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | r > 0: point in line dir | 30 | If r is positive, the point is in the direction of the line; if r is negative, it is in the opposite direction. | wc-math12-tdg-v3-018 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Requires normalized DCs | 60 | Using direction ratios (a, b, c) directly instead of converting them to normalized direction cosines (l, m, n) first. | wc-math12-tdg-v3-018 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 9. d = |(a⃗ − α⃗) × b⃗|/|b⃗|  ·  L35 (formula)  ·  `mf-wc-math12-tdg-v3-046`
- level reason: Standard vector formula application for point-line distance.
- why: Calculates the shortest perpendicular distance from a point to a 3D line.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-046

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | d = 0 if P lies on the line | 20 | It is zero if the point lies on the line | wc-math12-tdg-v3-046 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | d = height of parallelogram | 45 | cross product magnitude represents the area of a parallelogram; dividing by the base length b gives the height | wc-math12-tdg-v3-046 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | d² = \|a−α\|² − [(a−α)·b/\|b\|]² | 55 | Distance = √(\|a-α\|² - [ (a-α)·b / \|b\| ]²). This is Pythagoras on the triangle | wc-math12-tdg-v3-046 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 10. d = √(x² + y²)  ·  L35 (value)  ·  `mf-wc-math12-tdg-v3-064`
- level reason: Specific geometric application of the distance formula.
- why: Calculates distance of a line parallel to the Z-axis from the Z-axis itself.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-064

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Z-axis: x = 0, y = 0 | 15 | The z-axis is defined by the equations x = 0 and y = 0. | wc-math12-tdg-v3-064 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | d: 2D distance in xy-plane | 40 | The shortest distance between a line parallel to the z-axis (x=a, y=b) and the z-axis itself is the horizontal distance in the xy-plane. | wc-math12-tdg-v3-064 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 11. r⃗P = a⃗ + λ₀ b⃗  ·  L40 (process)  ·  `mf-wc-math12-tdg-v3-030`
- level reason: Intermediate usage of parameters in line geometry.
- why: Locates a unique point on a line by choosing a specific parameter value.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-030

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | λ = 0 gives point A | 15 | When λ = 0, we are at the given point A. | wc-math12-tdg-v3-030 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | λ can be any real number | 35 | λ can be any real number, including fractions or irrationals. | wc-math12-tdg-v3-030 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 12. (a⃗₂ − a⃗₁) · (b⃗₁ × b⃗₂) = 0  ·  L40 (concept)  ·  `mf-wc-math12-tdg-v3-049`
- level reason: Key concept for classifying relative positions of lines in 3D.
- why: The necessary and sufficient condition for two lines to lie in the same plane.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-049

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Scalar triple product is 0 | 30 | lines are coplanar if the scalar triple product of (a₂ - a₁), b₁, and b₂ is zero | wc-math12-tdg-v3-049 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Case 1: Lines intersect | 35 | this condition is satisfied in two cases: first, if the lines intersect at exactly one point | wc-math12-tdg-v3-049 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Case 2: Lines are parallel | 35 | second, if the lines are parallel, meaning they never meet but share the same direction | wc-math12-tdg-v3-049 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 4 | Product ≠ 0: Lines are skew | 40 | If this product is non-zero, the lines are non-coplanar and called skew lines | wc-math12-tdg-v3-049 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 13. d = |b⃗ × (a⃗₂ − a⃗₁)|/|b⃗|  ·  L40 (formula)  ·  `mf-wc-math12-tdg-v3-056`
- level reason: Specific formula for parallel lines, often confused with the skew line formula.
- why: Calculates the constant perpendicular separation between two parallel lines.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-056

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Condition: b₁ = k·b₂ | 25 | In JEE problems, if b₁ = kb₂, we use the parallel distance formula | wc-math12-tdg-v3-056 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | d is constant everywhere | 35 | Parallel lines maintain a fixed separation distance at every point, making the shortest distance unique | wc-math12-tdg-v3-056 | yes / yes / yes / yes | pro (all_pro) | clean | → mf-wc-math12-tdg-v3-041: Distance is constant only for parallel lines; for skew lines, it varies unless at the shortest gap. |
| 3 | d is uniquely defined | 40 | parallel lines are 'equidistant'. The perpendicular dropped from any point P on L₁ to line L₂ will always have the same length d | wc-math12-tdg-v3-056 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 14. cos θ = |∑ l₁l₂|  ·  L45 (formula)  ·  `mf-wc-math12-tdg-v3-013`
- level reason: Applying dot product concepts to 3D line geometry.
- why: Determines the angle between two lines using their direction cosines.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-013

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Perpendicular: sum is 0 | 45 | If the lines are perpendicular, the sum of products is 0. | wc-math12-tdg-v3-013 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Angle is acute | 50 | angle between two lines is conventionally taken as acute (0 to 90°). | wc-math12-tdg-v3-013 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 15. n⃗ = b₁⃗ × b₂⃗  ·  L45 (process)  ·  `mf-wc-math12-tdg-v3-037`
- level reason: Intermediate vector application for shortest distance problems.
- why: Generates a direction orthogonal to two given lines for distance problems.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-037

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | n⃗ ⊥ b₁⃗ and n⃗ ⊥ b₂⃗ | 25 | The vector cross product b₁ × b₂ generates a new vector that is orthogonal to both. | wc-math12-tdg-v3-037 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | b₁⃗ × b₂⃗ ≠ 0⃗ | 40 | This is only possible if the original lines are not parallel, as the cross product of parallel vectors is the zero vector. | wc-math12-tdg-v3-037 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | b₁⃗, b₂⃗ are not parallel | 30 | finding a direction perpendicular to two non-parallel lines is a frequent requirement | wc-math12-tdg-v3-037 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 16. cosγ = (z₂ − z₁)/(PQ)  ·  L45 (formula)  ·  `mf-wc-math12-tdg-v3-085`
- level reason: Geometric derivation of direction cosines from segments.
- why: Determines the direction cosine with the z-axis using point projections.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-085

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | γ is angle with z-axis | 35 | The angle γ that PQ makes with the z-axis (or a line parallel to it) satisfies cos γ = (z₂ - z₁) / PQ. | wc-math12-tdg-v3-085 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Uses vertical change z₂ − z₁ | 40 | the length QN represents the vertical change (z₂ - z₁), and PQ is the hypotenuse. | wc-math12-tdg-v3-085 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | cosγ = 1: parallel to z | 45 | Thus, cos γ = 3/3 = 1. This means the line is parallel to the z-axis. | wc-math12-tdg-v3-085 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 17. r⃗refl = a⃗' + λ b⃗'  ·  L50 (process)  ·  `mf-wc-math12-tdg-v3-061`
- level reason: Involves multiple steps: reflecting points and direction vectors.
- why: Standard form for a reflected line by mirroring its origin and direction.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-061

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | a⃗': reflection of a⃗ | 30 | 1) Find the reflection of point a (let it be a'). | wc-math12-tdg-v3-061 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | b⃗': reflect (a+b) − a' | 60 | Find the reflection of the direction vector b (let it be b') by reflecting a point like (a+b) and subtracting a'. | wc-math12-tdg-v3-061 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | b⃗' = b⃗: if line \|\| plane | 45 | If the line is parallel to the mirror, only the point a reflects; the direction vector b remains unchanged. | wc-math12-tdg-v3-061 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 18. PQ⃗ = d n̂  ·  L50 (process)  ·  `mf-wc-math12-tdg-v3-093`
- level reason: Extends scalar distance to vector analysis in coordinate geometry.
- why: Defines the shortest distance between lines as a vector to find specific points P and Q.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-093

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | n̂ is unique for skew lines | 50 | The direction of this vector, denoted by the unit vector n-hat, is unique | wc-math12-tdg-v3-093 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Fails if b₁, b₂ are collinear | 60 | This definition fails only if b₁ and b₂ are collinear (parallel lines). | wc-math12-tdg-v3-093 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 19. SD = |(b₁⃗×b₂⃗)·(a₂⃗-a₁⃗)|/|b₁⃗×b₂⃗|  ·  L65 (formula)  ·  `mf-wc-math12-tdg-v3-041`
- level reason: Core formula for JEE 3D Geometry problems.
- why: Calculates the exact minimum distance between any two lines in space.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-041

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Projection of (a₂⃗ − a₁⃗) | 55 | we calculate the projection of the vector joining two points on the lines (a₂ - a₁) onto the common perpendicular. | wc-math12-tdg-v3-041 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | d is always positive | 20 | We use absolute value to ensure d is positive. | wc-math12-tdg-v3-041 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 20. Cartesian SD Formula  ·  L75 (formula)  ·  `mf-wc-math12-tdg-v3-042`
- level reason: Computationally intensive alternative to vector formula.
- why: Calculates distance directly from Cartesian coordinates and DRs.
- lint/fit: clean · schema: ok · sources: wc-math12-tdg-v3-042

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Numerator: 3x3 Determinant | 60 | The 3x3 determinant has the first row as (x₂-x₁, y₂-y₁, z₂-z₁) and subsequent rows as the direction ratios of the two lines. | wc-math12-tdg-v3-042 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Denominator: \|b₁⃗ × b₂⃗\| | 50 | The denominator corresponds to the magnitude of the cross product of the direction vectors. | wc-math12-tdg-v3-042 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Det = 0 ⇒ coplanarity | 70 | The determinant in the numerator checks for coplanarity; if it is zero, the lines lie in the same plane. | wc-math12-tdg-v3-042 | yes / yes / yes / yes | pro (all_pro) | clean |  |
