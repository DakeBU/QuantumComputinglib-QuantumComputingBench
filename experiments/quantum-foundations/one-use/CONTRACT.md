# A general one-use decision problem

Local mathematical problem frozen 2027-01-02 against commit
45ee86f04a67e2096aab7ccd00cd489f07662bb1. It extends the
[fixed qubit example](../channel-priors/README.md) within the
[Part III plan](../../../docs/quantum-domain-roadmap.md).

Two completely positive trace-preserving complex linear maps take a
system of dimension $d$ to dimension $f$. The first occurs with
probability $p$ in the closed unit interval. Use the device once on
the system with an untouched reference of dimension $r$. One joint
density operator is used under either hypothesis. A binary effect on
the joint output guesses the first map on acceptance. Average success
includes both conditional probabilities with their prior weights.

1. Characterize every real upper bound on the possible successes by
   testing just unit vectors. For each vector use half of one plus
   half of the trace norm of the difference of the two prior-weighted
   output states.
2. For positive input and reference dimensions show that some pure
   input and a projective binary measurement attain the greatest
   possible success, including among mixed inputs and all effects.
3. Given any finite probability mixture of unit vectors and one
   fixed effect, characterize saturation of any valid ceiling. Every
   positive-weight component must reach that same ceiling with that
   same effect, and this condition suffices. Prove this algebraic
   statement even for linear maps and real weights on the two
   hypotheses outside their physical domain, provided the ceiling
   holds for the entire test set. Mixture weights stay nonnegative
   and sum to one.

## Scope and binder audit

System indices precede reference indices. Both outputs use the same
flattening. The state and effect inequalities, trace normalization,
amplification, absolute value and real trace use the linked definitions
in the [packet](INTERFACES.md). The outcome set and vector score are
literal formulas. Only the outer product is used, so vector phase is
immaterial. There is no choice of a preferred ensemble, channel
representation or basis for the test.

Dimensions, maps and finite indices are typing data. Channel conditions,
prior bounds, state and effect conditions and ensemble data come from
the problem. The lower dimension bounds ensure actual inputs exist
when asserting attainment. A ceiling is a quantified bound over all
strategies. Empty input spaces need no convention for a maximum in
the first statement. No spectral decomposition, convex reduction or
optimal measurement is supplied as an assumption. This is a
finite-dimensional mathematical experiment. It supplies no resource
bound, admission decision or model score.
