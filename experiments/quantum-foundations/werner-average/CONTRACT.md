# Reconstructing the finite two-copy average

Experimental Part III extension, frozen 2027-01-02. Use the ordered
pair indexing, simultaneous action of a finite group, unnormalized
matrix trace and swap $F$ of the [fourth-moment test](../two-copy-twirl/CONTRACT.md).
Write $P$ for the uniform conjugation average on two copies.

* Check $F^2=I$ and $\operatorname{tr}F=d$. For arbitrary complex
  square matrices $A,B$ of size $d$, establish the trace and swap
  trace of $A\otimes B$ as $\operatorname{tr}A\operatorname{tr}B$
  and $\operatorname{tr}(AB)$, respectively.
* For $d>1$ reconstruct every matrix in the complex span of $I,F$
  from its two traces and establish the converse. The proposed
  reconstruction is
  $W(t,s)=((dt-s)I+(ds-t)F)/(d(d^2-1))$.
* For every ordinary unitary representation, prove both traces are
  unchanged by $P$. No dimension restriction is needed for this step.
* For $d>1$, the normalized fourth character moment equals two exactly
  when $P(X)=W(\operatorname{tr} X,\operatorname{tr}(FX))$ for every
  complex matrix $X$ on the pair. Deduce the product-input formula.

A pair of identical group elements acts, with the second factor
unconjugated. No fixed-space hypothesis, orbit hypothesis or supplied
trace identities are permitted. No density or positivity assumption,
Haar measure or implementation model is part of this question.
