# NOTES

## Round 1: design

Task: for each X (2..2^62-1), output sigma(X) = sum of divisors, in input order.
Input from `/input/<id>.in` and output `/output/<id>.out`; fall back to
stdin/stdout when `/input` is absent or empty. Python 3.13 stdlib only,
deterministic output, hard 0.75 s wall per test including startup.

### Algorithm pipeline
1. Fast IO: read all bytes, `split()`, `map(int)`. Cache sigma by distinct X.
2. Trial division by primes <= 1000 to strip small factors and count exponents;
   stop early when p*p > remaining n (remaining n is then prime).
3. Deterministic Miller-Rabin for n < 2^64 using the known 7-base set
   `(2, 325, 9375, 28178, 450775, 9780504, 1795265022)`. No probabilistic
   fallback; handles primes, Carmichael numbers, and strong pseudoprimes.
4. Perfect-power check after MR rejects primality and before Pollard rho:
   exact `isqrt` for squares, then prime exponents 3..61 using rounded float
   root followed by exact integer verification. Recursively factor the base
   and multiply exponents, so p^k is instant.
5. Brent's Pollard rho for remaining composites: deterministic polynomial
   constants/seeds (`c` starts at 1 and increments on failure), batched gcd
   with batch size m = 128, tight local-variable inner loop, batched product
   modulo n. Recursive factorization combines prime factors, with a cache of
   cofactor factorizations.
6. Sigma computed multiplicatively from factor exponents:
   product of `(p^(e+1)-1)//(p-1)` using exact integer arithmetic.

### Verification plan
`verify.py` will brute-force sigma for all X in 2..2000 plus seeded random
small X, check required known values (12, prime near 1e9, 2^61-1, the
1000000007*1000000009 semiprime, large prime square, Carmichael 561 and
41041), and time a generated 128-number hard batch. It will not read any
examples directory; all data is seeded/generated in the script.

### Round 1 status
Initial solver written next; timings to be measured and appended after
running verify.py.

## Round 2: first full main.py

Implemented `main.py` with:
- primes <= 1000 via sieve, trial division with early p*p > n exit;
- 7-base deterministic Miller-Rabin;
- exact `isqrt` square check plus odd prime-exponent perfect powers 3..61
  using rounded root and exact verification over r-1, r, r+1;
- Brent rho with batch 128, deterministic starting values, and fallback
  walk when batch gcd collapses to n;
- factor cache and sigma cache;
- file-mode `/input/*.in` -> `/output/*.out` (sorted), stdin/stdout
  fallback when `/input` is missing or has no `.in` files.

Next: write `verify.py` covering brute force, known values, and a seeded
128-number hard timing batch, then run it.

## Round 3: verify.py fixes and results

- First verify run failed under `python3 -P -s` because `-P` omits the script
  directory from `sys.path`; `verify.py` now inserts its own directory.
- Fixed known-value assertions: Mersenne `2^61-1` is checked against explicit
  `2^61` (the brute-force helper would have taken ~1.5 billion iterations),
  and Carmichael sigma values are explicitly 864 for 561 and 56448 for 41041.
- Rewrote `main.py` in full with local `abs` binding in `rho`; file size
  3782 bytes (under 6KB aim).
- Final `verify.py` run:
  - functional checks: OK (2..2000, 400 seeded random small values,
    sigma(12)=28, sigma(999999937)=999999938, sigma(2^61-1)=2^61,
    sigma(1000000016000000063)=(1000000007+1)(1000000009+1),
    square of prime near 2^30, Carmichael 561 and 41041);
  - generated 128-number hard batch: 0.72 s (first-cache pass; solve() with
    cache cleared 0.663 s), output 128 lines; all checks passed.
- Determinism check: two full `solve()` runs on the hard batch byte-identical
  (2315 output bytes). No references to any examples directory in
  `main.py` or `verify.py`.
- Smoke test via stdin/stdout: inputs 12, 561, 41041 gave 28, 864, 56448.

## Final constraint-by-constraint verification

| Requirement | Result |
|---|---|
| Python 3 stdlib only (`os`, `sys`, `math`) | Yes; tested with Python 3.12.3 in this VM, syntax/stdlib is 3.13-compatible |
| `python3 -P -s main.py` runnable | Yes, verify and stdin smoke test ran with these flags |
| Reads `/input/<id>.in`, writes `/output/<id>.out` | Implemented via sorted `.in` scan and mkdir; not exercised against host `/input` because VM harness dirs are outside task dir |
| stdin/stdout fallback when `/input` absent/empty | Verified via pipe smoke test |
| Fast bytes IO, split, int conversion, joined output | Yes (`data.split()`, `sys.stdout.buffer`, join) |
| Deterministic Miller-Rabin <2^64 | Yes, fixed 7-base set `(2,325,9375,28178,450775,9780504,1795265022)` |
| Small factor stripping to 1000 with exponent counting | Yes |
| Perfect-power check exponents 2..61 with exact verify | Yes (isqrt square + odd prime exponents 3..61, r-1/r/r+1 exact test) |
| Brent Pollard rho, batch ~128, deterministic, tuned inner loop | Yes |
| Cache sigma per X and factorizations | Yes (`scache`, `fcache`) |
| Multiplicative sigma with exact integers | Yes |
| Duplicates and N=1..128 input order | `solve` preserves input order; duplicate cache hits |
| `main.py` compact <6KB | 3782 bytes |
| `verify.py` brute force 2..2000 + random small | Passed |
| Known values incl. prime, Mersenne, semiprime, p^2, Carmichael | Passed |
| Timed 128 hard mix | 0.72 s cached / 0.663 s fresh solve(); 128 output lines |
| `verify.py` reads no examples dir, data seeded internally | Verified by grep and code inspection |
| NOTES.md design/algorithms/timing | This file |
