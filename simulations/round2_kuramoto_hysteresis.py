"""Round 2 RTX GPU Numerical Benchmark: Kuramoto Hysteresis, Passive-Filter Control & Langevin Neural Inertia.

Tests three quantitative questions emerging from Round 1 (M004, C003, Proekt & Hudson 2018):
  1. Experiment A1: Standard 500-oscillator Lorentzian Kuramoto (forward & backward K sweeps).
  2. Experiment A2: Inertial 500-oscillator Kuramoto (tests genuine first-order hysteresis loop).
  3. Experiment A3: Bimodal 11 Hz / 13 Hz heterogeneous coupling (C003 propofol vs dexmedetomidine proxy).
  4. Experiment A4: Passive linear AR(1) narrowband-filter surrogate (tests fake critical slowing AC1/variance).
  5. Experiment B: Stochastic two-well Langevin neural inertia vs single-well ramp-rate/PK-lag control.

Uses PyTorch CUDA if available, otherwise falls back cleanly to NumPy.
Writes summary JSON to simulations/round2_gpu_results.json.
"""

import json
import math
import pathlib
import time

OUT_PATH = pathlib.Path(r"c:\Users\zatam\Downloads\Imeconcstudy\simulations\round2_gpu_results.json")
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

import numpy as np
np.random.seed(42)


def sample_lorentzian(shape, loc=0.0, scale=1.0, clip=10.0):
    u = np.random.uniform(0.01, 0.99, size=shape)
    vals = loc + scale * np.tan(math.pi * (u - 0.5))
    return np.clip(vals, loc - clip, loc + clip)


def fit_hill_ec50(c_vals, p_awake):
    """Estimate EC50 (50% crossing via linear interp) and approximate Hill slope."""
    c_vals = np.asarray(c_vals, dtype=float)
    p_awake = np.asarray(p_awake, dtype=float)
    # Find crossing closest to 0.5
    diffs = p_awake - 0.5
    sign_changes = np.where(np.diff(np.sign(diffs)) != 0)[0]
    if len(sign_changes) == 0:
        return float("nan"), float("nan")
    i = int(sign_changes[0])
    p0, p1 = p_awake[i], p_awake[i + 1]
    c0, c1 = c_vals[i], c_vals[i + 1]
    ec50 = c0 + (0.5 - p0) * (c1 - c0) / (p1 - p0 + 1e-12)
    # Slope magnitude at EC50: for Hill p = 1/(1+(c/EC50)^n), |dp/dc| = n / (4*EC50)
    dp_dc = abs(p1 - p0) / (abs(c1 - c0) + 1e-12)
    hill_est = 4.0 * ec50 * dp_dc
    return float(ec50), float(hill_est)


def run_kuramoto_gpu(omega_np, k_schedule, dt=0.02, steps_per_k=250, burn_steps=100, sigma=0.25, inertia=0.0, bimodal_split=False, k_inter_ratio=0.15):
    """Batched Kuramoto ensemble on RTX GPU (exact mean-field O(N) reduction)."""
    B, N = omega_np.shape
    omega = torch.tensor(omega_np, dtype=torch.float32, device=DEVICE)
    theta = torch.rand((B, N), dtype=torch.float32, device=DEVICE) * (2.0 * math.pi)
    vel = torch.zeros((B, N), dtype=torch.float32, device=DEVICE)
    sqrt_dt = math.sqrt(dt)

    r_means = []
    r_ac1s = []
    r_vars = []
    r_g1_list = []
    r_g2_list = []
    half = N // 2

    for K in k_schedule:
        K_f = float(K)
        r_trace = []
        r1_trace = []
        r2_trace = []
        for s in range(steps_per_k):
            if not bimodal_split:
                c = torch.cos(theta).mean(dim=1, keepdim=True)
                sn = torch.sin(theta).mean(dim=1, keepdim=True)
                coupling = K_f * (sn * torch.cos(theta) - c * torch.sin(theta))
                R_now = torch.sqrt(c.squeeze(1) ** 2 + sn.squeeze(1) ** 2)
            else:
                t1, t2 = theta[:, :half], theta[:, half:]
                c1, s1 = torch.cos(t1).mean(dim=1, keepdim=True), torch.sin(t1).mean(dim=1, keepdim=True)
                c2, s2 = torch.cos(t2).mean(dim=1, keepdim=True), torch.sin(t2).mean(dim=1, keepdim=True)
                g_in = K_f
                g_cross = K_f * k_inter_ratio
                coup1 = g_in * (s1 * torch.cos(t1) - c1 * torch.sin(t1)) + g_cross * (s2 * torch.cos(t1) - c2 * torch.sin(t1))
                coup2 = g_in * (s2 * torch.cos(t2) - c2 * torch.sin(t2)) + g_cross * (s1 * torch.cos(t2) - c1 * torch.sin(t2))
                coupling = torch.cat([coup1, coup2], dim=1)
                c_all = 0.5 * (c1 + c2)
                s_all = 0.5 * (s1 + s2)
                R_now = torch.sqrt(c_all.squeeze(1) ** 2 + s_all.squeeze(1) ** 2)
                if s >= burn_steps:
                    r1_trace.append(torch.sqrt(c1.squeeze(1) ** 2 + s1.squeeze(1) ** 2))
                    r2_trace.append(torch.sqrt(c2.squeeze(1) ** 2 + s2.squeeze(1) ** 2))

            noise = sigma * sqrt_dt * torch.randn_like(theta)
            if inertia <= 0.0:
                theta = theta + (omega + coupling) * dt + noise
            else:
                # m * d2theta/dt2 + dtheta/dt = omega + coupling + noise
                acc = (omega + coupling - vel) / inertia
                vel = vel + acc * dt + noise / inertia
                theta = theta + vel * dt

            if s >= burn_steps:
                r_trace.append(R_now)

        R_mat = torch.stack(r_trace, dim=1)  # (B, T)
        r_means.append(float(R_mat.mean().item()))
        # Fluctuation variance and lag-1 autocorrelation across ensemble
        R_centered = R_mat - R_mat.mean(dim=1, keepdim=True)
        var = (R_centered ** 2).mean(dim=1)
        cov1 = (R_centered[:, :-1] * R_centered[:, 1:]).mean(dim=1)
        ac1 = cov1 / (var + 1e-8)
        r_vars.append(float(var.mean().item()))
        r_ac1s.append(float(ac1.mean().item()))
        if bimodal_split:
            r_g1_list.append(float(torch.stack(r1_trace, dim=1).mean().item()))
            r_g2_list.append(float(torch.stack(r2_trace, dim=1).mean().item()))

    out = {"k": [round(float(x), 4) for x in k_schedule], "R": [round(x, 4) for x in r_means], "R_var": [round(x, 6) for x in r_vars], "R_ac1": [round(x, 4) for x in r_ac1s]}
    if bimodal_split:
        out["R_group_11Hz"] = [round(x, 4) for x in r_g1_list]
        out["R_group_13Hz"] = [round(x, 4) for x in r_g2_list]
    return out


def run_kuramoto_numpy(omega_np, k_schedule, dt=0.02, steps_per_k=250, burn_steps=100, sigma=0.25, inertia=0.0, bimodal_split=False, k_inter_ratio=0.15):
    B, N = omega_np.shape
    theta = np.random.uniform(0, 2.0 * math.pi, size=(B, N))
    vel = np.zeros((B, N))
    sqrt_dt = math.sqrt(dt)
    half = N // 2
    r_means, r_ac1s, r_vars, r_g1_list, r_g2_list = [], [], [], [], []
    for K in k_schedule:
        K_f = float(K)
        r_trace, r1_trace, r2_trace = [], [], []
        for s in range(steps_per_k):
            if not bimodal_split:
                c = np.cos(theta).mean(axis=1, keepdims=True)
                sn = np.sin(theta).mean(axis=1, keepdims=True)
                coupling = K_f * (sn * np.cos(theta) - c * np.sin(theta))
                R_now = np.sqrt(c[:, 0] ** 2 + sn[:, 0] ** 2)
            else:
                t1, t2 = theta[:, :half], theta[:, half:]
                c1, s1 = np.cos(t1).mean(axis=1, keepdims=True), np.sin(t1).mean(axis=1, keepdims=True)
                c2, s2 = np.cos(t2).mean(axis=1, keepdims=True), np.sin(t2).mean(axis=1, keepdims=True)
                g_in, g_cross = K_f, K_f * k_inter_ratio
                coup1 = g_in * (s1 * np.cos(t1) - c1 * np.sin(t1)) + g_cross * (s2 * np.cos(t1) - c2 * np.sin(t1))
                coup2 = g_in * (s2 * np.cos(t2) - c2 * np.sin(t2)) + g_cross * (s1 * np.cos(t2) - c1 * np.sin(t2))
                coupling = np.concatenate([coup1, coup2], axis=1)
                R_now = np.sqrt((0.5 * (c1 + c2))[:, 0] ** 2 + (0.5 * (s1 + s2))[:, 0] ** 2)
                if s >= burn_steps:
                    r1_trace.append(np.sqrt(c1[:, 0] ** 2 + s1[:, 0] ** 2))
                    r2_trace.append(np.sqrt(c2[:, 0] ** 2 + s2[:, 0] ** 2))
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
        if bimodal_split:
            r_g1_list.append(float(np.stack(r1_trace, axis=1).mean()))
            r_g2_list.append(float(np.stack(r2_trace, axis=1).mean()))
    out = {"k": [round(float(x), 4) for x in k_schedule], "R": [round(x, 4) for x in r_means], "R_var": [round(x, 6) for x in r_vars], "R_ac1": [round(x, 4) for x in r_ac1s]}
    if bimodal_split:
        out["R_group_11Hz"] = [round(x, 4) for x in r_g1_list]
        out["R_group_13Hz"] = [round(x, 4) for x in r_g2_list]
    return out


run_kuramoto = run_kuramoto_gpu if USE_TORCH else run_kuramoto_numpy


def run_langevin_inertia(n_traj=2000, ramp_steps=400, dt=0.05, noise_D=0.18, double_well=True):
    """Forward (induction c: 0->2.5) and backward (emergence c: 2.5->0) Langevin sweep."""
    c_fwd = np.linspace(0.0, 2.5, ramp_steps)
    c_bwd = c_fwd[::-1]
    if USE_TORCH:
        x = torch.full((n_traj,), 1.0, dtype=torch.float32, device=DEVICE)
        sqrt_2Ddt = math.sqrt(2.0 * noise_D * dt)
        p_fwd = []
        for c in c_fwd:
            if double_well:
                # U(x) = 0.25*x^4 - 0.5*x^2 + 0.6*(c - 1.0)*x  (tilt drives x from +1 awake -> -1 anesth)
                drift = -(x ** 3 - x + 0.6 * (float(c) - 1.0))
            else:
                # Pure linear single-well control U(x) = 0.5*(x - (1.0 - 0.8*c))^2 (no bistable barrier)
                drift = -(x - (1.0 - 0.8 * float(c)))
            x = x + drift * dt + sqrt_2Ddt * torch.randn_like(x)
            p_fwd.append(float((x > 0.0).float().mean().item()))
        p_bwd = []
        for c in c_bwd:
            if double_well:
                drift = -(x ** 3 - x + 0.6 * (float(c) - 1.0))
            else:
                drift = -(x - (1.0 - 0.8 * float(c)))
            x = x + drift * dt + sqrt_2Ddt * torch.randn_like(x)
            p_bwd.append(float((x > 0.0).float().mean().item()))
    else:
        x = np.full(n_traj, 1.0)
        sqrt_2Ddt = math.sqrt(2.0 * noise_D * dt)
        p_fwd = []
        for c in c_fwd:
            drift = -(x ** 3 - x + 0.6 * (c - 1.0)) if double_well else -(x - (1.0 - 0.8 * c))
            x = x + drift * dt + sqrt_2Ddt * np.random.normal(size=n_traj)
            p_fwd.append(float((x > 0.0).mean()))
        p_bwd = []
        for c in c_bwd:
            drift = -(x ** 3 - x + 0.6 * (c - 1.0)) if double_well else -(x - (1.0 - 0.8 * c))
            x = x + drift * dt + sqrt_2Ddt * np.random.normal(size=n_traj)
            p_bwd.append(float((x > 0.0).mean()))

    ec50_ind, hill_ind = fit_hill_ec50(c_fwd, p_fwd)
    ec50_emg, hill_emg = fit_hill_ec50(c_bwd[::-1], p_bwd[::-1])
    return {
        "n_traj": n_traj,
        "ramp_steps": ramp_steps,
        "noise_D": noise_D,
        "double_well": double_well,
        "ec50_induction": round(ec50_ind, 4),
        "ec50_emergence": round(ec50_emg, 4),
        "delta_ec50": round(ec50_ind - ec50_emg, 4) if (not math.isnan(ec50_ind) and not math.isnan(ec50_emg)) else None,
        "hill_induction": round(hill_ind, 3),
        "hill_emergence": round(hill_emg, 3),
    }


def run_passive_ar1_control(n_runs=200, T=1500):
    """Linear AR(1) narrowband-filter surrogate with zero nonlinearity/phase transition."""
    alphas = np.linspace(0.10, 0.96, 12)
    rows = []
    for a in alphas:
        x = np.zeros((n_runs, T))
        eps = np.random.normal(size=(n_runs, T))
        for t in range(1, T):
            x[:, t] = a * x[:, t - 1] + eps[:, t]
        seg = x[:, 500:]
        seg = seg - seg.mean(axis=1, keepdims=True)
        var = (seg ** 2).mean(axis=1)
        ac1 = (seg[:, :-1] * seg[:, 1:]).mean(axis=1) / (var + 1e-8)
        rows.append({
            "ar1_pole_a": round(float(a), 3),
            "measured_var": round(float(var.mean()), 3),
            "theoretical_var": round(float(1.0 / (1.0 - a ** 2)), 3),
            "measured_ac1": round(float(ac1.mean()), 4),
        })
    return rows


def hysteresis_area(fwd_k, fwd_r, bwd_k, bwd_r):
    # Align bwd to ascending k order
    bwd_r_asc = np.asarray(bwd_r)[::-1]
    fwd_r_arr = np.asarray(fwd_r)
    return float(np.trapezoid(np.abs(bwd_r_asc - fwd_r_arr), fwd_k) if hasattr(np, "trapezoid") else np.trapz(np.abs(bwd_r_asc - fwd_r_arr), fwd_k))


t0 = time.time()
B, N = 20, 500
# Frequencies in rad/s relative to rotating frame (median 0 => carrier 10 Hz); gamma=1.0 rad/s
omega_std = sample_lorentzian((B, N), loc=0.0, scale=1.0, clip=12.0)
k_fwd = np.linspace(0.0, 8.0, 40)
k_bwd = k_fwd[::-1]

# Experiment A1: Standard first-order (overdamped) Lorentzian Kuramoto
a1_fwd = run_kuramoto(omega_std, k_fwd, inertia=0.0)
a1_bwd = run_kuramoto(omega_std, k_bwd, inertia=0.0)
a1_area = hysteresis_area(k_fwd, a1_fwd["R"], k_bwd, a1_bwd["R"])

# Experiment A2: Inertial Kuramoto (m=2.0) — tests genuine first-order explosive hysteresis
a2_fwd = run_kuramoto(omega_std, k_fwd, inertia=2.0)
a2_bwd = run_kuramoto(omega_std, k_bwd, inertia=2.0)
a2_area = hysteresis_area(k_fwd, a2_fwd["R"], k_bwd, a2_bwd["R"])

# Experiment A3: Bimodal 11 Hz vs 13 Hz (delta_f = 2 Hz => delta_omega = 4*pi rad/s, scaled down to 4.0 rad/s so coupling sweep spans split->locked)
omega_bi = np.concatenate([
    sample_lorentzian((B, N // 2), loc=-2.0, scale=0.6, clip=8.0),
    sample_lorentzian((B, N // 2), loc=+2.0, scale=0.6, clip=8.0),
], axis=1)
a3_weak = run_kuramoto(omega_bi, k_fwd, inertia=0.0, bimodal_split=True, k_inter_ratio=0.15)
a3_strong = run_kuramoto(omega_bi, k_fwd, inertia=0.0, bimodal_split=True, k_inter_ratio=0.80)

# Experiment A4: Passive linear AR(1) narrowband-filter control
a4_ar1 = run_passive_ar1_control()

# Experiment B: Stochastic two-well Langevin neural inertia vs single-well PK-lag control
b_sweeps = []
for ramp_steps in [150, 400, 1200]:
    for D in [0.08, 0.20]:
        b_sweeps.append(run_langevin_inertia(n_traj=2000, ramp_steps=ramp_steps, noise_D=D, double_well=True))
        b_sweeps.append(run_langevin_inertia(n_traj=2000, ramp_steps=ramp_steps, noise_D=D, double_well=False))

elapsed = round(time.time() - t0, 2)

# Concise diagnostic summary
a1_peak_ac1_idx = int(np.argmax(a1_fwd["R_ac1"]))
a2_peak_ac1_idx = int(np.argmax(a2_fwd["R_ac1"]))

results = {
    "meta": {
        "backend": "PyTorch CUDA" if USE_TORCH else "NumPy CPU",
        "device": GPU_NAME,
        "elapsed_seconds": elapsed,
        "ensemble_runs": B,
        "oscillators_N": N,
    },
    "exp_a1_standard_kuramoto": {
        "note": "Overdamped 500-oscillator Lorentzian Kuramoto (gamma=1.0, theoretical K_c=2.0). Tests whether M004 baseline exhibits continuous 2nd-order transition or hysteresis.",
        "hysteresis_loop_area": round(a1_area, 4),
        "peak_ac1_at_K": a1_fwd["k"][a1_peak_ac1_idx],
        "peak_ac1": a1_fwd["R_ac1"][a1_peak_ac1_idx],
        "peak_var": max(a1_fwd["R_var"]),
        "r_fwd_samples": {str(a1_fwd["k"][i]): a1_fwd["R"][i] for i in [0, 5, 10, 15, 20, 30, 39]},
        "r_bwd_asc_samples": {str(a1_fwd["k"][i]): a1_bwd["R"][::-1][i] for i in [0, 5, 10, 15, 20, 30, 39]},
    },
    "exp_a2_inertial_kuramoto": {
        "note": "Second-order inertial Kuramoto (m=2.0). Tests genuine first-order bistable hysteresis loop.",
        "hysteresis_loop_area": round(a2_area, 4),
        "peak_ac1_at_K": a2_fwd["k"][a2_peak_ac1_idx],
        "peak_ac1": a2_fwd["R_ac1"][a2_peak_ac1_idx],
        "peak_var": max(a2_fwd["R_var"]),
        "r_fwd_samples": {str(a2_fwd["k"][i]): a2_fwd["R"][i] for i in [0, 5, 10, 15, 20, 30, 39]},
        "r_bwd_asc_samples": {str(a2_fwd["k"][i]): a2_bwd["R"][::-1][i] for i in [0, 5, 10, 15, 20, 30, 39]},
    },
    "exp_a3_bimodal_c003_proxy": {
        "note": "Two-cluster Lorentzian population (delta_omega=4.0, proxy for C003 propofol 11 Hz alpha vs dexmedetomidine 13 Hz spindle divergence).",
        "weak_intercluster_ratio_0.15": {
            "R_global_at_K4": a3_weak["R"][19],
            "R_11Hz_at_K4": a3_weak["R_group_11Hz"][19],
            "R_13Hz_at_K4": a3_weak["R_group_13Hz"][19],
            "R_global_at_K8": a3_weak["R"][39],
            "R_11Hz_at_K8": a3_weak["R_group_11Hz"][39],
            "R_13Hz_at_K8": a3_weak["R_group_13Hz"][39],
        },
        "strong_intercluster_ratio_0.80": {
            "R_global_at_K4": a3_strong["R"][19],
            "R_11Hz_at_K4": a3_strong["R_group_11Hz"][19],
            "R_13Hz_at_K4": a3_strong["R_group_13Hz"][19],
            "R_global_at_K8": a3_strong["R"][39],
            "R_11Hz_at_K8": a3_strong["R_group_11Hz"][39],
            "R_13Hz_at_K8": a3_strong["R_group_13Hz"][39],
        },
    },
    "exp_a4_passive_ar1_control": {
        "note": "Purely linear AR(1) filter with NO nonlinearity or bifurcation. Demonstrates that AC1 and variance rise smoothly toward 1 and infinity solely from spectral bandwidth narrowing.",
        "rows": a4_ar1,
    },
    "exp_b_langevin_neural_inertia": {
        "note": "2000-trajectory stochastic two-well bistable potential vs linear single-well (no barrier) ramp-rate/PK-lag control.",
        "sweeps": b_sweeps,
    },
}

OUT_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
print(f"DONE in {elapsed}s on {GPU_NAME}")
print(f"A1 std Kuramoto hysteresis area: {a1_area:.4f} (peak AC1={a1_fwd['R_ac1'][a1_peak_ac1_idx]:.4f} at K={a1_fwd['k'][a1_peak_ac1_idx]})")
print(f"A2 inertial Kuramoto hysteresis area: {a2_area:.4f} (peak AC1={a2_fwd['R_ac1'][a2_peak_ac1_idx]:.4f} at K={a2_fwd['k'][a2_peak_ac1_idx]})")
print(f"A4 passive AR(1) AC1 range: {a4_ar1[0]['measured_ac1']} -> {a4_ar1[-1]['measured_ac1']}, var: {a4_ar1[0]['measured_var']} -> {a4_ar1[-1]['measured_var']}")
for row in b_sweeps:
    kind = "2-WELL" if row["double_well"] else "1-WELL"
    print(f"B [{kind}] steps={row['ramp_steps']:4d} D={row['noise_D']:.2f} -> ind={row['ec50_induction']:.3f}, emg={row['ec50_emergence']:.3f}, dEC50={row['delta_ec50']}")
