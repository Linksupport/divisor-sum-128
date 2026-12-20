import os
import random
import sys
import time
from math import isqrt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import main


def brute(x):
    s = 0
    r = isqrt(x)
    for d in range(1, r + 1):
        if x % d == 0:
            s += d
            if d * d != x:
                s += x // d
    return s


def check(x, want=None, label=""):
    got = main.sigma(x)
    if want is None:
        want = brute(x)
    assert got == want, f"{label or x}: got {got}, want {want}"
    return got


def isprime_slow(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def next_prime(n):
    if n <= 2:
        return 2
    n |= 1
    while not main.isprime(n):
        n += 2
    return n


def main_checks():
    for x in range(2, 2001):
        check(x)
    rng = random.Random(20261220)
    for _ in range(400):
        x = rng.randint(2, 10**7)
        check(x, label=f"random {x}")

    assert check(12, 28) == 28
    assert check(999999937, 999999938) == 999999938
    assert check(2**61 - 1, 2**61) == 2**61
    a, b = 1000000007, 1000000009
    assert isprime_slow(a) and isprime_slow(b)
    prod = a * b
    assert prod == 1000000016000000063
    assert check(prod, (a + 1) * (b + 1)) == (a + 1) * (b + 1)
    p = next_prime(2**30)
    assert check(p * p, 1 + p + p * p, "large prime square") == 1 + p + p * p
    assert check(561, 864) == 864
    assert check(41041, 56448) == 56448
    print("functional checks: OK (2..2000, 400 random, known values)")


def prime_near(lo, hi, rng):
    while True:
        p = rng.randrange(lo, hi) | 1
        if main.isprime(p):
            return p


def build_hard(seed=12345):
    rng = random.Random(seed)
    xs = []
    # 32 semiprimes: two primes near 2^31
    for _ in range(32):
        p = prime_near(2**30 + 1, 2**31 - 1, rng)
        q = prime_near(2**30 + 1, 2**31 - 1, rng)
        xs.append(p * q)
    # 24 primes near 2^62
    for _ in range(24):
        xs.append(prime_near(2**61 + 1, 2**62 - 1, rng))
    # 24 prime squares near 2^62 (square of prime near 2^31)
    for _ in range(24):
        p = prime_near(2**30 + 1, 2**31 - 1, rng)
        xs.append(p * p)
    # 24 smooth numbers (product of small primes with exponents)
    small = main.SMALL[:30]
    for _ in range(24):
        x = 1
        while x < 2**50:
            p = rng.choice(small)
            if x * p >= 2**62:
                break
            x *= p
        xs.append(max(2, x))
    # 24 remaining: prime powers, Carmichael-like, products with large factor
    carm = [561, 1105, 1729, 2465, 2821, 6601, 8911, 41041, 62745]
    for i in range(24):
        if i < len(carm):
            xs.append(carm[i])
        elif i < 16:
            p = prime_near(2**10, 2**15, rng)
            k = rng.choice([2, 3, 4, 5])
            v = p**k
            if v > 2**62:
                v = p * p
            xs.append(v)
        else:
            p = prime_near(2**20, 2**25, rng)
            q = prime_near(2**35, 2**36, rng)
            v = p * q
            if v >= 2**62:
                v = p * q // 2 * 2
            xs.append(v)
    assert len(xs) == 128
    for x in xs:
        assert 2 <= x < 2**62
    return xs


def timing():
    xs = build_hard()
    t0 = time.perf_counter()
    out = [main.sigma(x) for x in xs]
    dt = time.perf_counter() - t0
    assert all(isinstance(v, int) and v > 0 for v in out)
    print(f"hard batch: 128 numbers solved in {dt:.4f}s")
    main.fcache.clear()
    main.scache.clear()
    t1 = time.perf_counter()
    data = (str(len(xs)) + "\n" + "\n".join(map(str, xs)) + "\n").encode()
    res = main.solve(data)
    dt2 = time.perf_counter() - t1
    lines = res.decode().split()
    assert len(lines) == 128
    print(f"solve() batch (including parsing): {dt2:.4f}s; output lines={len(lines)}")


if __name__ == "__main__":
    main_checks()
    timing()
    print("ALL VERIFY CHECKS PASSED")
