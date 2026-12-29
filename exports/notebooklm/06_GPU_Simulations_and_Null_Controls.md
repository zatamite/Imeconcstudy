# RTX 5070 Ti CUDA Simulations & Null Controls

## Verified Round 3 Benchmark (`round3_gpu_results.json`)
- **Backend / Device:** PyTorch CUDA — NVIDIA GeForce RTX 5070 Ti Laptop GPU
- **Runtime:** 19.49 s | **Ensemble Runs:** 20 | **Oscillators (N):** 500 | **Assertions Passed:** `True`

### Experiment A1 vs. A2 — Warm-Start Lorentzian Kuramoto Hysteresis
| Variant | Warm-Start Continuity Gap at K=8 | Hysteresis Loop Area | Interpretation |
| :--- | :---: | :---: | :--- |
| A1: Overdamped standard (`m=0`) | `0.0` | `0.0887` | Continuous 2nd-order transition (negligible hysteresis) |
| A2: Inertial (`m=2.0`) | `0.0068` | `1.6744` | Genuine 1st-order bistable hysteresis (~19x larger loop) |

#### Sampled Order Parameter `R(K)` — A1 Overdamped (Fwd vs. Bwd Ascending)
```json
{
  "fwd": {
    "0.0": 0.0402,
    "1.0256": 0.0579,
    "2.0513": 0.1752,
    "3.0769": 0.5973,
    "4.1026": 0.7292,
    "5.1282": 0.794,
    "6.1538": 0.8369,
    "8.0": 0.8843
  },
  "bwd_asc": {
    "0.0": 0.0391,
    "1.0256": 0.0551,
    "2.0513": 0.2829,
    "3.0769": 0.6023,
    "4.1026": 0.7283,
    "5.1282": 0.7935,
    "6.1538": 0.8374,
    "8.0": 0.8843
  }
}
```
#### Sampled Order Parameter `R(K)` — A2 Inertial (Fwd vs. Bwd Ascending)
```json
{
  "fwd": {
    "0.0": 0.0404,
    "1.0256": 0.0437,
    "2.0513": 0.0475,
    "3.0769": 0.0474,
    "4.1026": 0.1453,
    "5.1282": 0.4206,
    "6.1538": 0.6172,
    "8.0": 0.6996
  },
  "bwd_asc": {
    "0.0": 0.0394,
    "1.0256": 0.0449,
    "2.0513": 0.1819,
    "3.0769": 0.5725,
    "4.1026": 0.6852,
    "5.1282": 0.7049,
    "6.1538": 0.7128,
    "8.0": 0.7064
  }
}
```

### Experiment B — NaN-Free Two-Well Langevin Neural Inertia vs. Single-Well Ramp-Lag Control
| Potential | Ramp Steps | Total Time `T` | Noise `D` | `EC50` Induction | `EC50` Emergence | `ΔEC50` | Hill Ind | Hill Emg |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 2-WELL (bistable) | 300 | 15.0 | 0.08 | `2.0523` | `-0.0567` | **`2.1091`** | 8.591 | 0.558 |
| 1-WELL (no barrier) | 300 | 15.0 | 0.08 | `1.1886` | `0.8031` | **`0.3855`** | 8.766 | 3.842 |
| 2-WELL (bistable) | 300 | 15.0 | 0.2 | `1.7771` | `0.2215` | **`1.5555`** | 6.73 | 1.016 |
| 1-WELL (no barrier) | 300 | 15.0 | 0.2 | `1.1795` | `0.8186` | **`0.3609`** | 5.408 | 5.058 |
| 2-WELL (bistable) | 600 | 30.0 | 0.08 | `1.7978` | `0.193` | **`1.6048`** | 17.23 | 2.081 |
| 1-WELL (no barrier) | 600 | 30.0 | 0.08 | `1.091` | `0.9013` | **`0.1897`** | 10.456 | 8.638 |
| 2-WELL (bistable) | 600 | 30.0 | 0.2 | `1.4917` | `0.5292` | **`0.9624`** | 5.361 | 2.959 |
| 1-WELL (no barrier) | 600 | 30.0 | 0.2 | `1.0852` | `0.8944` | **`0.1909`** | 11.701 | 6.072 |
| 2-WELL (bistable) | 1500 | 75.0 | 0.08 | `1.5386` | `0.4441` | **`1.0946`** | 16.914 | 3.106 |
| 1-WELL (no barrier) | 1500 | 75.0 | 0.08 | `1.0421` | `0.9608` | **`0.0813`** | 18.746 | 12.482 |
| 2-WELL (bistable) | 1500 | 75.0 | 0.2 | `1.2518` | `0.7478` | **`0.504`** | 7.506 | 8.968 |
| 1-WELL (no barrier) | 1500 | 75.0 | 0.2 | `1.0277` | `0.9507` | **`0.077`** | 19.512 | 12.35 |

**Key takeaway:** The barrier-free `1-WELL` control shrinks with slower ramps but is **noise-invariant** (`0.081` vs. `0.077` at `T=75`), whereas the true bistable `2-WELL` drops steeply with **both** slower ramp time and higher noise (Kramers escape: `1.095` at `D=0.08` → `0.504` at `D=0.20`).

### Experiment C — Side-by-Side `DFA` vs. Gottwald-Melbourne `0-1 Chaos (K_01)` Divergence
| Synthetic Regime (Identical Trajectories, `T=4096`, 12 trials) | `DFA` Envelope | `DFA` Raw | `0-1 Chaos K_01` | Std (`K_01`) |
| :--- | :---: | :---: | :---: | :---: |
| `1_near_periodic_low_noise` | `1.397` ± 0.007 | `0.126` | **`0.015`** | 0.011 |
| `2_damped_osc_pink_envelope_critical_like` | `1.089` ± 0.036 | `0.179` | **`0.751`** | 0.146 |
| `3_chaotic_logistic_modulated_osc` | `0.5` ± 0.035 | `0.131` | **`0.806`** | 0.077 |
| `4_linear_ar1_narrowband_a0.85` | `0.733` ± 0.028 | `0.373` | **`0.976`** | 0.024 |
| `5_linear_ar1_narrowband_a0.96` | `0.954` ± 0.031 | `0.339` | **`0.973`** | 0.015 |
| `6_white_noise_plus_carrier` | `0.565` ± 0.033 | `0.252` | **`0.979`** | 0.019 |

**Key takeaway:** Linear narrowband `AR(1)` (`K_01 = 0.973–0.976`) and white noise + carrier (`0.979`) **saturate above true chaos (`0.806`)**, while `DFA_env` drops from `1.089` (pink critical-like) to `0.500` (chaotic logistic) and `0.565` (white noise)—explaining opposite criticality headlines across papers (`M012` vs. `C017` vs. `M018`).

## Retained Valid Controls From Round 2 (`round2_gpu_results.json`)
> Audit transparency note: Round 2's `exp_a2` backward sweep had a cold-start random reset bug (`R=0.2054` vs `0.6963` at `K=8`) and `exp_b` `ramp_steps=150` returned `NaN`; both were fixed in Round 3 above. The two Round 2 controls below remain fully valid:

### Passive Linear `AR(1)` Narrowband-Filter Control (`exp_a4_passive_ar1_control`)
| AR(1) Pole `a` | Measured Variance | Theoretical Variance | Measured `AC1` |
| :---: | :---: | :---: | :---: |
| `0.1` | `1.007` | `1.01` | **`0.0981`** |
| `0.178` | `1.029` | `1.033` | **`0.1678`** |
| `0.256` | `1.07` | `1.07` | **`0.2566`** |
| `0.335` | `1.126` | `1.126` | **`0.3297`** |
| `0.413` | `1.202` | `1.205` | **`0.4084`** |
| `0.491` | `1.316` | `1.318` | **`0.4897`** |
| `0.569` | `1.473` | `1.479` | **`0.5659`** |
| `0.647` | `1.71` | `1.721` | **`0.6421`** |
| `0.725` | `2.076` | `2.111` | **`0.72`** |
| `0.804` | `2.788` | `2.824` | **`0.8002`** |
| `0.882` | `4.383` | `4.496` | **`0.8772`** |
| `0.96` | `11.789` | `12.755` | **`0.9548`** |

### Bimodal 11 Hz vs. 13 Hz Cluster Proxy (`exp_a3_bimodal_c003_proxy`)
```json
{
  "note": "Two-cluster Lorentzian population (delta_omega=4.0, proxy for C003 propofol 11 Hz alpha vs dexmedetomidine 13 Hz spindle divergence).",
  "weak_intercluster_ratio_0.15": {
    "R_global_at_K4": 0.5313,
    "R_11Hz_at_K4": 0.8411,
    "R_13Hz_at_K4": 0.8434,
    "R_global_at_K8": 0.586,
    "R_11Hz_at_K8": 0.9392,
    "R_13Hz_at_K8": 0.9408
  },
  "strong_intercluster_ratio_0.80": {
    "R_global_at_K4": 0.843,
    "R_11Hz_at_K4": 0.9082,
    "R_13Hz_at_K4": 0.9112,
    "R_global_at_K8": 0.9722,
    "R_11Hz_at_K8": 0.9855,
    "R_13Hz_at_K8": 0.9856
  }
}
```

## Full Reproducible Source Code (`simulations/round3_gpu_verified.py`)
```python
"""Round 3 Verified RTX GPU Benchmark:
  1. Exp A1: Overdamped 500-oscillator Lorentzian Kuramoto WITH WARM-START backward sweep.
  2. Exp A2: Inertial (m=2.0) 500-oscillator Lorentzian Kuramoto WITH WARM-START backward sweep.
  3. Exp B: NaN-free two-well Langevin neural inertia vs linear single-well PK/ramp-lag control.
  4. Exp C: Side-by-side Amplitude-Envelope DFA (alpha) vs Gottwald-Melbourne Modified 0-1 Chaos (K_01)
            on IDENTICAL trajectories (resolving M012 IV DMT vs C017 5-MeO-DMT sign contradiction).

Includes strict programmatic assertions verifying warm-start continuity and zero NaNs.
Writes results to simulations/round3_gpu_results.json.
"""

import json
import math
import pathlib
import time

import numpy as np

OUT_PATH = pathlib.Path(r"c:\Users\zatam\Downloads\Imeconcstudy\simulations\round3_gpu_results.json")
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

USE_TORCH = False
try:
    import torch
    if torch.cuda.is_available():
        USE_TORCH = True
        DEVICE = torch.device("cuda")
        GPU_NAME = torch.cuda.get_device_name(0)
        torch.manual_seed(42)
    else:
        DEVICE = None
        GPU_NAME = "CPU (torch no CUDA)"
except ImportError:
    torch = None
    DEVICE = None
    GPU_NAME = "CPU (NumPy fallback)"

np.random.seed(42)


def sample_lorentzian(shape, loc=0.0, scale=1.0, clip=12.0):
    u = np.random.uniform(0.01, 0.99, size=shape)
    return np.clip(loc + scale * np.tan(math.pi * (u - 0.5)), loc - clip, loc + clip)


def hysteresis_area(fwd_k, fwd_r, bwd_k, bwd_r):
    bwd_r_asc = np.asarray(bwd_r, dtype=float)[::-1]
    fwd_r_arr = np.asarray(fwd_r, dtype=float)
    fn = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
    return float(fn(np.abs(bwd_r_asc - fwd_r_arr), fwd_k))


def run_kuramoto_sweep(omega_np, k_schedule, init_state=None, dt=0.02, steps_per_k=300, burn_steps=120, sigma=0.25, inertia=0.0):
    """Run Kuramoto sweep returning both stats and final (theta, vel) for warm-start continuation."""
    B, N = omega_np.shape
    sqrt_dt = math.sqrt(dt)

    if USE_TORCH:
        omega = torch.tensor(omega_np, dtype=torch.float32, device=DEVICE)
        if init_state is None:
            theta = torch.rand((B, N), dtype=torch.float32, device=DEVICE) * (2.0 * math.pi)
            vel = torch.zeros((B, N), dtype=torch.float32, device=DEVICE)
        else:
            theta = init_state[0].clone()
            vel = init_state[1].clone()

        r_means, r_vars, r_ac1s = [], [], []
        for K in k_schedule:
            K_f = float(K)
            r_trace = []
            for s in range(steps_per_k):
                c = torch.cos(theta).mean(dim=1, keepdim=True)
                sn = torch.sin(theta).mean(dim=1, keepdim=True)
                coupling = K_f * (sn * torch.cos(theta) - c * torch.sin(theta))
                R_now = torch.sqrt(c.squeeze(1) ** 2 + sn.squeeze(1) ** 2)
                noise = sigma * sqrt_dt * torch.randn_like(theta)
                if inertia <= 0.0:
                    theta = theta + (omega + coupling) * dt + noise
                else:
                    acc = (omega + coupling - vel) / inertia
                    vel = vel + acc * dt + noise / inertia
                    theta = theta + vel * dt
                if s >= burn_steps:
                    r_trace.append(R_now)
            R_mat = torch.stack(r_trace, dim=1)
            r_means.append(float(R_mat.mean().item()))
            Rc = R_mat - R_mat.mean(dim=1, keepdim=True)
            var = (Rc ** 2).mean(dim=1)
            ac1 = (Rc[:, :-1] * Rc[:, 1:]).mean(dim=1) / (var + 1e-8)
            r_vars.append(float(var.mean().item()))
            r_ac1s.append(float(ac1.mean().item()))
        final_state = (theta.detach().clone(), vel.detach().clone())
    else:
        if init_state is None:
            theta = np.random.uniform(0.0, 2.0 * math.pi, size=(B, N))
            vel = np.zeros((B, N))
        else:
            theta = init_state[0].copy()
            vel = init_state[1].copy()
        r_means, r_vars, r_ac1s = [], [], []
        for K in k_schedule:
            K_f = float(K)
            r_trace = []
            for s in range(steps_per_k):
                c = np.cos(theta).mean(axis=1, keepdims=True)
                sn = np.sin(theta).mean(axis=1, keepdims=True)
                coupling = K_f * (sn * np.cos(theta) - c * np.sin(theta))
                R_now = np.sqrt(c[:, 0] ** 2 + sn[:, 0] ** 2)
                noise = sigma * sqrt_dt * np.random.normal(size=theta.shape)
                if inertia <= 0.0:
                    theta = theta + (omega_np + coupling) * dt + noise
                else:
                    acc = (omega_np + coupling - vel) / inertia
                    vel = vel + acc * dt + noise / inertia
                    theta = theta + vel * dt
                if s >= burn_steps:
                    r_trace.append(R_now)
            R_mat = np.stack(r_trace, axis=1)
            r_means.append(float(R_mat.mean()))
            Rc = R_mat - R_mat.mean(axis=1, keepdims=True)
            var = (Rc ** 2).mean(axis=1)
            ac1 = (Rc[:, :-1] * Rc[:, 1:]).mean(axis=1) / (var + 1e-8)
            r_vars.append(float(var.mean()))
            r_ac1s.append(float(ac1.mean()))
        final_state = (theta.copy(), vel.copy())

    out = {
        "k": [round(float(x), 4) for x in k_schedule],
        "R": [round(x, 4) for x in r_means],
        "R_var": [round(x, 6) for x in r_vars],
        "R_ac1": [round(x, 4) for x in r_ac1s],
    }
    return out, final_state


def fit_hill_ec50(c_vals, p_awake):
    c_vals = np.asarray(c_vals, dtype=float)
    p_awake = np.asarray(p_awake, dtype=float)
    diffs = p_awake - 0.5
    crossings = np.where(np.diff(np.sign(diffs)) != 0)[0]
    if len(crossings) == 0:
        return float("nan"), float("nan")
    i = int(crossings[0])
    p0, p1 = p_awake[i], p_awake[i + 1]
    c0, c1 = c_vals[i], c_vals[i + 1]
    ec50 = c0 + (0.5 - p0) * (c1 - c0) / (p1 - p0 + 1e-12)
    dp_dc = abs(p1 - p0) / (abs(c1 - c0) + 1e-12)
    return float(ec50), float(4.0 * max(abs(ec50), 0.1) * dp_dc)


def run_langevin_inertia(n_traj=2000, ramp_steps=600, dt=0.05, noise_D=0.15, double_well=True):
    """Wider sweep c in [-0.5, 2.5] guaranteeing complete crossing on both induction and emergence."""
    c_fwd = np.linspace(-0.5, 2.5, ramp_steps)
    c_bwd = c_fwd[::-1]
    sqrt_2Ddt = math.sqrt(2.0 * noise_D * dt)
    if USE_TORCH:
        x = torch.full((n_traj,), 1.0, dtype=torch.float32, device=DEVICE)
        p_fwd = []
        for c in c_fwd:
            cf = float(c)
            drift = -(x ** 3 - x + 0.6 * (cf - 1.0)) if double_well else -(x - (1.0 - 1.0 * cf))
            x = x + drift * dt + sqrt_2Ddt * torch.randn_like(x)
            p_fwd.append(float((x > 0.0).float().mean().item()))
        # Warm-start emergence directly from end of induction!
        p_bwd = []
        for c in c_bwd:
            cf = float(c)
            drift = -(x ** 3 - x + 0.6 * (cf - 1.0)) if double_well else -(x - (1.0 - 1.0 * cf))
            x = x + drift * dt + sqrt_2Ddt * torch.randn_like(x)
            p_bwd.append(float((x > 0.0).float().mean().item()))
    else:
        x = np.full(n_traj, 1.0)
        p_fwd = []
        for c in c_fwd:
            drift = -(x ** 3 - x + 0.6 * (c - 1.0)) if double_well else -(x - (1.0 - 1.0 * c))
            x = x + drift * dt + sqrt_2Ddt * np.random.normal(size=n_traj)
            p_fwd.append(float((x > 0.0).mean()))
        p_bwd = []
        for c in c_bwd:
            drift = -(x ** 3 - x + 0.6 * (c - 1.0)) if double_well else -(x - (1.0 - 1.0 * c))
            x = x + drift * dt + sqrt_2Ddt * np.random.normal(size=n_traj)
            p_bwd.append(float((x > 0.0).mean()))

    ec50_ind, hill_ind = fit_hill_ec50(c_fwd, p_fwd)
    ec50_emg, hill_emg = fit_hill_ec50(c_bwd[::-1], p_bwd[::-1])
    assert not math.isnan(ec50_ind), f"NaN ec50_ind for steps={ramp_steps}, D={noise_D}, 2well={double_well}"
    assert not math.isnan(ec50_emg), f"NaN ec50_emg for steps={ramp_steps}, D={noise_D}, 2well={double_well}"
    return {
        "n_traj": n_traj,
        "ramp_steps": ramp_steps,
        "total_time_T": round(ramp_steps * dt, 2),
        "noise_D": noise_D,
        "double_well": double_well,
        "ec50_induction": round(ec50_ind, 4),
        "ec50_emergence": round(ec50_emg, 4),
        "delta_ec50": round(ec50_ind - ec50_emg, 4),
        "hill_induction": round(hill_ind, 3),
        "hill_emergence": round(hill_emg, 3),
    }


def compute_dfa_alpha(signal):
    """Detrended fluctuation analysis (order-1) on 1D signal (e.g., amplitude envelope)."""
    x = np.asarray(signal, dtype=float)
    x = x - np.mean(x)
    y = np.cumsum(x)
    N = len(y)
    win_sizes = np.unique(np.logspace(np.log10(16), np.log10(N // 6), 12).astype(int))
    flucts = []
    valid_w = []
    for w in win_sizes:
        n_seg = N // w
        if n_seg < 4:
            continue
        segs = y[: n_seg * w].reshape(n_seg, w)
        t = np.arange(w, dtype=float)
        t_c = t - t.mean()
        denom = np.sum(t_c ** 2)
        seg_means = segs.mean(axis=1, keepdims=True)
        slopes = np.sum((segs - seg_means) * t_c, axis=1, keepdims=True) / denom
        trend = seg_means + slopes * t_c
        rms = np.sqrt(np.mean((segs - trend) ** 2, axis=1))
        flucts.append(np.mean(rms))
        valid_w.append(w)
    slope, _ = np.polyfit(np.log10(valid_w), np.log10(np.asarray(flucts) + 1e-12), 1)
    return float(slope)


def compute_01_chaos_K(signal, n_c=30):
    """Gottwald-Melbourne 0-1 chaos test (modified correlation coefficient K_01 in [0, 1])."""
    x = np.asarray(signal, dtype=float)
    x = (x - np.mean(x)) / (np.std(x) + 1e-12)
    N = len(x)
    n_idx = np.arange(N, dtype=float)
    c_vals = np.random.uniform(math.pi / 5.0, 4.0 * math.pi / 5.0, size=n_c)
    max_lag = min(N // 12, 120)
    lags = np.arange(1, max_lag + 1)
    k_vals = []
    for c in c_vals:
        p = np.cumsum(x * np.cos(n_idx * c))
        q = np.cumsum(x * np.sin(n_idx * c))
        M = np.empty(max_lag, dtype=float)
        for j, lag in enumerate(lags):
            dp = p[lag:] - p[:-lag]
            dq = q[lag:] - q[:-lag]
            M[j] = np.mean(dp ** 2 + dq ** 2)
        # Correlation of M(lag) with lag vector
        if np.std(M) < 1e-12:
            k_vals.append(0.0)
        else:
            r = np.corrcoef(lags, M)[0, 1]
            k_vals.append(float(np.clip(r, 0.0, 1.0)))
    return float(np.median(k_vals))


def make_pink_noise(T, alpha_exp=1.0):
    w = np.random.normal(size=T)
    fft = np.fft.rfft(w)
    freqs = np.fft.rfftfreq(T)
    scale = np.ones_like(freqs)
    scale[1:] = freqs[1:] ** (-0.5 * alpha_exp)
    y = np.fft.irfft(fft * scale, n=T)
    return (y - y.mean()) / (y.std() + 1e-12)


def run_exp_c_dfa_vs_01_chaos(T=4096, n_trials=12):
    """Test whether DFA_alpha and 0-1 Chaos K_01 diverge / flip sign on IDENTICAL trajectories."""
    regimes = [
        "1_near_periodic_low_noise",
        "2_damped_osc_pink_envelope_critical_like",
        "3_chaotic_logistic_modulated_osc",
        "4_linear_ar1_narrowband_a0.85",
        "5_linear_ar1_narrowband_a0.96",
        "6_white_noise_plus_carrier",
    ]
    out = {}
    t = np.arange(T, dtype=float)
    carrier = np.sin(2.0 * math.pi * 0.04 * t)
    for name in regimes:
        dfa_raw_list, dfa_env_list, k01_list = [], [], []
        for _ in range(n_trials):
            if name == "1_near_periodic_low_noise":
                env = 1.0 + 0.05 * np.sin(2.0 * math.pi * 0.002 * t)
                sig = env * carrier + 0.02 * np.random.normal(size=T)
            elif name == "2_damped_osc_pink_envelope_critical_like":
                pink = make_pink_noise(T, alpha_exp=1.2)
                env = np.exp(0.35 * pink)
                sig = env * carrier + 0.15 * np.random.normal(size=T)
            elif name == "3_chaotic_logistic_modulated_osc":
                z = np.empty(T)
                z[0] = np.random.uniform(0.2, 0.8)
                for i in range(1, T):
                    z[i] = 3.92 * z[i - 1] * (1.0 - z[i - 1])
                env = 0.5 + 1.0 * z
                sig = env * carrier + 0.05 * np.random.normal(size=T)
            elif name == "4_linear_ar1_narrowband_a0.85":
                env = np.zeros(T)
                e = np.random.normal(size=T)
                for i in range(1, T):
                    env[i] = 0.85 * env[i - 1] + e[i]
                env = np.abs(env)
                sig = env * carrier + 0.10 * np.random.normal(size=T)
            elif name == "5_linear_ar1_narrowband_a0.96":
                env = np.zeros(T)
                e = np.random.normal(size=T)
                for i in range(1, T):
                    env[i] = 0.96 * env[i - 1] + e[i]
                env = np.abs(env)
                sig = env * carrier + 0.10 * np.random.normal(size=T)
            else:
                env = 1.0 + 0.5 * np.abs(np.random.normal(size=T))
                sig = env * carrier + 0.80 * np.random.normal(size=T)

            # Analytic envelope via FFT Hilbert magnitude (no scipy needed)
            F = np.fft.fft(sig - sig.mean())
            H = np.zeros(T)
            H[0] = 1.0
            H[1 : T // 2] = 2.0
            if T % 2 == 0:
                H[T // 2] = 1.0
            analytic_env = np.abs(np.fft.ifft(F * H))

            dfa_env_list.append(compute_dfa_alpha(analytic_env))
            dfa_raw_list.append(compute_dfa_alpha(sig))
            # Downsample signal by 4 for 0-1 chaos carrier-envelope regime matching low-frequency electrodynamics
            k01_list.append(compute_01_chaos_K(sig[::4], n_c=24))

        out[name] = {
            "dfa_envelope_mean": round(float(np.mean(dfa_env_list)), 3),
            "dfa_envelope_std": round(float(np.std(dfa_env_list)), 3),
            "dfa_raw_mean": round(float(np.mean(dfa_raw_list)), 3),
            "k01_chaos_median_mean": round(float(np.mean(k01_list)), 3),
            "k01_chaos_std": round(float(np.std(k01_list)), 3),
        }
    return out


t0 = time.time()
B, N = 20, 500
omega_std = sample_lorentzian((B, N), loc=0.0, scale=1.0, clip=12.0)
k_fwd = np.linspace(0.0, 8.0, 40)
k_bwd = k_fwd[::-1]

# Exp A1: Overdamped Kuramoto with warm-start handoff
a1_fwd, a1_end = run_kuramoto_sweep(omega_std, k_fwd, init_state=None, inertia=0.0)
a1_bwd, _ = run_kuramoto_sweep(omega_std, k_bwd, init_state=a1_end, inertia=0.0)
a1_gap = abs(a1_bwd["R"][0] - a1_fwd["R"][-1])
assert a1_gap < 0.08, f"A1 warm-start continuity failed! fwd_end={a1_fwd['R'][-1]}, bwd_start={a1_bwd['R'][0]}"
a1_area = hysteresis_area(k_fwd, a1_fwd["R"], k_bwd, a1_bwd["R"])

# Exp A2: Inertial Kuramoto (m=2.0) with warm-start handoff
a2_fwd, a2_end = run_kuramoto_sweep(omega_std, k_fwd, init_state=None, inertia=2.0)
a2_bwd, _ = run_kuramoto_sweep(omega_std, k_bwd, init_state=a2_end, inertia=2.0)
a2_gap = abs(a2_bwd["R"][0] - a2_fwd["R"][-1])
assert a2_gap < 0.08, f"A2 warm-start continuity failed! fwd_end={a2_fwd['R'][-1]}, bwd_start={a2_bwd['R'][0]}"
a2_area = hysteresis_area(k_fwd, a2_fwd["R"], k_bwd, a2_bwd["R"])

# Exp B: NaN-free two-well vs single-well Langevin neural inertia
b_sweeps = []
for ramp_steps in [300, 600, 1500]:
    for D in [0.08, 0.20]:
        b_sweeps.append(run_langevin_inertia(n_traj=2000, ramp_steps=ramp_steps, noise_D=D, double_well=True))
        b_sweeps.append(run_langevin_inertia(n_traj=2000, ramp_steps=ramp_steps, noise_D=D, double_well=False))

# Exp C: DFA vs modified 0-1 chaos side-by-side on identical trajectories
exp_c = run_exp_c_dfa_vs_01_chaos()

elapsed = round(time.time() - t0, 2)

results = {
    "meta": {
        "backend": "PyTorch CUDA" if USE_TORCH else "NumPy CPU",
        "device": GPU_NAME,
        "elapsed_seconds": elapsed,
        "ensemble_runs": B,
        "oscillators_N": N,
        "assertions_passed": True,
    },
    "exp_a1_standard_kuramoto_warmstart": {
        "warmstart_gap_at_K8": round(a1_gap, 4),
        "hysteresis_loop_area": round(a1_area, 4),
        "r_fwd_samples": {str(a1_fwd["k"][i]): a1_fwd["R"][i] for i in [0, 5, 10, 15, 20, 25, 30, 39]},
        "r_bwd_asc_samples": {str(a1_fwd["k"][i]): a1_bwd["R"][::-1][i] for i in [0, 5, 10, 15, 20, 25, 30, 39]},
    },
    "exp_a2_inertial_kuramoto_warmstart": {
        "warmstart_gap_at_K8": round(a2_gap, 4),
        "hysteresis_loop_area": round(a2_area, 4),
        "r_fwd_samples": {str(a2_fwd["k"][i]): a2_fwd["R"][i] for i in [0, 5, 10, 15, 20, 25, 30, 39]},
        "r_bwd_asc_samples": {str(a2_fwd["k"][i]): a2_bwd["R"][::-1][i] for i in [0, 5, 10, 15, 20, 25, 30, 39]},
    },
    "exp_b_langevin_neural_inertia_nanfree": {
        "note": "Warm-start induction->emergence over c in [-0.5, 2.5]. Zero NaNs verified across all ramp rates and noise levels.",
        "sweeps": b_sweeps,
    },
    "exp_c_dfa_vs_01_chaos_divergence": {
        "note": "Tests whether amplitude-envelope DFA exponent and Gottwald-Melbourne 0-1 chaos K_01 move in opposite directions on identical trajectories (resolving M012 IV DMT vs C017 5-MeO-DMT contradiction).",
        "regimes": exp_c,
    },
}

OUT_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
print(f"ASSERTIONS_PASSED in {elapsed}s on {GPU_NAME}")
print(f"A1 std warm-start gap={a1_gap:.4f}, area={a1_area:.4f}")
print(f"A2 inertial warm-start gap={a2_gap:.4f}, area={a2_area:.4f}")
for row in b_sweeps:
    kind = "2-WELL" if row["double_well"] else "1-WELL"
    print(f"B [{kind}] steps={row['ramp_steps']:4d} D={row['noise_D']:.2f} -> ind={row['ec50_induction']:.3f}, emg={row['ec50_emergence']:.3f}, dEC50={row['delta_ec50']:.3f}")
print("Exp C (DFA_env vs K_01 chaos):")
for k, v in exp_c.items():
    print(f"  {k}: DFA_env={v['dfa_envelope_mean']:.3f}, K_01={v['k01_chaos_median_mean']:.3f}")
```
