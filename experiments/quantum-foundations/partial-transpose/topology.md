# Partial transpose proof map

The [index rule](TransposeLayout.lean) uses the product ordering of
[jointInput](../werner-average/WernerLayout.lean). The exchange and
Werner definitions come from that same chain. Product mixtures use the
[existing finite definition](../werner-separability/MixtureLayout.lean).

| Local result | Direct proof inputs |
| --- | --- |
| [Product mixtures have PPT](TransposePositive.lean) | Product index identity, positivity under transpose, Kronecker product, reindexing, scaling and addition |
| [Bilinear pairing](TransposePairing.lean) | Double trace sum, involutive change of variables on pairs of indices |
| [Swap test](PptWitness.lean) | Involution on matrices, pairing, exchange image and rank-one trace |
| [Negative sign](PptWitness.lean) | Positive quadratic form and mixture implication |
| [Gram certificate](TwinGram.lean) | Diagonal indicator norm, rank-one multiplication, positivity of an adjoint product |
| [Werner threshold](WernerTranspose.lean) | Swap test via positivity, Werner readout, identity and exchange images, Gram certificate |

The graph follows proof values from both the negative-sign test and the
Werner threshold, including local definitions and generated helpers.
It records types separately and stops at imports. Axiom collection
continues through imports. The finite Python checks supply no premises.
