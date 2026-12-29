"""Reproduce query costs and compare two representations of exactly the same bands."""
from access import compile_access
from search import Detector, workload


def main():
    print("n, k, source, adder, qubits, gates, T, controlled T, mean decision gates, max decision gates")
    for n, k in ((4, 3), (8, 6), (16, 8), (32, 30)):
        for kind in (("affine", "array") if n <= 16 else ("affine",)):
            for method in (("ripple", "increment") if kind == "affine" else ("ripple",)):
                source = (dict(affine=(5, 9)) if kind == "affine" else
                          dict(offsets=[(5*i+9) % (1 << n) for i in range(1 << k)]))
                a = compile_access(n, k, **source, method=method)
                # All-ones mask, slot zero is marked. Choose g=k, no extra promise.
                d = Detector(a, (1 << n)-2, (1 << n)-1, 7)
                report = d.budget(k, 2)
                print(n, k, kind, method, a.width, a.cost()["gates"], a.cost()["t_count"],
                      a.cost(controlled=True)["t_count"], report["mean"]["gates"],
                      report["worst"]["gates"], sep=", ")
    # Full replacement, including changed band data, then fresh identical decisions.
    first = Detector(compile_access(8, 6, affine=(5, 9)), 254, 255, 7)
    second = Detector(compile_access(8, 6, affine=(7, 11)), 254, 255, 7)
    assert first.exact_classical() and not second.exact_classical()
    report = workload([(first, 3), (second, 2)], 6, 2)
    print("One rebuild after the initial build")
    for key, value in sorted(report["total"].items()):
        print(key, value)


if __name__ == "__main__":
    main()
