"""CSV validation and column profiling services."""
import pandas as pd

from .models import DatasetColumn, UploadedDataset

SENSITIVE_PII_COLUMNS = {"ssn", "aadhaar", "passport_number", "credit_card", "national_id"}


def validate_and_profile_dataset(dataset: UploadedDataset) -> UploadedDataset:
    """Parse an uploaded CSV file, validate structure, and populate DatasetColumn profiles."""
    errors: list[str] = []
    try:
        df = pd.read_csv(dataset.file.path)
    except Exception as exc:
        dataset.is_validated = False
        dataset.status = UploadedDataset.ValidationStatus.INVALID
        dataset.validation_errors = [f"Failed to parse CSV file: {exc}"]
        dataset.save(update_fields=["is_validated", "status", "validation_errors", "updated_at"])
        return dataset

    if df.empty:
        errors.append("Dataset contains zero rows.")
    if len(df.columns) < 2:
        errors.append("Dataset must contain at least 2 columns for analysis.")

    lower_cols = {str(c).strip().lower() for c in df.columns}
    flagged_pii = lower_cols.intersection(SENSITIVE_PII_COLUMNS)
    if flagged_pii:
        errors.append(
            f"Potential direct identifier columns detected ({', '.join(sorted(flagged_pii))}). "
            "De-identify datasets before analytical upload."
        )

    dataset.row_count = int(len(df))
    dataset.column_count = int(len(df.columns))
    try:
        dataset.file_size_bytes = dataset.file.size
    except Exception:
        pass

    DatasetColumn.objects.filter(dataset=dataset).delete()
    col_objects = []
    for col_name in df.columns:
        series = df[col_name]
        null_count = int(series.isna().sum())
        null_pct = round((null_count / len(df)) * 100, 2) if len(df) > 0 else 0.0
        samples = [
            None if pd.isna(v) else (v.item() if hasattr(v, "item") else str(v))
            for v in series.dropna().head(5).tolist()
        ]
        col_objects.append(
            DatasetColumn(
                dataset=dataset,
                name=str(col_name)[:150],
                inferred_dtype=str(series.dtype),
                null_count=null_count,
                null_percentage=null_pct,
                unique_count=int(series.nunique(dropna=True)),
                sample_values=samples,
            )
        )
    DatasetColumn.objects.bulk_create(col_objects)

    dataset.validation_errors = errors
    dataset.is_validated = len(errors) == 0
    dataset.status = (
        UploadedDataset.ValidationStatus.VALIDATED
        if len(errors) == 0
        else UploadedDataset.ValidationStatus.INVALID
    )
    dataset.save()
    return dataset
