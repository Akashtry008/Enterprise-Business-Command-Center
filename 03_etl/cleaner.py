"""
EBCC - ETL Pipeline: Data Cleaner
Handles null values, duplicates, type coercion, outlier detection & treatment.
"""
import pandas as pd
import numpy as np

class DataCleaner:
    def __init__(self, verbose=True):
        self.verbose = verbose
        self.report = {}

    def _log(self, msg):
        if self.verbose:
            print(f"  [CLEANER] {msg}")

    def clean(self, df: pd.DataFrame, table_name: str) -> pd.DataFrame:
        self._log(f"Cleaning {table_name} — shape: {df.shape}")
        original_rows = len(df)

        # 1. Drop full duplicates
        df = df.drop_duplicates()
        dropped_dupes = original_rows - len(df)
        self._log(f"  Duplicates removed: {dropped_dupes}")

        # 2. Strip whitespace from string columns
        str_cols = df.select_dtypes(include="object").columns
        for col in str_cols:
            df[col] = df[col].astype(str).str.strip()
            df[col] = df[col].replace({"nan": np.nan, "None": np.nan, "": np.nan})

        # 3. Handle missing values by column dtype
        null_before = df.isnull().sum().sum()
        for col in df.columns:
            null_count = df[col].isnull().sum()
            if null_count == 0:
                continue
            pct = null_count / len(df) * 100
            if df[col].dtype in [np.float64, np.int64]:
                if pct < 20:
                    fill_val = df[col].median()
                    df[col].fillna(fill_val, inplace=True)
                    self._log(f"  Filled {col} ({null_count} nulls) with median={fill_val:.2f}")
                else:
                    df[col].fillna(0, inplace=True)
                    self._log(f"  Filled {col} ({null_count} nulls, >{pct:.0f}%) with 0")
            else:
                df[col].fillna("Unknown", inplace=True)
                self._log(f"  Filled {col} ({null_count} nulls) with 'Unknown'")

        null_after = df.isnull().sum().sum()
        self._log(f"  Nulls: {null_before} → {null_after}")

        # 4. Outlier detection & treatment (IQR capping) for numeric cols
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        outlier_cols = []
        for col in numeric_cols:
            if col.endswith("_ID") or col.endswith("_Flag"):
                continue
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower = Q1 - 1.5 * IQR
            upper = Q3 + 1.5 * IQR
            n_out = ((df[col] < lower) | (df[col] > upper)).sum()
            if n_out > 0:
                df[col] = df[col].clip(lower=lower, upper=upper)
                outlier_cols.append(f"{col}({n_out})")
        if outlier_cols:
            self._log(f"  Outliers capped: {', '.join(outlier_cols)}")

        self.report[table_name] = {
            "original_rows": original_rows,
            "final_rows": len(df),
            "duplicates_removed": dropped_dupes,
            "nulls_fixed": int(null_before - null_after),
        }
        self._log(f"  Final shape: {df.shape}")
        return df
