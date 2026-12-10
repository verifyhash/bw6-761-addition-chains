#!/usr/bin/env python3
"""Zero-dependency verifier for BW6-761 Fp Addition Chains (VerifyHash, https://verifyhash.com)."""
import os, re, random, sys

CHAINS = [
    ('bw6_761_fp_sqrt_752s_112m.acc', 'bw6_761_fp_sqrt_steps.txt', 'BW6-761 Fp sqrt (p+1)/4', 0x122e824fb83ce0ad187c94004faff3eb926186a81d14688528275ef8087be41707ba638e584e91903cebaff25b423048689c8ed12f9fd9071dcd3dc73ebff2e98a116c25667a8f8160cf8aeeaf0a437e6913e6870000082f49d00000000008b, 0x48ba093ee0f382b461f250013ebfcfae49861aa07451a214a09d7be021ef905c1ee98e39613a4640f3aebfc96d08c121a2723b44be7f641c7734f71cfaffcba62845b09599ea3e05833e2bbabc290df9a44f9a1c000020bd27400000000023, 752, 112),
    ('bw6_761_fp_invsqrt_756s_109m.acc', 'bw6_761_fp_invsqrt_steps.txt', 'BW6-761 Fp inv_sqrt (p-3)/4', 0x122e824fb83ce0ad187c94004faff3eb926186a81d14688528275ef8087be41707ba638e584e91903cebaff25b423048689c8ed12f9fd9071dcd3dc73ebff2e98a116c25667a8f8160cf8aeeaf0a437e6913e6870000082f49d00000000008b, 0x48ba093ee0f382b461f250013ebfcfae49861aa07451a214a09d7be021ef905c1ee98e39613a4640f3aebfc96d08c121a2723b44be7f641c7734f71cfaffcba62845b09599ea3e05833e2bbabc290df9a44f9a1c000020bd27400000000022, 756, 109),
    ('bw6_761_fp_cbrt1_754s_106m.acc', 'bw6_761_fp_cbrt1_steps.txt', 'BW6-761 Fp cbrt (2p+1)/9', 0x122e824fb83ce0ad187c94004faff3eb926186a81d14688528275ef8087be41707ba638e584e91903cebaff25b423048689c8ed12f9fd9071dcd3dc73ebff2e98a116c25667a8f8160cf8aeeaf0a437e6913e6870000082f49d00000000008b, 0x40a55d8d39bc026773820e39fee3634596b017ab120fac841cfdc371e546b93570cf9addabc2058f117ee35db640abac1e9e6d9270713c8b14a0dba7fb8e0a5ace76d5da4feca8e874a90a6d19080c6c2046c1e000001d19ea00000000001f, 754, 106),
    ('bw6_761_fp_cbrt2_753s_105m.acc', 'bw6_761_fp_cbrt2_steps.txt', 'BW6-761 Fp cbrt_helper (p-4)/9', 0x122e824fb83ce0ad187c94004faff3eb926186a81d14688528275ef8087be41707ba638e584e91903cebaff25b423048689c8ed12f9fd9071dcd3dc73ebff2e98a116c25667a8f8160cf8aeeaf0a437e6913e6870000082f49d00000000008b, 0x2052aec69cde0133b9c1071cff71b1a2cb580bd58907d6420e7ee1b8f2a35c9ab867cd6ed5e102c788bf71aedb2055d60f4f36c938389e458a506dd3fdc7052d673b6aed27f654743a5485368c840636102360f000000e8cf500000000000f, 753, 105),
    ('bw6_761_fp_inv_758s_107m.acc', 'bw6_761_fp_inv_steps.txt', 'BW6-761 Fp inv (p-2)', 0x122e824fb83ce0ad187c94004faff3eb926186a81d14688528275ef8087be41707ba638e584e91903cebaff25b423048689c8ed12f9fd9071dcd3dc73ebff2e98a116c25667a8f8160cf8aeeaf0a437e6913e6870000082f49d00000000008b, 0x122e824fb83ce0ad187c94004faff3eb926186a81d14688528275ef8087be41707ba638e584e91903cebaff25b423048689c8ed12f9fd9071dcd3dc73ebff2e98a116c25667a8f8160cf8aeeaf0a437e6913e6870000082f49d000000000089, 758, 107),
]

def verify_acc(path, P, E, expS, expM):
    ops = []
    ret_var = None
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('//') or line == 'x = 1': continue
            if line.startswith('return '): ret_var = line.split()[1]; continue
            lhs, rhs = [s.strip() for s in line.split('=')]
            m = re.match(r'double\((\w+)\)', rhs)
            if m: ops.append((lhs, 'dbl', m.group(1), None, 1)); continue
            m = re.match(r'shift\((\w+),\s*(\d+)\)', rhs)
            if m: ops.append((lhs, 'sh', m.group(1), None, int(m.group(2)))); continue
            m = re.match(r'add\(shift\((\w+),\s*(\d+)\),\s*(\w+)\)', rhs)
            if m: ops.append((lhs, 'shadd', m.group(1), m.group(3), int(m.group(2)))); continue
            m = re.match(r'add\((\w+),\s*(\w+)\)', rhs)
            if m: ops.append((lhs, 'add', m.group(1), m.group(2), 0)); continue
            raise ValueError(f'Unparsed: {line}')
    env = {'x': 1}; nS = 0; nM = 0
    for lhs, kind, a, b, s in ops:
        if kind == 'dbl': env[lhs] = env[a] * 2; nS += 1
        elif kind == 'sh': env[lhs] = env[a] << s; nS += s
        elif kind == 'add': env[lhs] = env[a] + env[b]; nM += 1
        elif kind == 'shadd': env[lhs] = (env[a] << s) + env[b]; nS += s; nM += 1
    assert env[ret_var] == E, f'Symbolic mismatch in {path}'
    assert nS == expS and nM == expM, f'Count mismatch in {path}: {nS}S+{nM}M != {expS}S+{expM}M'
    last_use = {}
    for idx, (lhs, kind, a, b, s) in enumerate(ops):
        last_use[a] = idx
        if b: last_use[b] = idx
    last_use[ret_var] = len(ops)
    live = {'x'}; max_live = 1
    for idx, (lhs, kind, a, b, s) in enumerate(ops):
        live.add(lhs)
        if len(live) > max_live: max_live = len(live)
        for v in list(live):
            if last_use.get(v, -1) <= idx: live.remove(v)
    rng = random.Random(20260401)
    for _ in range(100):
        base = rng.randrange(2, P - 1)
        fenv = {'x': base}
        for lhs, kind, a, b, s in ops:
            if kind == 'dbl': fenv[lhs] = (fenv[a] * fenv[a]) % P
            elif kind == 'sh':
                v = fenv[a]
                for _k in range(s): v = (v * v) % P
                fenv[lhs] = v
            elif kind == 'add': fenv[lhs] = (fenv[a] * fenv[b]) % P
            elif kind == 'shadd':
                v = fenv[a]
                for _k in range(s): v = (v * v) % P
                fenv[lhs] = (v * fenv[b]) % P
        assert fenv[ret_var] == pow(base, E, P), f'Modular check failed in {path}'
    return nS, nM, max_live

def verify_steps(path, E, expS, expM):
    vals = [1]; nS = 0; nM = 0
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'): continue
            k, i, j = [int(x) for x in line.split()]
            assert k == len(vals) and 0 <= i < k and 0 <= j < k
            if i == j: nS += 1
            else: nM += 1
            vals.append(vals[i] + vals[j])
    assert vals[-1] == E and nS == expS and nM == expM

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    for acc, steps, label, P, E, expS, expM in CHAINS:
        nS, nM, regs = verify_acc(os.path.join(base_dir, acc), P, E, expS, expM)
        verify_steps(os.path.join(base_dir, steps), E, expS, expM)
        print(f'[PASS 100/100] {label:32s}: {nS+nM:3d} ops = {nS:3d}S + {nM:2d}M | 0.80={0.8*nS+nM:6.2f} | 0.92={0.92*nS+nM:6.2f} | regs={regs}')
    print(f'\nALL {len(CHAINS)}/{len(CHAINS)} CHAINS ({len(CHAINS)*100}/{len(CHAINS)*100} modular checks) VERIFIED PASS!')

if __name__ == '__main__':
    main()
