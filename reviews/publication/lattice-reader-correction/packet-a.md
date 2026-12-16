# Formal context

Decode the mathematics of the following formal interfaces. Do not search for a
paper, theorem title, intended conclusion, previous review or implementation
transcript. Report quantifiers, actual outputs, conventions, error metric,
assumptions and what does not follow. This packet contains no source verdict.
The exact checked module has SHA-256
`ee765d261707a1daea0b1a8ed1d0919169c86e307e653fad69ecad30fb8e8774`.

## Ambient finite model

`PrimitiveBasis n` abbreviates `Fin n → Fin 2`. Matrix rows index outputs and
columns index inputs. The all-zero basis element is `fun _ => 0`.
`PrimitiveCircuit n` abbreviates `List (PrimitiveGate n)`, with constructors
`x`, `ry`, `rz`, `cx` on their explicit `Fin n` wire labels. `ExactAngle` is
the existing exact-real angle expression type: rational, pi-rational, bounded
twice-arccos-rational, bounded twice-arccos-sqrt-rational, arbitrary real, add,
negate and rational scale. Its `eval : ExactAngle → ℝ` is mathematical
evaluation; `.real r` evaluates to `r`, and `.rational q` to `(q : ℝ)`.

```lean
noncomputable def standardRyMatrix (theta : ℝ) : Matrix (Fin 2) (Fin 2) ℂ :=
  realRotation (theta / 2)
```

Here `realRotation a` is the matrix with rows `(cos a, -sin a)` and
`(sin a, cos a)` over `ℂ`. Gates use the existing tensor/spectator lift.
Chronological list evaluation is:

```lean
evalPrimitiveCircuit [] = 1
evalPrimitiveCircuit (gate :: rest) = evalPrimitiveCircuit rest * evalPrimitiveGate gate
evalPrimitiveCircuit (left ++ right) = evalPrimitiveCircuit right * evalPrimitiveCircuit left
```

The existing `liftGate` maps each wire `i : Fin n` to `i.castSucc : Fin (n+1)`;
no old wire changes its position. `Fin.last n` is the new highest wire.
The existing exact compiler theorem states:

```lean
theorem compileUniformlyControlledRy_eval_controlledRyBlockMatrix
    {qubits controls : ℕ} (wires : Fin controls → Fin qubits) (target : Fin qubits)
    (distinct : ∀ control, wires control ≠ target)
    (angles : PrimitiveBasis controls → ExactAngle) :
    evalPrimitiveCircuit (compileUniformlyControlledRy controls wires target distinct angles) =
      controlledRyBlockMatrix wires target distinct angles
```

For `wires = Fin.castSucc` and `target = Fin.last n`, the controlled matrix
entry at `(a,b)` is zero unless `Fin.init a = Fin.init b`; otherwise it is
`standardRyMatrix (angles (Fin.init a)).eval (a (Fin.last n)) (b (Fin.last n))`.
The compiler emits the existing RY/CX instructions, not an extra gate
constructor or an oracle.

## Definitions

The following declarations lie in namespace
`QuantumBlockEncoding.LatticeRotationTree`; notation is as in the ambient model.

```lean
noncomputable def rotationTree (n : ℕ)
    (θ : (b : ℕ) → PrimitiveBasis b → ExactAngle) : PrimitiveCircuit n :=
  match n with
  | 0 => []
  | b + 1 => (rotationTree b θ).map liftGate ++
      compileUniformlyControlledRy b Fin.castSucc (Fin.last b) Fin.castSucc_ne_last (θ b)

noncomputable def tableAngles : (n : ℕ) → (PrimitiveBasis n → ℝ) →
    (b : ℕ) → PrimitiveBasis b → ExactAngle
  | 0, _ => fun _ _ => .rational 0
  | n + 1, f => fun b x =>
      if h : b = n then
        splitAngle (f (Fin.snoc (h ▸ x) 0)) (f (Fin.snoc (h ▸ x) 1))
      else tableAngles n (marginal f) b x
```

Ambient `RealAmplitudePreparation` definitions used by `tableAngles` are:

```lean
pairNorm a b = Real.sqrt (a ^ 2 + b ^ 2)
splitAngle a b =
  if pairNorm a b = 0 then .rational 0 else
    .real (2 * if b < 0 then -Real.arccos (a / pairNorm a b)
      else Real.arccos (a / pairNorm a b))
marginal f x = pairNorm (f (Fin.snoc x 0)) (f (Fin.snoc x 1))
normSq f = ∑ x, f x ^ 2
prepareCircuit 0 f = []
prepareCircuit (n + 1) f =
  (prepareCircuit n (marginal f)).map liftGate ++
    compileUniformlyControlledRy n Fin.castSucc (Fin.last n) Fin.castSucc_ne_last
      (fun x => splitAngle (f (Fin.snoc x 0)) (f (Fin.snoc x 1)))
```

## Formal interfaces to reconstruct

```lean
theorem firstColumn_error_sq_le {n : ℕ}
    {θ φ : (b : ℕ) → PrimitiveBasis b → ExactAngle} {δ : ℝ}
    (near : ∀ b < n, ∀ x, |(θ b x).eval - (φ b x).eval| ≤ δ) :
    (∑ x : PrimitiveBasis n, ‖evalPrimitiveCircuit (rotationTree n θ) x (fun _ => 0) -
      evalPrimitiveCircuit (rotationTree n φ) x (fun _ => 0)‖ ^ 2) ≤ (n : ℝ) * δ ^ 2 / 4

theorem rotationTree_tableAngles (n : ℕ) (f : PrimitiveBasis n → ℝ) :
    rotationTree n (tableAngles n f) = prepareCircuit n f

theorem normalized_target_error_sq_le {n : ℕ} (f : PrimitiveBasis n → ℝ)
    (nonneg : ∀ x, 0 ≤ f x) (positive : 0 < normSq f)
    {φ : (b : ℕ) → PrimitiveBasis b → ExactAngle} {δ : ℝ}
    (near : ∀ b < n, ∀ x, |(tableAngles n f b x).eval - (φ b x).eval| ≤ δ) :
    (∑ x : PrimitiveBasis n, ‖(f x / Real.sqrt (normSq f) : ℂ) -
      evalPrimitiveCircuit (rotationTree n φ) x (fun _ => 0)‖ ^ 2) ≤ (n : ℝ) * δ ^ 2 / 4
```

All sums here run over the complete finite basis. `‖z‖` in each summand is the
complex absolute value; there is no function-space norm coercion in the formula.
