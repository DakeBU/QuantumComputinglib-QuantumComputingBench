"""An exact two-dimensional illustration using integer pairs for complex numbers."""
from itertools import product
import json

I = range(2)
J = range(4)


def _sum(terms):
    x = y = 0
    for a, b in terms:
        x += a
        y += b
    return x, y


def _mul(z, w):
    a, b = z
    c, d = w
    return a * c - b * d, a * d + b * c


def _bar(z):
    return z[0], -z[1]


def _mat(a, b, c, d):
    return (((a, b), (c, d)), ((-c, d), (a, -b)))


def _product(a, b):
    return tuple(tuple(_sum(_mul(a[i][k], b[k][j]) for k in I) for j in I) for i in I)


def _double(a):
    return tuple(tuple((2*x, 2*y) for x, y in row) for row in a)


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _swap(k):
    return 2 * (k % 2) + k // 2


def check():
    # Store 2U, so all arithmetic stays in the Gaussian integers.
    group = {_mat(*v) for v in product((-1, 1), repeat=4)}
    group.update(_mat(*(s if k == i else 0 for k in J)) for i in J for s in (-2, 2))
    _require(len(group) == 24 and _mat(2, 0, 0, 0) in group, "order or identity")
    scaled = {_double(a) for a in group}
    total = 0
    for a in group:
        adj = tuple(tuple(_bar(a[j][i]) for j in I) for i in I)
        _require(adj in group and _product(adj, a) == _mat(4, 0, 0, 0), "adjoint or norm")
        _require(all(_product(a, b) in scaled for b in group), "closure")
        x, y = _sum(a[i][i] for i in I)
        total += (x*x + y*y)**2
    _require(total == 16 * len(group) * 2, "wrong normalized fourth moment")

    # Each matrix below is 4(U ⊗ U). For E_kl use columns k and l.
    squares = [tuple(tuple(_mul(a[i//2][k//2], a[i%2][k%2]) for k in J)
                     for i in J) for a in group]
    entries = 0
    for k, l in product(J, repeat=2):
        trace, exchange = int(k == l), int(_swap(k) == l)
        for i, j in product(J, repeat=2):
            value = _sum(_mul(v[i][k], _bar(v[j][l])) for v in squares)
            numerator = ((2*trace - exchange) * (i == j)
                         + (2*exchange - trace) * (_swap(i) == j))
            _require(_mul((6, 0), value) == (16 * len(group) * numerator, 0),
                     "matrix unit average")
            entries += 1
    return dict(dimension=2, order=len(group), products=len(group)**2,
                fourth_moment=total // (16 * len(group)), matrix_units=16,
                entries=entries)


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True))
