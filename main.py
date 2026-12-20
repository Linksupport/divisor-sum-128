import os
import sys
from math import gcd, isqrt

LIMIT = 1000
sieve = bytearray(b"\x01") * (LIMIT + 1)
sieve[0:2] = b"\x00\x00"
for i in range(2, isqrt(LIMIT) + 1):
    if sieve[i]:
        sieve[i * i::i] = b"\x00" * (((LIMIT - i * i) // i) + 1)
SMALL = [i for i in range(2, LIMIT + 1) if sieve[i]]
BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
EXPONENTS = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61)
fcache = {}
scache = {}


def isprime(n):
    if n < 2:
        return False
    for p in SMALL:
        if p * p > n:
            break
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while not d & 1:
        d >>= 1
        s += 1
    for a in BASES:
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def perfect_power(n):
    r = isqrt(n)
    if r * r == n:
        return r, 2
    for k in EXPONENTS:
        if (1 << k) > n:
            break
        r = int(n ** (1.0 / k))
        for t in (r - 1, r, r + 1):
            if t > 1 and t ** k == n:
                return t, k
    return None


def rho(n):
    ab = abs
    c = 1
    while True:
        y, r, g, m = 2, 1, 1, 128
        ys = y
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                q = 1
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * ab(x - y) % n
                g = gcd(q, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(ab(x - ys), n)
        if g != n:
            return g, n // g
        c += 1


def merge(dst, src, mul=1):
    for p, e in src.items():
        dst[p] = dst.get(p, 0) + e * mul


def factor(n):
    hit = fcache.get(n)
    if hit is not None:
        return hit
    orig = n
    d = {}
    for p in SMALL:
        if p * p > n:
            break
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            d[p] = e
    if n > 1:
        if isprime(n):
            d[n] = d.get(n, 0) + 1
        else:
            pp = perfect_power(n)
            if pp:
                merge(d, factor(pp[0]), pp[1])
            else:
                a, b = rho(n)
                merge(d, factor(a))
                merge(d, factor(b))
    fcache[orig] = d
    return d


def sigma(x):
    hit = scache.get(x)
    if hit is not None:
        return hit
    s = 1
    for p, e in factor(x).items():
        if e == 1:
            s *= p + 1
        else:
            s *= (p ** (e + 1) - 1) // (p - 1)
    scache[x] = s
    return s


def solve(data):
    tok = data.split()
    if not tok:
        return b""
    n = int(tok[0])
    return ("\n".join(str(sigma(int(tok[i]))) for i in range(1, n + 1)) + "\n").encode()


def main():
    inp = "/input"
    names = []
    if os.path.isdir(inp):
        names = sorted(f for f in os.listdir(inp) if f.endswith(".in"))
    if names:
        os.makedirs("/output", exist_ok=True)
        for f in names:
            with open(os.path.join(inp, f), "rb") as fh:
                data = fh.read()
            out = os.path.join("/output", f[:-3] + ".out")
            with open(out, "wb") as fh:
                fh.write(solve(data))
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
