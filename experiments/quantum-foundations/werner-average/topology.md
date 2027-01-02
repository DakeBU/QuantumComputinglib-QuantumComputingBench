# Dependencies of the finite Werner average

## Mathematical route

1. Reindex the trace on ordered pairs. Exchange interchanges row labels,
   so two exchanges cancel and its diagonal counts equal labels.
2. Use these two identities to invert the trace system on the span.
   This is the first step that uses two distinct labels.
3. Independently, transport trace preservation along the tensor-square
   representation. Moving exchange through the average gives the other
   invariant without any assumption on the fourth moment.
4. Identify the image with the fixed space. The fourth-moment criterion
   describes when that space is the required span. Reconstruction gives
   both implications for the averaging formula.
5. The product specialization uses only the formula and the two product
   trace identities.

## References in compiled proof values

| Declaration | References checked |
| --- | --- |
| [exchange_laws](ExchangeTrace.lean) | Row permutation and trace over pairs |
| [product_readout](ExchangeTrace.lean) | The same two helpers and Kronecker trace |
| [reconstruct](WernerBasis.lean) | Exchange laws and two-generator span membership |
| [pair_invariants](WernerTest.lean) | Tensor representation, channel identification, trace preservation, exchange commutation |
| [werner_test](WernerTest.lean) | Tensor representation, channel identification, average projection, fourth-moment criterion, invariants and reconstruction |
| [product_average](WernerTest.lean) | Averaging criterion and product readout |

The product theorem is the single root. The extractor follows local
definitions and proof values, including private and generated helpers.
It logs type references separately and stops direct expansion at imports.
Axiom collection follows the full dependency closure. The reference graph
describes this proof, without a claim of minimality.
