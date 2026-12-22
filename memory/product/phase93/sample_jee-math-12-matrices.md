# Sample sheet · jee-math-12-matrices · 20 of 57 factory sets (v2)

## 1. A = [aᵢⱼ]m × n  ·  L5 (structure)  ·  `mf-wc-math12-m-v3-103`
- level reason: Foundational definition of a matrix.
- why: Standard notation for a matrix of order m × n with elements aij.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-103

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | i: Row, j: Column | 10 | an element aij refers to the value located specifically at the intersection of the i-th row and the j-th column. | wc-math12-m-v3-103 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Has no single value | 30 | A matrix is merely an arrangement and does not possess a single numerical value | wc-math12-m-v3-103 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 2. A + O = A  ·  L10 (concept)  ·  `mf-wc-math12-m-v3-017`
- level reason: Fundamental identity property in linear algebra.
- why: Identifies the zero matrix as the element that leaves others unchanged under addition.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-017

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | O: every element is zero | 10 | zero matrix O (or null matrix) of order m × n is a matrix where every entry is zero | wc-math12-m-v3-017 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | aij + 0 = aij | 15 | adding zero to any real number does not change its value (aij + 0 = aij) | wc-math12-m-v3-017 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 3. Row & Column Matrix  ·  L15 (structure)  ·  `mf-wc-math12-m-v3-005`
- level reason: Identification of basic matrix subtypes.
- why: Simplest 1-D matrix forms used to represent vectors.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-005

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Column matrix: m × 1 | 15 | column matrix contains multiple rows but only a single vertical line of elements, represented as A = [aij] with order m × 1. | wc-math12-m-v3-005 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Row matrix: 1 × n | 15 | row matrix consists of a single horizontal line of elements across multiple columns, given by B = [bij] with order 1 × n. | wc-math12-m-v3-005 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 4. A A⁻¹ = A⁻¹ A = I  ·  L15 (concept)  ·  `mf-wc-math12-m-v3-052`
- level reason: Foundational definition of matrix inversion.
- why: The unique inverse of a matrix A is represented by the symbol A⁻¹, such that A A⁻¹ = A⁻¹ A = I.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-052

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | A is non-singular | 10 | If A is invertible, we say A is non-singular. | wc-math12-m-v3-052 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | A⁻¹ is not 1/A | 25 | A⁻¹ does not mean 1/A in the literal sense of division | wc-math12-m-v3-052 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | det(A) is non-zero | 30 | notation A⁻¹ always implies that the matrix is square and its determinant is non-zero. | wc-math12-m-v3-052 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 4 | Inverse is invertible | 35 | If a matrix has an inverse, the inverse itself is also invertible. | wc-math12-m-v3-052 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 5. Real-valued matrix  ·  L15 (concept)  ·  `mf-wc-math12-m-v3-104`
- level reason: Introductory constraint on the types of numbers used in matrices.
- why: Ensures entries can be compared and operations follow real number properties.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-104

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Entries are real numbers | 10 | every entry aij must be a real number (like √5, -2, or 3.5) | wc-math12-m-v3-104 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Functions must be real-valued | 25 | a function that yields a real value for its domain (like cos x or x² + 1) | wc-math12-m-v3-104 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | i = √−1 is excluded | 30 | If you see 'i' (where i² = -1) in a matrix, it is a complex matrix, not a standard real matrix | wc-math12-m-v3-104 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 6. A = B  ·  L20 (concept)  ·  `mf-wc-math12-m-v3-011`
- level reason: Enables solving systems of equations via matrices.
- why: Required to solve for variables by equating corresponding parts.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-011

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Same order required | 15 | the matrices must have the same order (m × n), meaning they have the same number of rows and columns. | wc-math12-m-v3-011 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | aij = bij for all i, j | 25 | every individual entry at position (i, j) in the first matrix must be equal to the entry at position (i, j) in the second matrix (aij = bij). | wc-math12-m-v3-011 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 7. (A')' = A  ·  L20 (process)  ·  `mf-wc-math12-m-v3-036`
- level reason: Introductory property of the transpose operation.
- why: Confirms the transpose is an involution (self-inverse) operation.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-036

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Valid for any m × n | 15 | This fundamental property holds for any rectangular or square matrix of any dimension m × n. | wc-math12-m-v3-036 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | (A')' is an involution | 65 | This law is an involution, meaning the operation is its own inverse. | wc-math12-m-v3-036 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 8. (A + B)' = A' + B'  ·  L20 (formula)  ·  `mf-wc-math12-m-v3-066`
- level reason: Basic linear property of matrix operations.
- why: The transpose of a sum of two matrices is equal to the sum of their individual transposes, provided they have the same order.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-066

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Must have same order | 15 | provided they have the same order. | wc-math12-m-v3-066 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | aij + bij moves to (j, i) | 30 | element at position (i,j), which is (aij + bij), moves to the position (j,i). | wc-math12-m-v3-066 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 9. Coordinate matrix  ·  L20 (structure)  ·  `mf-wc-math12-m-v3-105`
- level reason: Connects coordinate geometry to matrix representation.
- why: Organizes geometric vertices for linear transformations like rotation.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-105

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Point (x, y) is 2x1 matrix | 15 | a point (x, y) can be viewed as a 2x1 column matrix | wc-math12-m-v3-105 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Row 1: x-coordinates | 20 | the first row contains all x-coordinates and the second row contains all y-coordinates | wc-math12-m-v3-105 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Order: 2 × N for N vertices | 25 | For N vertices in 2D, a column-vertex matrix is always of order 2xN. | wc-math12-m-v3-105 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 10. Diagonal Matrix  ·  L25 (structure)  ·  `mf-wc-math12-m-v3-008`
- level reason: Specialized matrix type with high computational utility.
- why: Simplifies matrix operations like finding powers and inverses.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-008

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | aᵢⱼ = 0 for i ≠ j | 25 | all entries aij are zero whenever the row index i is not equal to the column index j. | wc-math12-m-v3-008 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Must be square | 20 | A diagonal matrix is a specialized square matrix | wc-math12-m-v3-008 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | aᵢᵢ can be zero | 35 | The diagonal elements themselves (aii) may be zero or non-zero. | wc-math12-m-v3-008 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 11. k(AB) = (kA)B = A(kB)  ·  L25 (formula)  ·  `mf-wc-math12-m-v3-032`
- level reason: Standard property of scalar-matrix interaction.
- why: Describes the flexibility of scalar placement in matrix products.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-032

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Scalar k is real number | 15 | If k is a real number and A, B are matrices such that AB is defined | wc-math12-m-v3-032 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Order of A and B is fixed | 30 | Note that the order of the matrices A and B must remain fixed. | wc-math12-m-v3-032 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 12. aij = f(i, j)  ·  L25 (process)  ·  `mf-wc-math12-m-v3-119`
- level reason: Algorithmic generation of matrices.
- why: Generates matrix elements based on their algebraic position rule.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-119

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Indices are variables | 25 | indices i and j act as independent variables | wc-math12-m-v3-119 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | i, j are integers | 20 | substitute the specific integer values of i (from 1 to m) and j (from 1 to n) | wc-math12-m-v3-119 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 13. Uniqueness of Matrix Inverse  ·  L30 (concept)  ·  `mf-wc-math12-m-v3-053`
- level reason: from the card's own fields
- why: A square matrix can have at most one inverse
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-053

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | If an inverse exists, it is unique | 45 | If an inverse exists, it is unique | wc-math12-m-v3-053 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | No matrix has two | 35 | Not every square matrix has one, but no matrix has two | wc-math12-m-v3-053 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 14. Scalar Matrix  ·  L35 (structure)  ·  `mf-wc-math12-m-v3-009`
- level reason: Intermediate matrix type between diagonal and identity.
- why: Represents uniform scaling transformations in space.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-009

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | bᵢⱼ = k for i = j | 30 | diagonal elements must be identical, meaning bij = k for i = j, where k is any constant. | wc-math12-m-v3-009 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | bᵢⱼ = 0 for i ≠ j | 20 | the non-diagonal elements are all zero, satisfying the condition bij = 0 for i ≠ j. | wc-math12-m-v3-009 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Acts as kI | 45 | It can be viewed as the product of a constant k and the Identity matrix. | wc-math12-m-v3-009 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 15. Aⁿ = A · Aⁿ⁻¹  ·  L35 (process)  ·  `mf-wc-math12-m-v3-082`
- level reason: Standard matrix algebra for powers and polynomials
- why: Defines repeated linear transformations for square matrices.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-082

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Defined for m = n only | 15 | finding powers like A² or A³ requires the matrix to be square (m=n) | wc-math12-m-v3-082 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | A · A² = A² · A | 45 | Matrix multiplication is non-commutative, but powers of the same matrix commute | wc-math12-m-v3-082 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 3 | Order remains m × n | 10 | The result is always a matrix of the same order as A | wc-math12-m-v3-082 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 16. [dᵢ] × [eᵢ] = [dᵢ eᵢ]  ·  L40 (process)  ·  `mf-wc-math12-m-v3-034`
- level reason: Efficiency property used in higher-level matrix calculations.
- why: Shows the simplified multiplication for diagonal matrices.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-034

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Product is diagonal | 25 | When two such matrices A and B of the same order are multiplied, the resulting matrix C is also diagonal. | wc-math12-m-v3-034 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | cii = aii × bii | 30 | Each diagonal element cii is simply the product aii × bii. | wc-math12-m-v3-034 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 17. (AB)' = AB ⇔ AB = BA  ·  L45 (concept)  ·  `mf-wc-math12-m-v3-051`
- level reason: Requires understanding of transposes and commutativity.
- why: The product of two symmetric matrices A and B is symmetric if and only if A and B commute (AB = BA).
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-051

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | A, B must be same order | 20 | Given two symmetric matrices A and B of the same order | wc-math12-m-v3-051 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Usually not symmetric | 35 | the product of symmetric matrices is usually not symmetric. | wc-math12-m-v3-051 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 18. (A')⁻¹ = (A⁻¹)'  ·  L55 (formula)  ·  `mf-wc-math12-m-v3-055`
- level reason: Advanced identity combining transposes and inverses.
- why: The transpose of the inverse of a matrix is equal to the inverse of its transpose.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-055

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | A must be non-singular | 30 | It holds for all non-singular square matrices. | wc-math12-m-v3-055 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Result of (A⁻¹)'A' = I | 65 | (A⁻¹)'A' = I. | wc-math12-m-v3-055 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 19. D = C⁻¹AB  ·  L60 (process)  ·  `mf-wc-math12-m-v3-120`
- level reason: Advanced matrix algebra involving inverses and equations.
- why: Solves for an unknown matrix D in a linear matrix equation.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-120

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Needs C non-singular | 65 | works for all square matrices provided C is non-singular | wc-math12-m-v3-120 | yes / yes / yes / yes | pro (all_pro) | clean |  |
| 2 | Pre-multiply by C⁻¹ | 60 | pre-multiplying both sides by the inverse of C | wc-math12-m-v3-120 | yes / yes / yes / yes | pro (all_pro) | clean |  |

## 20. A² = A  ·  L75 (concept)  ·  `mf-wc-math12-m-v3-085`
- level reason: Requires binomial theorem application and idempotent properties
- why: Defines an idempotent matrix where repeated action adds no change.
- lint/fit: clean · schema: ok · sources: wc-math12-m-v3-085

| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |
|---|---|---|---|---|---|---|---|---|
| 1 | Aⁿ = A for n > 1 | 50 | This property implies that any higher power Aⁿ also equals A | wc-math12-m-v3-085 | yes / yes / yes / yes | pro (all_pro) | clean | → mf-wc-math12-m-v3-061: Aⁿ = A is a property of idempotent matrices (A²=A), not a general rule for powers. |
| 2 | (I + A)³ = I + 7A | 70 | we get I + 3A + 3A + A, which simplifies to I + 7A | wc-math12-m-v3-085 | yes / yes / yes / yes | pro (all_pro) | clean |  |
