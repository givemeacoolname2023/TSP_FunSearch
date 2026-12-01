## Exact-optimality certification (Held-Karp, n = 12, 15, 18, 20)

Uniform random instances with integer coordinates, solved to optimality by
Held-Karp dynamic programming (validated against brute force for n <= 8).
Every method runs the **same frozen skeleton** as the main study; the only
question is whether it reproduces the proven optimum.

| instance | n | exact optimum | lsonly | random (seed) | worst | related | nearest-ins-ls | evolved (LLM, seed 0) |
|---|---|---|---|---|---|---|---|---|
| `cert12_a` | 12 | 3411 | optimal | optimal | optimal | optimal | optimal | optimal |
| `cert12_b` | 12 | 2772 | optimal | optimal | optimal | optimal | optimal | optimal |
| `cert15_a` | 15 | 3503 | optimal | optimal | optimal | optimal | optimal | optimal |
| `cert15_b` | 15 | 3200 | optimal | optimal | optimal | optimal | optimal | optimal |
| `cert18_a` | 18 | 3147 | optimal | optimal | optimal | optimal | optimal | optimal |
| `cert18_b` | 18 | 3903 | optimal | optimal | optimal | optimal | +2.79% | optimal |
| `cert20_a` | 20 | 3521 | optimal | optimal | optimal | optimal | optimal | optimal |
| `cert20_b` | 20 | 4350 | +0.74% | optimal | optimal | optimal | +1.72% | optimal |
| **optimal on** |  |  | **7/8** | **8/8** | **8/8** | **8/8** | **6/8** | **8/8** |

The generated `.tsp` files live next to this report (`--seed 0` makes them
reproducible). They are a correctness check, not a benchmark: they belong to
no split, are never used for selection, and are therefore **not** part of the
dataset committed under `tsp_files/`.

**Verdict:** every method that runs the ILS loop (random (seed), worst, related, evolved (LLM, seed 0)) reproduced the optimum on all 8 instances, whereas the single-pass methods (lsonly, nearest-ins-ls) fell short on the largest ones: lsonly missed cert20_b; nearest-ins-ls missed cert18_b, cert20_b.
