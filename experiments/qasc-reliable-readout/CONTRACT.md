# Repetition for high confidence

Original Part IV extension, frozen 2027-01-02. Use the
[capped bit protocol](../qasc-capped-estimator/CONTRACT.md) unchanged,
including zero for every exhausted run. Form $2j+1$ independent groups
of $n>0$ runs each. Within every group use the same cap, input,
channel, binary effect and success window. Sort the counts of ones
and divide the middle count by $n$.

1. On a list of $2j+1$ counts, if the reported fraction deviates from
   the target by at least a given radius, at least $j+1$ of the group
   fractions do too. Include ties and threshold equality.
2. Use the iterated finite count recurrence for independent groups.
   If $B$ counts bad groups, show that the weight of $3^B$ averaged
   over $t$ groups is $(1+2u)^t$, with $u$ the single-group tail.
3. For a bit probability in $[0,1]$ and $u\le 1/4$, prove the median
   failure probability belongs to $[0,(3/4)^j/2]$. Use the actual
   sorted estimator. Do not assume a concentration inequality.
4. In the clean block setting of the capped estimator use $n\eta^2\ge1$
   with $\eta>0$. Prove the median bound at radius
   $\varepsilon/r+(3/4)^N+\eta$ and the expected query bound
   $4(2j+1)nM$ for the same window length $M$.

The selection index is zero-based. All sampling assumptions and oracle
cost exclusions from the preceding contract remain in effect. No
normality approximation, unbiasedness premise or gate cost claim.
