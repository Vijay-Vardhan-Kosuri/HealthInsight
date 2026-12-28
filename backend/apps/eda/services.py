"""Statistical computation engine for Exploratory Data Analysis (EDA)."""
from typing import Any

import numpy as np
import pandas as pd
from django.utils import timezone

from apps.datasets.models import UploadedDataset

from .models import AnalysisJob, AnalysisResult


def _clean_number(val: Any) -> float | None:
    if val is None or pd.isna(val) or np.isinf(val):
        return None
    return round(float(val), 4)


def run_eda_computation(job: AnalysisJob) -> AnalysisResult:
    """Execute full statistical profiling, outlier detection, and correlation analysis."""
    job.status = AnalysisJob.JobStatus.RUNNING
    job.save(update_fields=["status", "updated_at"])

    try:
        df = pd.read_csv(job.dataset.file.path)
        total_rows = len(df)
        total_cells = max(total_rows * len(df.columns), 1)

        # Missing values
        missing_values: dict[str, dict[str, Any]] = {}
        total_missing = 0
        for col in df.columns:
            m_count = int(df[col].isna().sum())
            total_missing += m_count
            missing_values[str(col)] = {
                "count": m_count,
                "percentage": round((m_count / total_rows) * 100, 2) if total_rows else 0.0,
            }

        duplicate_count = int(df.duplicated().sum())

        # Numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        summary_stats: dict[str, dict[str, Any]] = {}
        outliers: dict[str, dict[str, Any]] = {}
        histograms: dict[str, list[dict[str, Any]]] = {}

        for col in numeric_cols:
            series = df[col].dropna()
            if series.empty:
                continue
            mode_vals = series.mode()
            mode_val = _clean_number(mode_vals.iloc[0]) if not mode_vals.empty else None
            q25 = float(series.quantile(0.25))
            q50 = float(series.quantile(0.50))
            q75 = float(series.quantile(0.75))
            q95 = float(series.quantile(0.95))
            iqr = q75 - q25
            lower_bound = q25 - 1.5 * iqr
            upper_bound = q75 + 1.5 * iqr
            outlier_mask = (series < lower_bound) | (series > upper_bound)
            outlier_count = int(outlier_mask.sum())

            summary_stats[str(col)] = {
                "count": int(series.count()),
                "mean": _clean_number(series.mean()),
                "median": _clean_number(q50),
                "mode": mode_val,
                "std": _clean_number(series.std(ddof=1)) if len(series) > 1 else 0.0,
                "variance": _clean_number(series.var(ddof=1)) if len(series) > 1 else 0.0,
                "min": _clean_number(series.min()),
                "max": _clean_number(series.max()),
                "p25": _clean_number(q25),
                "p50": _clean_number(q50),
                "p75": _clean_number(q75),
                "p95": _clean_number(q95),
            }
            outliers[str(col)] = {
                "count": outlier_count,
                "percentage": round((outlier_count / len(series)) * 100, 2),
                "lower_bound": _clean_number(lower_bound),
                "upper_bound": _clean_number(upper_bound),
            }

            counts, bin_edges = np.histogram(series, bins=min(10, max(series.nunique(), 1)))
            hist_bins = []
            for idx, count in enumerate(counts):
                hist_bins.append(
                    {
                        "range": f"{round(float(bin_edges[idx]), 1)}-{round(float(bin_edges[idx + 1]), 1)}",
                        "count": int(count),
                    }
                )
            histograms[str(col)] = hist_bins

        # Correlation matrix
        correlation_matrix: list[dict[str, Any]] = []
        if len(numeric_cols) >= 2:
            corr_df = df[numeric_cols].corr().fillna(0.0)
            for row_col in corr_df.index:
                entry: dict[str, Any] = {"feature": str(row_col)}
                for col_name in corr_df.columns:
                    entry[str(col_name)] = round(float(corr_df.loc[row_col, col_name]), 3)
                correlation_matrix.append(entry)

        # Categorical distributions
        cat_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
        categorical_distributions: dict[str, list[dict[str, Any]]] = {}
        for col in cat_cols[:10]:
            vc = df[col].fillna("Missing").astype(str).value_counts().head(10)
            categorical_distributions[str(col)] = [
                {
                    "category": str(k),
                    "count": int(v),
                    "percentage": round((int(v) / total_rows) * 100, 2) if total_rows else 0.0,
                }
                for k, v in vc.items()
            ]

        missing_ratio = total_missing / total_cells
        dup_ratio = duplicate_count / max(total_rows, 1)
        quality_score = max(0.0, round(100.0 - (missing_ratio * 60.0) - (dup_ratio * 40.0), 2))

        result, _ = AnalysisResult.objects.update_or_create(
            job=job,
            defaults={
                "summary_stats": summary_stats,
                "missing_values": missing_values,
                "duplicate_count": duplicate_count,
                "outliers": outliers,
                "correlation_matrix": correlation_matrix,
                "categorical_distributions": categorical_distributions,
                "histograms": histograms,
                "data_quality_score": quality_score,
            },
        )
        job.status = AnalysisJob.JobStatus.COMPLETED
        job.completed_at = timezone.now()
        job.error_message = ""
        job.save(update_fields=["status", "completed_at", "error_message", "updated_at"])
        return result

    except Exception as exc:
        job.status = AnalysisJob.JobStatus.FAILED
        job.error_message = str(exc)
        job.save(update_fields=["status", "error_message", "updated_at"])
        raise


def compare_datasets_summary(ds1: UploadedDataset, ds2: UploadedDataset) -> dict[str, Any]:
    """Compare descriptive statistics between two validated datasets."""
    df1 = pd.read_csv(ds1.file.path)
    df2 = pd.read_csv(ds2.file.path)
    shared_numeric = sorted(
        set(df1.select_dtypes(include=[np.number]).columns).intersection(
            set(df2.select_dtypes(include=[np.number]).columns)
        )
    )
    comparisons = []
    for col in shared_numeric:
        s1 = df1[col].dropna()
        s2 = df2[col].dropna()
        m1 = _clean_number(s1.mean()) if not s1.empty else None
        m2 = _clean_number(s2.mean()) if not s2.empty else None
        comparisons.append(
            {
                "column": col,
                "dataset_1_mean": m1,
                "dataset_2_mean": m2,
                "mean_difference": round(m2 - m1, 4) if (m1 is not None and m2 is not None) else None,
                "dataset_1_std": _clean_number(s1.std()) if len(s1) > 1 else None,
                "dataset_2_std": _clean_number(s2.std()) if len(s2) > 1 else None,
            }
        )
    return {
        "dataset_1": {"id": str(ds1.id), "name": ds1.name, "rows": len(df1)},
        "dataset_2": {"id": str(ds2.id), "name": ds2.name, "rows": len(df2)},
        "shared_numeric_columns": shared_numeric,
        "comparisons": comparisons,
    }
