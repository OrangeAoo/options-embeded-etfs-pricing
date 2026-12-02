"""Split Project10_IV_By_Underlying.xlsx into clean CSVs under data/sheets/vols/.

The xlsx is opened read-only and never written.

Layout
------
data/sheets/vols/
  ovdv/<UNDERLYING>.csv     # tenor × moneyness surface (pollution stripped)
  chain/<UNDERLYING>.csv    # per-option ivol(mid), incl. legs stripped from OVDV tabs
  _ovdv_manifest.csv
  _chain_manifest.csv
  _smile_quirks.csv

OVDV columns match VolSurface.from_frame after selecting tenor_days, moneyness, iv.
"""
from __future__ import annotations

import shutil
from pathlib import Path

import openpyxl
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "sheets" / "Project10_IV_By_Underlying.xlsx"
OUT = ROOT / "data" / "sheets" / "vols"
OVDV_DIR = OUT / "ovdv"
CHAIN_DIR = OUT / "chain"

TENOR_DAYS = {
    "1WEEK": 7, "1W": 7, "7DAY": 7,
    "2WEEK": 14, "2W": 14, "14DAY": 14,
    "3WEEK": 21, "3W": 21, "21DAY": 21,
    "30DAY": 30, "1MTH": 30, "1M": 30,
    "60DAY": 60, "2MTH": 60, "2M": 60,
    "3MTH": 91, "3M": 91, "90DAY": 90,
    "6MTH": 182, "6M": 182, "180DAY": 180,
    "12MTH": 365, "1Y": 365, "365DAY": 365,
}


def sheet_to_df(ws) -> pd.DataFrame:
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return pd.DataFrame()
    header = [str(c).strip() if c is not None else f"col{i}" for i, c in enumerate(rows[0])]
    return pd.DataFrame(rows[1:], columns=header)


def sheet_key(name: str) -> str:
    s = name.replace("_", "/")
    if s.endswith(" Index"):
        return s.replace(" Index", "")
    if s.endswith(" US Equity"):
        return s.replace(" US Equity", "")
    return s


def file_stem(key: str) -> str:
    return key.replace("/", "_")


def main() -> None:
    if not SRC.exists():
        raise FileNotFoundError(SRC)

    # Refresh data dirs only — keep vols/*.md (README, FETCH) intact.
    OUT.mkdir(parents=True, exist_ok=True)
    for d in (OVDV_DIR, CHAIN_DIR):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
    for meta in ("_ovdv_manifest.csv", "_chain_manifest.csv", "_smile_quirks.csv"):
        p = OUT / meta
        if p.exists():
            p.unlink()

    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ovdv_manifest, chain_manifest, smile_issues = [], [], []

    for name in wb.sheetnames:
        df = sheet_to_df(wb[name])
        if df.empty:
            continue
        key = sheet_key(name)
        stem = file_stem(key)
        has_ovdv = "TENOR" in df.columns and "MONEYNESS (%)" in df.columns

        if has_ovdv:
            surface = df[df["TENOR"].notna() & df["MONEYNESS (%)"].notna()].copy()
            orphans = df[df["TENOR"].isna() | df["MONEYNESS (%)"].isna()].copy()

            out = pd.DataFrame({
                "as_of_date": pd.to_datetime(surface["AS_OF_DATE"]).dt.strftime("%Y-%m-%d"),
                "security": surface["SECURITY"].astype(str).str.strip(),
                "underlying": key,
                "tenor": surface["TENOR"].astype(str).str.strip(),
                "tenor_days": surface["TENOR"].astype(str).str.strip().map(TENOR_DAYS),
                "moneyness_pct": pd.to_numeric(surface["MONEYNESS (%)"], errors="coerce"),
                "moneyness": pd.to_numeric(surface["MONEYNESS (%)"], errors="coerce") / 100.0,
                "iv_pct": pd.to_numeric(surface["IVOL (%)"], errors="coerce"),
                "iv": pd.to_numeric(surface["IVOL (%)"], errors="coerce") / 100.0,
                "field": surface["FIELD"].astype(str),
            })
            out = (
                out.dropna(subset=["tenor_days", "moneyness", "iv"])
                .sort_values(["tenor_days", "moneyness"])
                .reset_index(drop=True)
            )
            out.to_csv(OVDV_DIR / f"{stem}.csv", index=False)
            ovdv_manifest.append({
                "underlying": key,
                "file": f"ovdv/{stem}.csv",
                "n_rows": len(out),
                "tenors": "|".join(
                    sorted(out["tenor"].unique().tolist(), key=lambda t: TENOR_DAYS.get(t, 999))
                ),
                "n_orphans_stripped": len(orphans),
            })

            for tenor, g in out.groupby("tenor"):
                g = g.sort_values("moneyness_pct")
                m = g["moneyness_pct"].to_numpy()
                iv = g["iv_pct"].to_numpy()
                for i in range(len(g) - 1):
                    if m[i] >= 100 and m[i + 1] > m[i] and (iv[i + 1] - iv[i]) > 0.5:
                        smile_issues.append({
                            "underlying": key,
                            "tenor": tenor,
                            "tenor_days": int(g["tenor_days"].iloc[0]),
                            "as_of": g["as_of_date"].iloc[0],
                            "mny_lo_pct": float(m[i]),
                            "mny_hi_pct": float(m[i + 1]),
                            "iv_lo_pct": round(float(iv[i]), 4),
                            "iv_hi_pct": round(float(iv[i + 1]), 4),
                            "delta_iv_pct": round(float(iv[i + 1] - iv[i]), 4),
                            "field_lo": g["field"].iloc[i],
                            "field_hi": g["field"].iloc[i + 1],
                        })

            if len(orphans):
                chain = pd.DataFrame({
                    "as_of_date": pd.to_datetime(orphans["AS_OF_DATE"]).dt.strftime("%Y-%m-%d"),
                    "security": orphans["SECURITY"].astype(str).str.strip(),
                    "expire_dt": pd.to_datetime(orphans["EXPIRE_DT"], errors="coerce").dt.strftime("%Y-%m-%d")
                    if "EXPIRE_DT" in orphans.columns else None,
                    "strike": pd.to_numeric(orphans["STRIKE_PX"], errors="coerce")
                    if "STRIKE_PX" in orphans.columns else None,
                    "put_call": orphans["PUT_CALL"].astype(str).str.strip()
                    if "PUT_CALL" in orphans.columns else None,
                    "iv_pct": pd.to_numeric(orphans["IVOL (%)"], errors="coerce"),
                    "iv": pd.to_numeric(orphans["IVOL (%)"], errors="coerce") / 100.0,
                    "iv_date": pd.to_datetime(orphans["IVOL_DATE"], errors="coerce").dt.strftime("%Y-%m-%d")
                    if "IVOL_DATE" in orphans.columns else None,
                    "exer_typ": orphans["EXER_TYP"].astype(str) if "EXER_TYP" in orphans.columns else None,
                    "underlying": key,
                    "underlying_security": orphans["UNDERLYING_SECURITY"].astype(str)
                    if "UNDERLYING_SECURITY" in orphans.columns else None,
                    "field": orphans["FIELD"].astype(str) if "FIELD" in orphans.columns else "ivol(mid)",
                    "source_note": "stripped_from_ovdv_sheet",
                })
                chain.to_csv(CHAIN_DIR / f"{stem}.csv", index=False)
                chain_manifest.append({
                    "underlying": key,
                    "file": f"chain/{stem}.csv",
                    "n_rows": len(chain),
                    "source": "stripped_from_ovdv",
                })
        else:
            out = pd.DataFrame({
                "as_of_date": pd.to_datetime(df["AS_OF_DATE"]).dt.strftime("%Y-%m-%d"),
                "security": df["SECURITY"].astype(str).str.strip(),
                "expire_dt": pd.to_datetime(df["EXPIRE_DT"], errors="coerce").dt.strftime("%Y-%m-%d")
                if "EXPIRE_DT" in df.columns else None,
                "strike": pd.to_numeric(df["STRIKE_PX"], errors="coerce")
                if "STRIKE_PX" in df.columns else None,
                "put_call": df["PUT_CALL"].astype(str).str.strip() if "PUT_CALL" in df.columns else None,
                "iv_pct": pd.to_numeric(df["IVOL (%)"], errors="coerce"),
                "iv": pd.to_numeric(df["IVOL (%)"], errors="coerce") / 100.0,
                "iv_date": pd.to_datetime(df["IVOL_DATE"], errors="coerce").dt.strftime("%Y-%m-%d")
                if "IVOL_DATE" in df.columns else None,
                "exer_typ": df["EXER_TYP"].astype(str) if "EXER_TYP" in df.columns else None,
                "underlying": key,
                "underlying_security": df["UNDERLYING_SECURITY"].astype(str)
                if "UNDERLYING_SECURITY" in df.columns else None,
                "field": df["FIELD"].astype(str) if "FIELD" in df.columns else "ivol(mid)",
                "source_note": "option_chain_tab",
            })
            out = (
                out.dropna(subset=["iv"])
                .sort_values(["expire_dt", "strike", "put_call"], na_position="last")
                .reset_index(drop=True)
            )
            out.to_csv(CHAIN_DIR / f"{stem}.csv", index=False)
            chain_manifest.append({
                "underlying": key,
                "file": f"chain/{stem}.csv",
                "n_rows": len(out),
                "source": "option_chain_tab",
            })

    wb.close()
    pd.DataFrame(ovdv_manifest).to_csv(OUT / "_ovdv_manifest.csv", index=False)
    pd.DataFrame(chain_manifest).to_csv(OUT / "_chain_manifest.csv", index=False)
    if smile_issues:
        pd.DataFrame(smile_issues).to_csv(OUT / "_smile_quirks.csv", index=False)

    print(f"wrote {len(ovdv_manifest)} ovdv + {len(chain_manifest)} chain under {OUT}")
    print(f"source left untouched: {SRC}")


if __name__ == "__main__":
    main()
