# PMEX v2 — Mathematical Research Notebook

## Chapter 1: Fields and Finite Fields

### 1. What is a field?

A **field** is a set equipped with addition and multiplication where the usual arithmetic rules hold:

- Addition, subtraction, and multiplication are always possible within the set.
- Division is possible by every element except zero.
- The operations satisfy closure, commutativity, associativity, identity, inverse, and distributivity properties.

Examples:

| Set | Is it a field? |
|---|---|
| Natural numbers $ N$ | No |
| Integers $ Z$ | No |
| Rational numbers $ Q$ | Yes |
| Real numbers $ R$ | Yes |
| Complex numbers $ C$ | Yes |

The integers are not a field because, for example, dividing 1 by 2 does not produce another integer.

### 2. Finite fields

A **finite field** is a field containing a finite number of elements.

A common notation is ($F_p$), where ($p$) is a prime number.

For a prime $p$:

$
\ F_p=\{0,1,2,\ldots,p-1\}
$

All arithmetic is performed modulo \(p$.

For example, in $ F_5$:

$
3+4=7\equiv2\pmod5
$

$
3\cdot4=12\equiv2\pmod5
$

$
2-4=-2\equiv3\pmod5
$

A key property is that every nonzero element has a multiplicative inverse.

### 3. Modular arithmetic and inverses

An integer \(x$ is the multiplicative inverse of \(a$ modulo \(n$ if:

$
ax\equiv1\pmod n
$

For example, in $ F_5$:

$
2\cdot3=6\equiv1\pmod5
$

Therefore:

$
2^{-1}\equiv3\pmod5
$

An inverse exists precisely when:

$
\gcd(a,n)=1
$

This follows from Bézout's identity: if the greatest common divisor is 1, there are integers \(x,y$ satisfying:

$
ax+ny=1
$

Reducing modulo \(n$ gives:

$
ax\equiv1\pmod n
$

The Extended Euclidean Algorithm can calculate this inverse.

For prime \(p$, Fermat's Little Theorem provides another method:

$
a^{p-1}\equiv1\pmod p
$

For \(a\not\equiv0\pmod p$, this means:

$
a^{-1}\equiv a^{p-2}\pmod p
$

### 4. Why the modulus must be prime

The set $ Z_n$ is a field if and only if \(n$ is prime.

For example, $ F_5$ is a field, but $ Z_{12}$ is not.

In $ Z_{12}$:

$
2\cdot6=12\equiv0\pmod{12}
$

Neither factor is zero, so this demonstrates the existence of zero divisors. Also, 2 has no multiplicative inverse modulo 12.

### 5. Characteristics and extension fields

The **characteristic** of a field is the smallest positive integer \(n$ such that adding the multiplicative identity to itself \(n$ times gives zero.

For example:

$
\operatorname{char}(\ F_5)=5
$

The rational numbers have characteristic zero.

Finite fields can contain more than a prime number of elements. Their possible sizes are:

$
q=p^n
$

where \(p$ is prime and \(n$ is a positive integer.

Examples include:

$
\ F_2,\ F_4,\ F_8,\ F_9,\ F_{16},\ F_{25}
$

Fields such as $ F_4$ are extension fields. They are not simply integer arithmetic modulo 4.

---

# Chapter 2: Matrix Arithmetic over Finite Fields

## 1. Matrices over a finite field

A matrix over a finite field is a matrix whose entries belong to that field.

For example:

$
A=
\begin{pmatrix}
2&3\\
1&4
\end{pmatrix}
\in\ F_7^{2\times2}
$

Its entries can only be elements of:

$
\ F_7=\{0,1,2,3,4,5,6\}
$

Every arithmetic operation involving its entries is performed modulo 7.

Examples:

$
5+4=9\equiv2\pmod7
$

$
3\cdot4=12\equiv5\pmod7
$

$
2-5=-3\equiv4\pmod7
$

This means matrix arithmetic works similarly to ordinary matrix arithmetic, except every entry is reduced modulo the field's characteristic.

## 2. Matrix addition and subtraction

Two matrices can be added or subtracted only if they have the same dimensions.

For example, in $ F_5$:

$
A=
\begin{pmatrix}
1&2\\
3&4
\end{pmatrix},
\quad
B=
\begin{pmatrix}
4&3\\
2&1
\end{pmatrix}
$

Addition:

$
A+B=
\begin{pmatrix}
5&5\\
5&5
\end{pmatrix}
\equiv
\begin{pmatrix}
0&0\\
0&0
\end{pmatrix}
\pmod5
$

Subtraction:

$
A-B=
\begin{pmatrix}
-3&-1\\
1&3
\end{pmatrix}
\equiv
\begin{pmatrix}
2&4\\
1&3
\end{pmatrix}
\pmod5
$

Matrix addition is associative and commutative. It has a zero matrix as its additive identity, and every matrix has an additive inverse.

## 3. Scalar multiplication

A matrix can be multiplied by a scalar belonging to the same field.

For example, in $ F_5$:

$
A=
\begin{pmatrix}
1&2\\
3&4
\end{pmatrix}
$

Multiplying by 3:

$
3A=
\begin{pmatrix}
3&6\\
9&12
\end{pmatrix}
\equiv
\begin{pmatrix}
3&1\\
4&2
\end{pmatrix}
\pmod5
$

The result is obtained by multiplying every entry by the scalar and reducing each result modulo 5.

## 4. Matrix multiplication

For matrices:

$
A\in\ F_p^{m\times n}
$

$
B\in\ F_p^{n\times r}
$

their product exists and has dimensions:

$
AB\in\ F_p^{m\times r}
$

Each entry of the resulting matrix is calculated using:

$
c_{ij}=\sum_{k=1}^{n}a_{ik}b_{kj}\pmod p
$

Example in $ F_7$:

$
A=
\begin{pmatrix}
1&2\\
3&4
\end{pmatrix},
\quad
B=
\begin{pmatrix}
2&1\\
5&3
\end{pmatrix}
$

The product is:

$
AB=
\begin{pmatrix}
1(2)+2(5)&1(1)+2(3)\\
3(2)+4(5)&3(1)+4(3)
\end{pmatrix}
$

$
=
\begin{pmatrix}
12&7\\
26&15
\end{pmatrix}
\equiv
\begin{pmatrix}
5&0\\
5&1
\end{pmatrix}
\pmod7
$

An important property is that matrix multiplication is generally **not commutative**:

$
AB\neq BA
$

The order of multiplication matters.

## 5. Determinants modulo a prime

The determinant is a value associated with a square matrix. It helps determine whether the matrix is invertible.

For a 2×2 matrix:

$
A=
\begin{pmatrix}
a&b\\
c&d
\end{pmatrix}
$

the determinant is:

$
\det(A)=ad-bc
$

When working over $ F_p$, the result is reduced modulo \(p$.

Example:

$
A=
\begin{pmatrix}
2&3\\
1&4
\end{pmatrix}
\in\ F_7^{2\times2}
$

$
\det(A)=2(4)-3(1)=5
$

Since:

$
5\not\equiv0\pmod7
$

the matrix is invertible.

Consider another matrix:

$
B=
\begin{pmatrix}
1&2\\
2&4
\end{pmatrix}
$

$
\det(B)=1(4)-2(2)=0
$

This matrix is not invertible.

**Theorem:** A square matrix over a field is invertible if and only if its determinant is nonzero in that field.

This distinction matters: a determinant that is nonzero as an ordinary integer may still be zero modulo the chosen prime.

## 6. Matrix inverses

An inverse matrix reverses the effect of multiplying by the original matrix.

For an invertible matrix \(A$:

$
AA^{-1}=A^{-1}A=I
$

where \(I$ is the identity matrix.

For a 2×2 matrix:

$
A=
\begin{pmatrix}
a&b\\
c&d
\end{pmatrix}
$

its inverse is:

$
A^{-1}=(ad-bc)^{-1}
\begin{pmatrix}
d&-b\\
-c&a
\end{pmatrix}
$

This formula requires the determinant to have a multiplicative inverse in the field.

Example in $ F_7$:

$
A=
\begin{pmatrix}
2&3\\
1&4
\end{pmatrix}
$

We already calculated:

$
\det(A)=5
$

The inverse of 5 modulo 7 is 3:

$
5\cdot3=15\equiv1\pmod7
$

Therefore:

$
A^{-1}=
3
\begin{pmatrix}
4&-3\\
-1&2
\end{pmatrix}
$

Reducing modulo 7:

$
A^{-1}=
\begin{pmatrix}
5&5\\
4&6
\end{pmatrix}
$

Verification:

$
AA^{-1}=
\begin{pmatrix}
22&28\\
21&29
\end{pmatrix}
\equiv
\begin{pmatrix}
1&0\\
0&1
\end{pmatrix}
\pmod7
$

The result is the identity matrix, confirming the inverse.

## 7. Gaussian elimination and Gauss-Jordan elimination

For larger matrices, calculating an inverse using a direct determinant formula becomes inconvenient.

A more general approach is **Gauss-Jordan elimination**.

The method starts by constructing an augmented matrix:

$
[A\mid I]
$

The goal is to transform the left side into the identity matrix. If successful, the right side becomes the inverse:

$
[A\mid I]\longrightarrow[I\mid A^{-1}]
$

Three elementary row operations are permitted:

1. Swap two rows.
2. Multiply a row by a nonzero scalar.
3. Add a scalar multiple of one row to another row.

All operations take place within the field.

### Worked example

Start with:

$
A=
\begin{pmatrix}
2&3\\
1&4
\end{pmatrix}
\in\ F_7^{2\times2}
$

Construct:

$
\left[
\begin{array}{cc|cc}
2&3&1&0\\
1&4&0&1
\end{array}
\right]
$

Swap the rows:

$
\left[
\begin{array}{cc|cc}
1&4&0&1\\
2&3&1&0
\end{array}
\right]
$

Perform:

$
R_2\leftarrow R_2-2R_1
$

Result:

$
\left[
\begin{array}{cc|cc}
1&4&0&1\\
0&2&1&5
\end{array}
\right]
$

The inverse of 2 in $ F_7$ is 4. Multiply the second row by 4:

$
R_2\leftarrow4R_2
$

$
\left[
\begin{array}{cc|cc}
1&4&0&1\\
0&1&4&6
\end{array}
\right]
$

Finally:

$
R_1\leftarrow R_1-4R_2
$

$
\left[
\begin{array}{cc|cc}
1&0&5&5\\
0&1&4&6
\end{array}
\right]
$

The left side is now the identity matrix, so:

$
A^{-1}=
\begin{pmatrix}
5&5\\
4&6
\end{pmatrix}
$

A zero pivot does not necessarily mean a matrix is singular. Another row may contain a nonzero value in the pivot column, allowing a row swap. If no suitable pivot exists, the matrix cannot be reduced to the identity and is singular.

## 8. Matrix rank

The **rank** of a matrix is the number of linearly independent rows or columns.

For an \(n\times n$ matrix, the maximum possible rank is \(n$.

A square matrix has full rank when:

$
\operatorname{rank}(A)=n
$

For square matrices over a field, the following conditions are equivalent:

$
\det(A)\neq0
$

$
\operatorname{rank}(A)=n
$

$
A^{-1}\text{ exists}
$

Example:

$
A=
\begin{pmatrix}
1&2\\
2&4
\end{pmatrix}
$

The second row is twice the first, so the rows are linearly dependent.

Therefore:

$
\operatorname{rank}(A)=1
$

and:

$
\det(A)=0
$

The matrix is singular and has no inverse.

## 9. Relevance to PMEX

Matrix arithmetic over finite fields provides a mathematical framework for constructing reversible transformations over fixed-size blocks of data.

| Mathematical operation | Potential role |
|---|---|
| Modular addition | Combining field elements |
| Modular multiplication | Transforming field elements |
| Modular inverses | Reversing nonzero scalar operations |
| Determinants | Testing matrix invertibility |
| Matrix multiplication | Applying linear transformations |
| Gaussian elimination | Computing matrix inverses |
| Matrix rank | Measuring linear independence |

However, there is an important cryptographic distinction:

**Invertibility is not the same as security.**

A matrix transformation can be perfectly reversible while still being easy to analyze. Linear transformations alone are insufficient for a secure block cipher because their algebraic structure can be exploited.

PMEX will therefore investigate nonlinear operations alongside matrix-based diffusion.

---

# Chapter 3: Research Questions — Next Steps

The next subject is nonlinear mathematics and its role in cryptography.

Questions to investigate:

1. What makes a mathematical transformation nonlinear?
2. What is a permutation over a finite set?
3. How can a nonlinear permutation remain reversible?
4. What are substitution and diffusion?
5. How do differential and linear cryptanalysis exploit weaknesses in transformations?

## Provisional PMEX v2 Parameters

| Parameter | Proposed value |
|---|---|
| Cipher type | Symmetric block cipher |
| Block size | 128 bits |
| Master key | 256 bits |
| Input/output | Binary blocks |
| Mathematical foundation | Number theory and finite fields |
| Matrix role | Supporting diffusion transformations |
| Key generation | Cryptographically secure random number generator |
| Character mapping | None in the encryption core |

These are research parameters, not claims of security.

The fundamental correctness requirement is:

$
D_K(E_K(P))=P
$

for every valid key \(K$ and plaintext block \(P$.

## Threat Model

The research assumes an attacker:

- Knows the cipher's design and public parameters.
- Can obtain ciphertext samples.
- May know some plaintext/ciphertext pairs.
- May be able to choose plaintext inputs.
- Has substantial computational resources.

The secret key is assumed to remain secret.

The research must investigate correctness, key entropy, nonlinearity, diffusion, differential resistance, linear resistance, and resistance to key recovery.

Tests such as the avalanche effect can provide useful measurements, but they do not prove cryptographic security.

## References

- [Wolfram MathWorld — Finite Field](https://mathworld.wolfram.com/FiniteField.html)
- [Wolfram MathWorld — Modular Arithmetic](https://mathworld.wolfram.com/ModularArithmetic.html)
- [Wolfram MathWorld — Matrix Inverse](https://mathworld.wolfram.com/MatrixInverse.html)
- [Wolfram MathWorld — Fermat's Little Theorem](https://mathworld.wolfram.com/FermatsLittleTheorem.html)
- [NIST — Block Cipher Techniques](https://csrc.nist.gov/Projects/Block-Cipher-Techniques/BCM)

---

*Research status: Chapters 1 and 2 covered. Chapter 3 will investigate nonlinear transformations and permutations.*