# BW6-761 — Constant-Time Addition Chains for 761-Bit Base Field Inversion, Square Root, and Cube Root

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25050180.svg)](https://doi.org/10.5281/zenodo.25050180)

Author: **VerifyHash** (<https://verifyhash.com>)  
Date: 2026

Verified, constant-time addition chains for **BW6-761** (the 761-bit pairing-friendly outer curve of **BLS12-377**, used for one-layer proof recursion in **Zexe**, **Arkworks** and **Consensys `gnark-crypto`**).

*(Note: BW6-761's scalar field `Fr` is identically `BLS12-377 Fp`, whose optimized chains are published in [`verifyhash/bls12-377-addition-chains`](https://github.com/verifyhash/bls12-377-addition-chains).)*

## Summary & Comparison vs Live 2026 Production Code (`Consensys/gnark-crypto`)

`Consensys/gnark-crypto` ships four fixed exponentiation chains for BW6-761 `Fp` (generated with `mmcloughlin/addchain` v0.4.0; counts taken from the generated code at commit [`e2877ae`](https://github.com/Consensys/gnark-crypto/tree/e2877ae1b6d32242e73372af127e5cd96d62cc46), 2026-12-08). The chains here compute the same exponents with **`18` to `26` fewer operations**. Three of them (`sqrt`, `cbrt`, `cbrt_helper`) use no more squarings **and** fewer multiplications, so they are cheaper at every `S/M` ratio; `inv_sqrt` uses `3` more squarings and `21` fewer multiplications, so it is cheaper at every `S/M < 7`. For `p - 2` plain binary exponentiation is shown for reference.

| Operation | Chain File | **Ops (`S + M`)** | `0.80S+M` | `0.92S+M` | Regs | Upstream Baseline (`gnark-crypto` / binary) | Margin |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| BW6-761 Fp sqrt (p+1)/4 | `bw6_761_fp_sqrt_752s_112m.acc` | **`864` (`752S + 112M`)** | `713.60` | `803.84` | 18 | Consensys/gnark-crypto `883` (`753S+130M`) | **`-19` ops (`-1S`, `-18M`): fewer S and fewer M** |
| BW6-761 Fp inv_sqrt (p-3)/4 | `bw6_761_fp_invsqrt_756s_109m.acc` | **`865` (`756S + 109M`)** | `713.80` | `804.52` | 20 | Consensys/gnark-crypto `883` (`753S+130M`) | **`-18` ops (`+3S`, `-21M`): cheaper for `S/M < 7`** |
| BW6-761 Fp cbrt (2p+1)/9 | `bw6_761_fp_cbrt1_754s_106m.acc` | **`860` (`754S + 106M`)** | `709.20` | `799.68` | 20 | Consensys/gnark-crypto `885` (`754S+131M`) | **`-25` ops (`0S`, `-25M`): same S, fewer M** |
| BW6-761 Fp cbrt_helper (p-4)/9 | `bw6_761_fp_cbrt2_753s_105m.acc` | **`858` (`753S + 105M`)** | `707.40` | `797.76` | 19 | Consensys/gnark-crypto `884` (`753S+131M`) | **`-26` ops (`0S`, `-26M`): same S, fewer M** |
| BW6-761 Fp inv (p-2) | `bw6_761_fp_inv_758s_107m.acc` | **`865` (`758S + 107M`)** | `713.40` | `804.36` | 19 | binary `1104` (`760S+344M`) | `-239` ops vs binary |

Neither these chains nor the baselines are proved optimal.

## Base Field Prime (`Fp`, 761-bit)

```text
p = 0x122e824fb83ce0ad187c94004faff3eb926186a81d14688528275ef8087be41707ba638e584e91903cebaff25b423048689c8ed12f9fd9071dcd3dc73ebff2e98a116c25667a8f8160cf8aeeaf0a437e6913e6870000082f49d00000000008b
```

## Quick Verification

```bash
python3 verify.py
```

Checks all 5 `.acc` schedules and explicit `_steps.txt` chains from `{1}`, exact `(S, M)` counts, peak live registers, and 100 random 761-bit modular exponentiations per chain (`500/500` total) with zero external dependencies.

## Cite

VerifyHash (2026). *BW6-761: constant-time addition chains for base-field square root, cube root and inversion.* Zenodo. <https://doi.org/10.5281/zenodo.25050180>

## License

MIT License — free for use in cryptographic libraries with attribution.
