# How much reference space preserves the optimal one-use score?

Local problem for Part III, specified 2027-01-02 as a continuation
of [one-use optimization](../one-use/CONTRACT.md). Keep the same
system-first indexing, channels, prior, binary effects and success
criterion. Use any two completely positive trace-preserving maps from
dimension $d$ to dimension $f$, and any first-channel prior in $[0,1]$.

1. Show that two vectors giving the same reduced system matrix have
   identical values of the weighted trace-norm formula, even with
   different finite reference dimensions. Normalization is unnecessary
   in this identity. Interpret the expression as the optimal success
   at fixed pure input only for unit vectors.
2. For dimension budget $r$, prove that bounding every achievable
   success by a real number is equivalent to bounding that formula
   for unit vectors on a system and reference both of dimension $d$,
   restricted by system marginal rank at most $r$.
3. With $d,r$ positive and $r$ at most $s$, prove existence of the
   two greatest scores, monotonicity and equality once $r$ reaches $d$.
4. Give a necessary and sufficient criterion for a positive budget
   $r$ to attain the unrestricted optimum at positive $d$. There must
   exist a pure maximizing probe in the dimension-$d$ reference with
   marginal rank at most $r$.

## Meaning of the inputs

Dimensions and vector spaces are typing data. The channel and prior
conditions, equality of the given marginals, and budget comparisons
belong to the problem. The two ceilings require no nonempty space.
The last assertion accepts any actual maximum at dimension $d$, whose
existence is required by the preceding assertion. All definitions are
inherited literally. The first assertion verifies independence of the
chosen purification. There is no condition on the marginal of a mixed
maximizer. No assumed isometry, spectral factorization or optimal test
appears in the hypotheses. Repeated queries, computational costs and
a classification of all mixed maximizers are outside the scope.
