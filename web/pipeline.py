import csv
import io
import json
import math
from typing import Any

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    roc_auc_score,
    silhouette_score,
)
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

try:
    from xgboost import XGBClassifier

    HAS_XGBOOST = True
except Exception:
    HAS_XGBOOST = False


def _clean_float(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
        if math.isnan(f) or math.isinf(f):
            return default
        return f
    except Exception:
        return default


def _detect_separator(sample_text: str) -> str:
    first_lines = "\n".join(sample_text.splitlines()[:10])
    try:
        dialect = csv.Sniffer().sniff(first_lines, delimiters=",;\t|")
        return dialect.delimiter
    except Exception:
        comma_c = first_lines.count(",")
        semi_c = first_lines.count(";")
        return ";" if semi_c > comma_c else ","


def _normalize_binary_target(series: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series):
        num = pd.to_numeric(series, errors="coerce")
        uniq = set(num.dropna().unique().tolist())
        if uniq.issubset({0, 1, 0.0, 1.0}):
            return num
        # Handle 1/2 style encodings if encountered
        if uniq == {1, 2} or uniq == {1.0, 2.0}:
            return (num == 2).astype(float)
        return (num > 0).astype(float)
    s = series.astype(str).str.strip().str.lower()
    pos_tokens = {"1", "true", "sim", "yes", "sepse", "sepsis", "positive", "positivo", "dead", "obito"}
    neg_tokens = {"0", "false", "nao", "não", "no", "negative", "negativo", "alive", "vivo"}
    out = pd.Series(np.nan, index=series.index, dtype=float)
    out[s.isin(pos_tokens)] = 1.0
    out[s.isin(neg_tokens)] = 0.0
    return out


def _best_f1_threshold(y_true: np.ndarray, scores: np.ndarray) -> float:
    if len(y_true) == 0 or y_true.sum() == 0:
        return 0.5
    order = np.argsort(-scores, kind="mergesort")
    y_sorted = y_true[order]
    s_sorted = scores[order]
    tp = np.cumsum(y_sorted)
    fp = np.cumsum(1 - y_sorted)
    total_pos = float(y_true.sum())
    # Keep last index for each distinct score
    distinct = np.r_[np.where(np.diff(s_sorted) != 0)[0], len(s_sorted) - 1]
    tp_d = tp[distinct]
    fp_d = fp[distinct]
    s_d = s_sorted[distinct]
    denom = 2.0 * tp_d + fp_d + (total_pos - tp_d)
    f1 = np.where(denom > 0, (2.0 * tp_d) / denom, 0.0)
    best_f1 = np.max(f1)
    # Tie-breaker: highest threshold achieving best F1 (same as protocol)
    best_idxs = np.where(np.isclose(f1, best_f1))[0]
    chosen_idx = int(best_idxs[0])
    return float(s_d[chosen_idx])


def _eval_binary(y_true: np.ndarray, scores: np.ndarray, threshold: float) -> dict[str, Any]:
    preds = (scores >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, preds, labels=[0, 1]).ravel()
    precision = float(tp / (tp + fp)) if (tp + fp) > 0 else 0.0
    recall = float(tp / (tp + fn)) if (tp + fn) > 0 else 0.0
    specificity = float(tn / (tn + fp)) if (tn + fp) > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    try:
        auroc = float(roc_auc_score(y_true, scores)) if len(np.unique(y_true)) > 1 else 0.5
    except Exception:
        auroc = 0.5
    try:
        ap = float(average_precision_score(y_true, scores)) if y_true.sum() > 0 else 0.0
    except Exception:
        ap = 0.0
    return {
        "threshold": round(_clean_float(threshold), 4),
        "precision": round(_clean_float(precision * 100), 2),
        "recall": round(_clean_float(recall * 100), 2),
        "specificity": round(_clean_float(specificity * 100), 2),
        "f1": round(_clean_float(f1), 4),
        "auroc": round(_clean_float(auroc), 4),
        "ap": round(_clean_float(ap), 4),
        "tp": int(tp),
        "fp": int(fp),
        "fn": int(fn),
        "tn": int(tn),
    }


def _compute_audit(
    df: pd.DataFrame,
    feature_cols: list[str],
    id_col: str | None,
    target_series: pd.Series | None,
) -> dict[str, Any]:
    n_rows = int(len(df))
    if id_col and id_col in df.columns:
        n_patients = int(df[id_col].nunique(dropna=True))
    else:
        n_patients = n_rows

    cov_list = []
    for col in feature_cols:
        valid = int(df[col].notna().sum())
        pct = (valid / n_rows * 100.0) if n_rows > 0 else 0.0
        cov_list.append({"variable": col, "coverage_pct": round(_clean_float(pct), 1), "non_null": valid})

    cov_list.sort(key=lambda x: (-x["coverage_pct"], x["variable"]))

    pos_rows = 0
    pos_patients = 0
    prevalence_pct = 0.0
    if target_series is not None:
        valid_t = target_series.dropna()
        pos_rows = int((valid_t == 1).sum())
        prevalence_pct = round(_clean_float((pos_rows / len(valid_t) * 100.0) if len(valid_t) else 0.0), 2)
        if id_col and id_col in df.columns:
            tmp = pd.DataFrame({"id": df[id_col], "t": target_series}).dropna()
            pos_patients = int((tmp.groupby("id")["t"].max() == 1).sum())
        else:
            pos_patients = pos_rows

    return {
        "enabled": True,
        "n_rows": n_rows,
        "n_patients": n_patients,
        "n_features": len(feature_cols),
        "positive_rows": pos_rows,
        "positive_patients": pos_patients,
        "prevalence_pct": prevalence_pct,
        "coverage": cov_list[:14],
        "all_coverage": cov_list,
    }


def _compute_profiles(
    df: pd.DataFrame,
    feature_cols: list[str],
    id_col: str | None,
    time_col: str | None,
    target_series: pd.Series | None,
) -> dict[str, Any]:
    usable = [c for c in feature_cols if df[c].notna().sum() >= max(10, int(0.05 * len(df)))]
    if len(usable) < 2:
        return {
            "enabled": False,
            "reason": "São necessárias pelo menos 2 variáveis numéricas com cobertura mínima de 5% para PCA e K-means.",
        }

    # Build patient-level summary (first 24h median if time_col + id_col exist)
    work = df[usable].copy()
    work["_row_id"] = df[id_col].astype(str) if (id_col and id_col in df.columns) else df.index.astype(str)
    if target_series is not None:
        work["_target"] = target_series
    if time_col and time_col in df.columns and id_col and id_col in df.columns:
        t_num = pd.to_numeric(df[time_col], errors="coerce")
        min_t = t_num.groupby(work["_row_id"]).transform("min")
        mask_24h = (t_num - min_t) <= 24
        sub = work[mask_24h] if mask_24h.sum() >= 20 else work
        grouped = sub.groupby("_row_id", sort=False)
        pat_df = grouped[usable].median()
        if target_series is not None:
            pat_target = grouped["_target"].max().reindex(pat_df.index)
        else:
            pat_target = None
    elif id_col and id_col in df.columns:
        grouped = work.groupby("_row_id", sort=False)
        pat_df = grouped[usable].median()
        pat_target = grouped["_target"].max().reindex(pat_df.index) if target_series is not None else None
    else:
        pat_df = work[usable].copy()
        pat_df.index = work["_row_id"]
        pat_target = work["_target"] if target_series is not None else None

    # Select up to 16 variables with best patient-level coverage
    pat_cov = pat_df.notna().mean().sort_values(ascending=False)
    sel_cols = pat_cov[pat_cov >= 0.30].index.tolist()[:16]
    if len(sel_cols) < 2:
        sel_cols = pat_cov.index.tolist()[: min(16, len(pat_cov))]

    X_raw = pat_df[sel_cols].copy()
    if len(X_raw) < 12:
        return {"enabled": False, "reason": "Número insuficiente de registros para agrupamento."}

    medians = X_raw.median().fillna(0.0)
    X_imp = X_raw.fillna(medians)
    # Drop zero-variance columns
    stds = X_imp.std()
    sel_cols = [c for c in sel_cols if stds[c] > 1e-9]
    if len(sel_cols) < 2:
        return {"enabled": False, "reason": "Variáveis selecionadas têm variância nula após imputação."}
    X_imp = X_imp[sel_cols]

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X_imp.values)

    pca_full = PCA(random_state=42)
    pcs = pca_full.fit_transform(X_scaled)
    cum_var = np.cumsum(pca_full.explained_variance_ratio_)
    n_comp = int(np.searchsorted(cum_var, 0.80) + 1)
    n_comp = max(2, min(n_comp, pcs.shape[1]))
    explained_pct = round(_clean_float(cum_var[n_comp - 1] * 100.0), 2)

    km = KMeans(n_clusters=2, random_state=42, n_init=10)
    labels = km.fit_predict(pcs[:, :n_comp])

    # Order cluster 1 as higher target rate (or larger size if no target)
    if pat_target is not None and pat_target.notna().sum() > 0:
        r0 = _clean_float(pat_target[labels == 0].mean())
        r1 = _clean_float(pat_target[labels == 1].mean())
        if r0 > r1:
            labels = 1 - labels

    sample_idx = np.arange(len(labels))
    if len(labels) > 1500:
        rng = np.random.default_rng(42)
        sample_idx = rng.choice(len(labels), size=1500, replace=False)
    sil = _clean_float(silhouette_score(pcs[sample_idx, :n_comp], labels[sample_idx]))

    # Scatter points sample (max 160 points)
    rng = np.random.default_rng(42)
    scatter_n = min(160, len(labels))
    sc_idx = rng.choice(len(labels), size=scatter_n, replace=False)
    points = [
        {
            "pc1": round(_clean_float(pcs[i, 0]), 3),
            "pc2": round(_clean_float(pcs[i, 1]), 3),
            "cluster": int(labels[i]),
        }
        for i in sc_idx
    ]
    centroids = []
    for cl in [0, 1]:
        mask = labels == cl
        centroids.append(
            {
                "cluster": cl,
                "pc1": round(_clean_float(pcs[mask, 0].mean()), 3),
                "pc2": round(_clean_float(pcs[mask, 1].mean()), 3),
            }
        )

    # Describe top 3 differentiating variables
    top_vars = sel_cols[:4]
    cluster_summaries = []
    for cl in [0, 1]:
        mask = labels == cl
        count = int(mask.sum())
        pos_cnt = int((pat_target[mask] == 1).sum()) if pat_target is not None else 0
        rate = round(_clean_float((pos_cnt / count * 100.0) if (count > 0 and pat_target is not None) else 0.0), 2)
        meds = {v: round(_clean_float(X_raw.loc[mask, v].median()), 2) for v in top_vars}
        cluster_summaries.append(
            {
                "cluster": cl,
                "name": f"Perfil {cl + 1}",
                "count": count,
                "positive_count": pos_cnt,
                "positive_rate_pct": rate,
                "medians": meds,
            }
        )

    return {
        "enabled": True,
        "n_patients": int(len(X_raw)),
        "n_variables": len(sel_cols),
        "n_components": n_comp,
        "explained_variance_pct": explained_pct,
        "silhouette": round(sil, 3),
        "has_target": pat_target is not None,
        "clusters": cluster_summaries,
        "points": points,
        "centroids": centroids,
    }


def _compute_rules(
    df: pd.DataFrame,
    feature_cols: list[str],
    id_col: str | None,
    time_col: str | None,
    target_series: pd.Series | None,
) -> dict[str, Any]:
    if target_series is None or target_series.dropna().nunique() < 2:
        return {
            "enabled": False,
            "reason": "Regras de associação exigem uma coluna de desfecho binária (0/1) com exemplos positivos e negativos.",
        }

    # Aggregate to patient/record level (first 24h if hourly)
    work = df[feature_cols].copy()
    work["_id"] = df[id_col].astype(str) if (id_col and id_col in df.columns) else df.index.astype(str)
    work["_target"] = target_series

    if time_col and time_col in df.columns and id_col and id_col in df.columns:
        t_num = pd.to_numeric(df[time_col], errors="coerce")
        min_t = t_num.groupby(work["_id"]).transform("min")
        sub = work[(t_num - min_t) <= 24]
        if len(sub) < 20:
            sub = work
        grp = sub.groupby("_id", sort=False)
        pat_med = grp[feature_cols].median()
        pat_y = grp["_target"].max().reindex(pat_med.index)
    elif id_col and id_col in df.columns:
        grp = work.groupby("_id", sort=False)
        pat_med = grp[feature_cols].median()
        pat_y = grp["_target"].max().reindex(pat_med.index)
    else:
        pat_med = work[feature_cols].copy()
        pat_y = work["_target"].copy()

    valid_mask = pat_y.notna()
    pat_med = pat_med[valid_mask]
    pat_y = pat_y[valid_mask].astype(int)
    if len(pat_y) < 30 or pat_y.sum() < 5:
        return {"enabled": False, "reason": "Poucos registros positivos para minerar regras confiáveis."}

    # 70/30 discovery/confirmation split
    idx = np.arange(len(pat_y))
    rng = np.random.default_rng(42)
    perm = rng.permutation(idx)
    split_at = int(0.7 * len(perm))
    disc_idx, conf_idx = perm[:split_at], perm[split_at:]

    disc_X, disc_y = pat_med.iloc[disc_idx], pat_y.iloc[disc_idx].values
    conf_X, conf_y = pat_med.iloc[conf_idx], pat_y.iloc[conf_idx].values

    base_disc = float(disc_y.mean())
    base_conf = float(conf_y.mean())
    if base_disc <= 0 or base_conf <= 0:
        return {"enabled": False, "reason": "Sem positivos suficientes na divisão de descoberta/confirmação."}

    # Build binary item dictionary on discovery (and apply frozen thresholds to confirmation)
    disc_items: dict[str, np.ndarray] = {}
    conf_items: dict[str, np.ndarray] = {}
    item_types: dict[str, str] = {}

    for col in feature_cols[:24]:
        cov = float(disc_X[col].notna().mean())
        if 0.05 <= cov <= 0.92:
            name = f"{col} medido"
            disc_items[name] = disc_X[col].notna().values
            conf_items[name] = conf_X[col].notna().values
            item_types[name] = "Presença de exame"
        nunq = disc_X[col].nunique(dropna=True)
        if cov >= 0.15 and nunq >= 4:
            q_low = float(disc_X[col].quantile(0.33))
            q_high = float(disc_X[col].quantile(0.67))
            if q_low < q_high:
                n_low = f"{col} baixo (≤{q_low:.1f})"
                n_high = f"{col} alto (≥{q_high:.1f})"
                disc_items[n_low] = (disc_X[col] <= q_low).fillna(False).values
                conf_items[n_low] = (conf_X[col] <= q_low).fillna(False).values
                item_types[n_low] = "Valor fisiológico"
                disc_items[n_high] = (disc_X[col] >= q_high).fillna(False).values
                conf_items[n_high] = (conf_X[col] >= q_high).fillna(False).values
                item_types[n_high] = "Valor fisiológico"
        elif cov >= 0.15 and 2 <= nunq <= 3:
            vals = sorted(disc_X[col].dropna().unique().tolist())
            for v in vals[:2]:
                n_eq = f"{col} = {v:g}" if isinstance(v, (int, float)) else f"{col} = {v}"
                disc_items[n_eq] = (disc_X[col] == v).fillna(False).values
                conf_items[n_eq] = (conf_X[col] == v).fillna(False).values
                item_types[n_eq] = "Valor clínico"

    # Keep items with >= 2.5% support in discovery (max 32 items to stay fast in Pyodide)
    min_sup = max(8, int(0.025 * len(disc_y)))
    kept = [k for k, v in disc_items.items() if int(v.sum()) >= min_sup]
    kept = kept[:32]

    min_lift = 1.15 if base_disc < 0.5 else 1.04
    candidates = []
    # Single-item rules + 2-item combinations
    for i, a in enumerate(kept):
        ma = disc_items[a]
        tot_a = int(ma.sum())
        hits_a = int(disc_y[ma].sum())
        if tot_a >= min_sup and hits_a >= 3:
            conf_a = hits_a / tot_a
            lift_a = conf_a / base_disc
            if lift_a >= min_lift:
                candidates.append(((a,), item_types[a], lift_a))
        for b in kept[i + 1 :]:
            if a.split(" ")[0] == b.split(" ")[0]:
                continue
            mb = ma & disc_items[b]
            tot = int(mb.sum())
            if tot < min_sup:
                continue
            hits = int(disc_y[mb].sum())
            if hits < 3:
                continue
            conf_ab = hits / tot
            lift_ab = conf_ab / base_disc
            if lift_ab >= min_lift:
                rtype = "Presença de exame" if (item_types[a] == "Presença de exame" and item_types[b] == "Presença de exame") else "Valor / combinado"
                candidates.append(((a, b), rtype, lift_ab))

    candidates.sort(key=lambda x: -x[2])
    frozen = candidates[:10]

    rules_out = []
    seen_labels = set()
    for items_tuple, rtype, _ in frozen:
        mask_c = np.ones(len(conf_y), dtype=bool)
        for it in items_tuple:
            mask_c &= conf_items[it]
        tot_c = int(mask_c.sum())
        if tot_c < 3:
            continue
        hits_c = int(conf_y[mask_c].sum())
        conf_val = hits_c / tot_c
        lift_val = conf_val / base_conf
        label = " + ".join(items_tuple)
        if label in seen_labels:
            continue
        seen_labels.add(label)
        rules_out.append(
            {
                "antecedent": label,
                "consequent": "Desfecho positivo",
                "rule_type": rtype,
                "hits": hits_c,
                "total": tot_c,
                "confidence_pct": round(_clean_float(conf_val * 100.0), 2),
                "lift": round(_clean_float(lift_val), 2),
            }
        )

    rules_out.sort(key=lambda r: (-r["lift"], -r["confidence_pct"]))
    return {
        "enabled": len(rules_out) > 0,
        "reason": "" if len(rules_out) > 0 else "Nenhuma regra superou o suporte mínimo na confirmação.",
        "base_rate_pct": round(_clean_float(base_conf * 100.0), 2),
        "n_discovery": int(len(disc_y)),
        "n_confirmation": int(len(conf_y)),
        "rules": rules_out[:6],
    }


def _compute_temporal(
    df: pd.DataFrame,
    id_col: str | None,
    time_col: str | None,
    target_series: pd.Series | None,
    resp_col: str | None,
) -> dict[str, Any]:
    if not (id_col and id_col in df.columns and time_col and time_col in df.columns):
        return {
            "enabled": False,
            "reason": "Padrão temporal requer série longitudinal com coluna de ID do paciente e coluna de tempo/hora.",
        }
    if not resp_col or resp_col not in df.columns:
        return {
            "enabled": False,
            "reason": "Nenhuma coluna de frequência respiratória (ex: Resp) foi identificada para o bloco temporal.",
        }
    if target_series is None or target_series.dropna().nunique() < 2:
        return {
            "enabled": False,
            "reason": "Padrão temporal exige desfecho binário (0/1) com transições observadas.",
        }

    work = pd.DataFrame(
        {
            "id": df[id_col].astype(str),
            "t": pd.to_numeric(df[time_col], errors="coerce"),
            "resp": pd.to_numeric(df[resp_col], errors="coerce"),
            "y": target_series,
        }
    ).dropna(subset=["t", "y"])
    work = work.sort_values(["id", "t"])

    # Identify patients with 0 -> 1 transition and enough history (>= 12h)
    case_windows = []
    ctrl_candidates = []
    for pid, grp in work.groupby("id", sort=False):
        y_vals = grp["y"].values
        t_vals = grp["t"].values
        r_vals = grp["resp"].values
        if y_vals[0] == 1:
            continue
        pos_idx = np.where(y_vals == 1)[0]
        if len(pos_idx) > 0:
            onset_t = t_vals[int(pos_idx[0])]
            win = grp[(t_vals >= onset_t - 12) & (t_vals < onset_t)]
            if len(win) >= 6 and win["resp"].notna().sum() >= 4:
                blocks = []
                for b_start, b_end in [(-12, -9), (-9, -6), (-6, -3), (-3, 0)]:
                    sub = win[(win["t"] - onset_t >= b_start) & (win["t"] - onset_t < b_end)]["resp"].dropna()
                    blocks.append(float(sub.median()) if len(sub) > 0 else np.nan)
                case_windows.append((pid, float(onset_t - t_vals[0]), blocks))
        else:
            if len(grp) >= 12 and grp["resp"].notna().sum() >= 6:
                ctrl_candidates.append((pid, grp))

    if len(case_windows) < 8 or len(ctrl_candidates) < 8:
        return {
            "enabled": False,
            "reason": "Poucos casos com 12h prévias à transição ou controles compatíveis neste CSV.",
        }

    # Match 1 control per case at similar ICU duration
    rng = np.random.default_rng(42)
    ctrl_windows = []
    used_ctrls = set()
    for _, dur, _ in case_windows:
        chosen = None
        for pid, grp in ctrl_candidates:
            if pid in used_ctrls:
                continue
            t_vals = grp["t"].values
            ref_t = t_vals[0] + dur
            if ref_t <= t_vals[-1] and ref_t - t_vals[0] >= 12:
                win = grp[(t_vals >= ref_t - 12) & (t_vals < ref_t)]
                if win["resp"].notna().sum() >= 4:
                    blocks = []
                    for b_start, b_end in [(-12, -9), (-9, -6), (-6, -3), (-3, 0)]:
                        sub = win[(win["t"] - ref_t >= b_start) & (win["t"] - ref_t < b_end)]["resp"].dropna()
                        blocks.append(float(sub.median()) if len(sub) > 0 else np.nan)
                    chosen = (pid, blocks)
                    used_ctrls.add(pid)
                    break
        if chosen is None:
            pid, grp = ctrl_candidates[int(rng.integers(0, len(ctrl_candidates)))]
            t_vals = grp["t"].values
            ref_t = t_vals[min(len(t_vals) - 1, max(6, len(t_vals) // 2))]
            win = grp[(t_vals >= ref_t - 12) & (t_vals < ref_t)]
            blocks = []
            for b_start, b_end in [(-12, -9), (-9, -6), (-6, -3), (-3, 0)]:
                sub = win[(win["t"] - ref_t >= b_start) & (win["t"] - ref_t < b_end)]["resp"].dropna()
                blocks.append(float(sub.median()) if len(sub) > 0 else np.nan)
            chosen = (pid, blocks)
        ctrl_windows.append(chosen)

    case_mat = np.array([b for _, _, b in case_windows], dtype=float)
    ctrl_mat = np.array([b for _, b in ctrl_windows], dtype=float)

    # Learned threshold from discovery (median of pooled block medians ~19.5-20 in PhysioNet)
    all_vals = np.concatenate([case_mat.ravel(), ctrl_mat.ravel()])
    all_vals = all_vals[~np.isnan(all_vals)]
    threshold = float(np.nanpercentile(all_vals, 55)) if len(all_vals) > 0 else 19.6

    def _has_3_consec(row: np.ndarray) -> bool:
        above = row > threshold
        return bool((above[0] and above[1] and above[2]) or (above[1] and above[2] and above[3]))

    case_hits = int(sum(_has_3_consec(r) for r in case_mat))
    ctrl_hits = int(sum(_has_3_consec(r) for r in ctrl_mat))
    n_pairs = len(case_mat)
    case_pct = round(_clean_float(case_hits / n_pairs * 100.0), 1)
    ctrl_pct = round(_clean_float(ctrl_hits / n_pairs * 100.0), 1)

    case_series = [round(_clean_float(np.nanmedian(case_mat[:, i])), 2) for i in range(4)]
    ctrl_series = [round(_clean_float(np.nanmedian(ctrl_mat[:, i])), 2) for i in range(4)]

    return {
        "enabled": True,
        "resp_col": resp_col,
        "n_pairs": int(n_pairs),
        "threshold": round(_clean_float(threshold), 2),
        "case_hits": case_hits,
        "ctrl_hits": ctrl_hits,
        "case_pct": case_pct,
        "ctrl_pct": ctrl_pct,
        "diff_pp": round(_clean_float(case_pct - ctrl_pct), 1),
        "blocks": ["-12h a -9h", "-9h a -6h", "-6h a -3h", "-3h a 0h"],
        "case_series": case_series,
        "ctrl_series": ctrl_series,
    }


def _compute_classification(
    df: pd.DataFrame,
    feature_cols: list[str],
    id_col: str | None,
    time_col: str | None,
    target_series: pd.Series | None,
) -> dict[str, Any]:
    if target_series is None or target_series.dropna().nunique() < 2:
        return {
            "enabled": False,
            "reason": "Classificadores exigem uma coluna alvo binária (0/1) com exemplos positivos e negativos.",
        }

    is_hourly = bool(id_col and id_col in df.columns and time_col and time_col in df.columns)
    work = df[feature_cols].copy()
    groups = df[id_col].astype(str) if (id_col and id_col in df.columns) else pd.Series(df.index.astype(str), index=df.index)
    y_raw = target_series.copy()

    valid_mask = y_raw.notna()
    work = work[valid_mask].copy()
    groups = groups[valid_mask].copy()
    y_raw = y_raw[valid_mask].astype(int)

    mode_label = "Tabular por registro"
    transition_mode = False
    n_transitions_conf = 0

    if is_hourly:
        t_vals = pd.to_numeric(df.loc[valid_mask, time_col], errors="coerce")
        sort_df = work.copy()
        sort_df["_id"] = groups
        sort_df["_t"] = t_vals
        sort_df["_y"] = y_raw
        sort_df = sort_df.dropna(subset=["_t"]).sort_values(["_id", "_t"]).reset_index(drop=True)

        # Check if there are 0->1 transitions for early 1-6h prediction
        keep_rows = []
        y_early = []
        has_transition_pat = 0
        for pid, grp in sort_df.groupby("_id", sort=False):
            yv = grp["_y"].values
            if yv[0] == 1:
                continue
            pos = np.where(yv == 1)[0]
            if len(pos) > 0:
                first_pos = int(pos[0])
                has_transition_pat += 1
                # Hours strictly before first_pos
                for idx_r in range(first_pos):
                    dist = first_pos - idx_r
                    if 1 <= dist <= 6:
                        keep_rows.append(grp.index[idx_r])
                        y_early.append(1)
                    elif idx_r + 6 < first_pos:
                        keep_rows.append(grp.index[idx_r])
                        y_early.append(0)
            else:
                if len(grp) > 6:
                    for idx_r in range(len(grp) - 6):
                        keep_rows.append(grp.index[idx_r])
                        y_early.append(0)

        if has_transition_pat >= 10 and len(keep_rows) >= 100:
            transition_mode = True
            mode_label = "Antecipação horária (1 a 6h antes da transição)"
            # Forward fill up to 24 steps per patient for history features
            ffilled = sort_df.groupby("_id")[feature_cols].ffill(limit=24)
            sel = sort_df.loc[keep_rows].copy()
            X_base = sel[feature_cols].copy()
            X_ffill = ffilled.loc[keep_rows].copy()
            X_ffill.columns = [f"{c}__ffill24" for c in feature_cols]
            work = pd.concat([X_base.reset_index(drop=True), X_ffill.reset_index(drop=True)], axis=1)
            groups = sel["_id"].reset_index(drop=True)
            y_raw = pd.Series(y_early, dtype=int)

    if len(y_raw) < 40 or int(y_raw.sum()) < 8 or int((y_raw == 0).sum()) < 8:
        return {"enabled": False, "reason": "Número insuficiente de exemplos positivos/negativos para treinar e confirmar."}

    # Patient-grouped 70/30 discovery vs confirmation split
    gss = GroupShuffleSplit(n_splits=1, test_size=0.30, random_state=42)
    disc_idx, conf_idx = next(gss.split(work, y_raw, groups=groups))

    # Internal 20% validation inside discovery for F1 threshold selection
    gss_val = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=42)
    tr_rel, val_rel = next(gss_val.split(work.iloc[disc_idx], y_raw.iloc[disc_idx], groups=groups.iloc[disc_idx]))
    tr_idx = disc_idx[tr_rel]
    val_idx = disc_idx[val_rel]

    y_tr = y_raw.iloc[tr_idx].values
    y_val = y_raw.iloc[val_idx].values
    y_conf = y_raw.iloc[conf_idx].values
    if len(np.unique(y_tr)) < 2 or len(np.unique(y_val)) < 2 or len(np.unique(y_conf)) < 2:
        return {"enabled": False, "reason": "Uma das partições (treino/validação/confirmação) ficou sem exemplos positivos."}

    # Cap fitting rows at 250,000 if huge (matches protocol)
    if len(tr_idx) > 250000:
        rng = np.random.default_rng(43)
        tr_idx = rng.choice(tr_idx, size=250000, replace=False)
        y_tr = y_raw.iloc[tr_idx].values

    raw_cols = list(work.columns)
    X_tr_df = work.iloc[tr_idx]
    X_val_df = work.iloc[val_idx]
    X_conf_df = work.iloc[conf_idx]

    medians = X_tr_df.median().fillna(0.0)
    miss_tr = X_tr_df.isna().astype(np.float32)
    miss_val = X_val_df.isna().astype(np.float32)
    miss_conf = X_conf_df.isna().astype(np.float32)

    imp_tr = X_tr_df.fillna(medians).astype(np.float32)
    imp_val = X_val_df.fillna(medians).astype(np.float32)
    imp_conf = X_conf_df.fillna(medians).astype(np.float32)

    scaler = StandardScaler()
    sc_tr = scaler.fit_transform(imp_tr.values)
    sc_val = scaler.transform(imp_val.values)
    sc_conf = scaler.transform(imp_conf.values)

    X_tr = np.hstack([sc_tr, miss_tr.values])
    X_val = np.hstack([sc_val, miss_val.values])
    X_conf = np.hstack([sc_conf, miss_conf.values])
    all_feat_names = raw_cols + [f"{c}__ausente" for c in raw_cols]

    n_tr = len(y_tr)
    leaf_dt = min(100, max(5, n_tr // 150))
    leaf_rf = min(30, max(3, n_tr // 300))
    mcw = min(20, max(3, n_tr // 350))
    pos_cnt = max(1, int(y_tr.sum()))
    neg_cnt = max(1, int((y_tr == 0).sum()))
    spw = float(neg_cnt / pos_cnt)

    dt = DecisionTreeClassifier(
        criterion="gini",
        max_depth=5,
        min_samples_leaf=leaf_dt,
        class_weight="balanced",
        random_state=42,
    )
    rf = RandomForestClassifier(
        n_estimators=160,
        criterion="gini",
        max_depth=12,
        min_samples_leaf=leaf_rf,
        max_features="sqrt",
        class_weight="balanced",
        bootstrap=True,
        max_samples=0.8,
        n_jobs=1,
        random_state=42,
    )
    if HAS_XGBOOST:
        gb_name = "XGBoost"
        gb = XGBClassifier(
            n_estimators=300,
            max_depth=4,
            learning_rate=0.05,
            min_child_weight=mcw,
            subsample=0.8,
            colsample_bytree=0.8,
            reg_lambda=5.0,
            reg_alpha=0.0,
            scale_pos_weight=spw,
            tree_method="hist",
            max_bin=256,
            eval_metric="logloss",
            importance_type="total_gain",
            n_jobs=1,
            random_state=42,
        )
    else:
        gb_name = "Gradient Boosting (HistXGB)"
        gb = HistGradientBoostingClassifier(
            max_iter=300,
            max_depth=4,
            learning_rate=0.05,
            min_samples_leaf=mcw,
            l2_regularization=5.0,
            class_weight="balanced",
            random_state=42,
        )

    models_spec = [
        ("Árvore de Decisão", dt),
        ("Random Forest", rf),
        (gb_name, gb),
    ]

    conf_groups = groups.iloc[conf_idx].values
    if transition_mode:
        # Count distinct patients in confirmation with positive hours
        pos_pats = set(conf_groups[y_conf == 1].tolist())
        n_transitions_conf = len(pos_pats)

    results_models = []
    best_model_imp = None

    for name, mdl in models_spec:
        mdl.fit(X_tr, y_tr)
        val_scores = mdl.predict_proba(X_val)[:, 1]
        thr = _best_f1_threshold(y_val, val_scores)
        conf_scores = mdl.predict_proba(X_conf)[:, 1]
        metrics = _eval_binary(y_conf, conf_scores, thr)
        metrics["name"] = name
        if transition_mode and n_transitions_conf > 0:
            flagged_pats = set(conf_groups[conf_scores >= thr].tolist())
            hit_pats = len(flagged_pats.intersection(pos_pats))
            metrics["transitions_hit"] = hit_pats
            metrics["transitions_total"] = n_transitions_conf
            metrics["transitions_pct"] = round(_clean_float(hit_pats / n_transitions_conf * 100.0), 1)
        results_models.append(metrics)

        if hasattr(mdl, "feature_importances_"):
            imp_arr = np.asarray(mdl.feature_importances_, dtype=float)
            if name == gb_name or best_model_imp is None:
                best_model_imp = imp_arr

    # Fallback importance from RF if HistGradientBoosting lacks feature_importances_
    if best_model_imp is None and hasattr(rf, "feature_importances_"):
        best_model_imp = np.asarray(rf.feature_importances_, dtype=float)

    # Group importances back to base feature family
    fam_imp: dict[str, float] = {}
    if best_model_imp is not None and len(best_model_imp) == len(all_feat_names):
        total_imp = float(best_model_imp.sum()) or 1.0
        for fname, val in zip(all_feat_names, best_model_imp):
            base = fname.replace("__ausente", "").replace("__ffill24", "")
            fam_imp[base] = fam_imp.get(base, 0.0) + float(val) / total_imp * 100.0

    top_importance = [
        {"feature": k, "importance_pct": round(_clean_float(v), 1)}
        for k, v in sorted(fam_imp.items(), key=lambda kv: -kv[1])[:8]
    ]

    # Measurement-only vs Physiology-only comparison (when missingness varies)
    meas_vs_phys = {"enabled": False}
    if miss_tr.values.std() > 0.01:
        m_clf = RandomForestClassifier(
            n_estimators=80, max_depth=8, min_samples_leaf=leaf_rf, class_weight="balanced", random_state=42
        )
        p_clf = RandomForestClassifier(
            n_estimators=80, max_depth=8, min_samples_leaf=leaf_rf, class_weight="balanced", random_state=42
        )
        m_clf.fit(miss_tr.values, y_tr)
        p_clf.fit(sc_tr, y_tr)
        ap_meas = _clean_float(average_precision_score(y_conf, m_clf.predict_proba(miss_conf.values)[:, 1]))
        ap_phys = _clean_float(average_precision_score(y_conf, p_clf.predict_proba(sc_conf)[:, 1]))
        meas_vs_phys = {
            "enabled": True,
            "ap_measurement_only": round(ap_meas, 4),
            "ap_physiology_only": round(ap_phys, 4),
        }

    baseline_ap = round(_clean_float(float(y_conf.mean())), 4)
    return {
        "enabled": True,
        "engine": "XGBoost nativo" if HAS_XGBOOST else "Scikit-Learn + HistGradientBoosting (Pyodide)",
        "mode_label": mode_label,
        "transition_mode": transition_mode,
        "n_train": int(len(y_tr)),
        "n_val": int(len(y_val)),
        "n_conf": int(len(y_conf)),
        "conf_positive": int(y_conf.sum()),
        "baseline_ap": baseline_ap,
        "models": results_models,
        "top_importance": top_importance,
        "measurement_vs_physiology": meas_vs_phys,
    }


def inspect_csv(csv_text: str) -> dict[str, Any]:
    sep = _detect_separator(csv_text)
    df = pd.read_csv(io.StringIO(csv_text), sep=sep, low_memory=False)
    cols = list(df.columns)

    # Heuristic auto-mapping
    id_col = None
    time_col = None
    target_col = None
    resp_col = None

    for c in cols:
        cl = c.lower().strip()
        if id_col is None and any(k in cl for k in ["patient_id", "patientid", "subject_id", "id_paciente", "internacao", "hadm_id", "stay_id"]):
            id_col = c
        if time_col is None and any(k in cl for k in ["iculos", "hour", "hora", "tempo", "time_step", "offset"]):
            time_col = c
        if target_col is None and any(k in cl for k in ["sepsislabel", "sepsis", "sepse", "outcome", "target", "label", "desfecho", "mortality", "obito"]):
            target_col = c
        if resp_col is None and cl in {"resp", "fr", "resprate", "respiratory_rate", "freq_resp"}:
            resp_col = c

    numeric_cols = []
    for c in cols:
        if c in {id_col, time_col, target_col}:
            continue
        ser = pd.to_numeric(df[c], errors="coerce")
        if ser.notna().sum() >= max(5, int(0.01 * len(df))):
            numeric_cols.append(c)

    preview_rows = df.head(5).fillna("").astype(str).to_dict(orient="records")
    return {
        "separator": sep,
        "n_rows": int(len(df)),
        "columns": cols,
        "numeric_columns": numeric_cols,
        "suggested": {
            "id_col": id_col,
            "time_col": time_col,
            "target_col": target_col,
            "resp_col": resp_col,
        },
        "preview": preview_rows,
    }


def run_pipeline(csv_text: str, config: dict[str, Any] | str) -> str:
    if isinstance(config, str):
        config = json.loads(config)

    sep = _detect_separator(csv_text)
    df = pd.read_csv(io.StringIO(csv_text), sep=sep, low_memory=False)

    id_col = config.get("id_col") or None
    time_col = config.get("time_col") or None
    target_col = config.get("target_col") or None
    resp_col = config.get("resp_col") or None
    feature_cols = config.get("feature_cols") or []

    if not feature_cols:
        for c in df.columns:
            if c in {id_col, time_col, target_col}:
                continue
            if pd.to_numeric(df[c], errors="coerce").notna().sum() > 0:
                feature_cols.append(c)

    for c in feature_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    if not resp_col:
        for c in feature_cols:
            if c.lower().strip() in {"resp", "fr", "resprate", "respiratory_rate", "freq_resp"}:
                resp_col = c
                break

    target_series = _normalize_binary_target(df[target_col]) if (target_col and target_col in df.columns) else None

    audit = _compute_audit(df, feature_cols, id_col, target_series)
    profiles = _compute_profiles(df, feature_cols, id_col, time_col, target_series)
    rules = _compute_rules(df, feature_cols, id_col, time_col, target_series)
    temporal = _compute_temporal(df, id_col, time_col, target_series, resp_col)
    classification = _compute_classification(df, feature_cols, id_col, time_col, target_series)

    payload = {
        "meta": {
            "filename": config.get("filename", "dataset.csv"),
            "id_col": id_col,
            "time_col": time_col,
            "target_col": target_col,
            "resp_col": resp_col,
            "n_features": len(feature_cols),
        },
        "audit": audit,
        "profiles": profiles,
        "rules": rules,
        "temporal": temporal,
        "classification": classification,
    }
    return json.dumps(payload, ensure_ascii=False, allow_nan=False)
