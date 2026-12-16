"""Initial rules for synthesis-record curation."""

from .times import normalize_time_hours

def clean_positive(input_path, output_path, *, plot_dir=None):
    """Apply the initial stage and write the resulting CSV."""
    from pathlib import Path
    input_path, output_path = Path(input_path), Path(output_path)
    in_path = IN = IN_PATH = INOUT = input_path
    out_path = OUT = OUT_PATH = output_path
    if plot_dir is not None:
        Path(plot_dir).mkdir(parents=True, exist_ok=True)
    def _split_pairs(values):
        # Empty selections still produce a valid, header-only table.
        return tuple(zip(*values)) if len(values) else ([], [])

    import pandas as pd
    import numpy as np
    import re
    from collections import Counter
    from pathlib import Path

    def is_filled(x):
        if x is None:
            return False
        if isinstance(x, float) and np.isnan(x):
            return False
        s = str(x).strip()
        return s != "" and s.lower() not in {"nan", "none"}

    def filled_series(s):
        return s.apply(is_filled).astype(bool)

    def count_changes(before, after):
        return int((before.astype(str) != after.astype(str)).sum())

    def print_header(msg):
        print("\n" + "=" * 80)
        print(msg)
        print("=" * 80)

    def safe_lower(x):
        try:
            return str(x).strip().lower()
        except Exception:
            return ""

    def strip_trailing_parens(val, keep_when="(anhydrous)"):
        """Remove a trailing ' ( ... )' only if it is not the allowed exception.
           If the trailing parens looks like a formula, keep only the inside.
           Returns new_val, changed_flag
        """
        if not is_filled(val):
            return val, False
        s = str(val).strip()
        m = re.search(r"\s\(([^)]*)\)\s*$", s)
        if not m:
            return s, False
        inside = m.group(1).strip()
        if keep_when and s.endswith(f" {keep_when}"):
            return s, False
        # Prefer a formula inside parentheses.
        if re.fullmatch(r"[A-Za-z0-9·\[\]\(\)]+", inside):
            return inside, True
        new_s = re.sub(r"\s\([^)]*\)\s*$", "", s)
        return new_s, new_s != s

    def remove_linker_trailing_parens(val):
        """For linker names like 'salicylic acid (H2L1)' remove trailing ' (H2L1)'"""
        if not is_filled(val):
            return val, False
        s = str(val).strip()
        new_s = re.sub(r"\s\([^)]*\)\s*$", "", s)
        return new_s, new_s != s

    def normalize_x_to_middle_dot(s):
        if not is_filled(s):
            return s, False
        new_s = str(s).replace(" × ", "·")
        return new_s, new_s != s

    def extract_digits_after_ccdc(val):
        """For crystal_code: if contains 'CCDC', keep the digits; else if mixed, keep digits only."""
        if not is_filled(val):
            return val, False
        s = str(val).strip()
        if "CCDC" in s.upper():
            digits = "".join(re.findall(r"\d+", s))
            return digits, s != digits
        if re.search(r"[A-Za-z]", s):
            digits = "".join(re.findall(r"\d+", s))
            return (digits if digits != "" else s), digits != s
        return s, False

    def coerce_numeric(series):
        return pd.to_numeric(series, errors="coerce")

    if not in_path.exists():
        raise FileNotFoundError("mof_extraction.csv not found")

    df = pd.read_csv(in_path, dtype=str, encoding="utf-8")
    print_header(f"Loaded {in_path.name}")
    print(f"Total rows: {len(df)}")

    # Document availability
    for col in ["main_pdf", "si_pdf"]:
        if col not in df.columns:
            df[col] = np.nan

    has_main = filled_series(df["main_pdf"])
    has_si = filled_series(df["si_pdf"])

    both = has_main & has_si
    only_main = has_main & ~has_si
    only_si = ~has_main & has_si
    neither = ~has_main & ~has_si

    print_header("PDF availability counts")
    print(f"Have value in main_pdf: {int(has_main.sum())}")
    print(f"Have value in si_pdf: {int(has_si.sum())}")
    print(f"Have both: {int(both.sum())}")
    print(f"Only main not si: {int(only_main.sum())}")
    print(f"Only si not main: {int(only_si.sum())}")
    print(f"Neither: {int(neither.sum())}")

    df = df[~neither].copy()
    print(f"After dropping rows with neither main_pdf nor si_pdf, rows left: {len(df)}")

    col_atof = "article_trial_or_failure"
    if col_atof not in df.columns:
        df[col_atof] = np.nan

    valnorm = df[col_atof].apply(safe_lower)
    keep_atof = valnorm.isin({"yes", "no"})
    print_header("article_trial_or_failure filter")
    print(f"Rows total before filter: {len(df)}")
    print(f"Dropping rows where '{col_atof}' is neither yes nor no: {int((~keep_atof).sum())}")
    df = df[keep_atof].copy()
    print(f"Rows left: {len(df)}")

    required_cols = ["metal_1", "linker_1", "solvent_main", "solvent_main_abbr"]
    for c in required_cols:
        if c not in df.columns:
            df[c] = np.nan

    mask_required = filled_series(df["metal_1"]) & filled_series(df["linker_1"]) & filled_series(df["solvent_main"]) & filled_series(df["solvent_main_abbr"])
    print_header("Drop rows with required empties")
    print(f"Dropping rows where any of {required_cols} is empty: {int((~mask_required).sum())}")
    df = df[mask_required].copy()
    print(f"Rows left: {len(df)}")

    if "crystal_code" not in df.columns:
        df["crystal_code"] = np.nan
    before = df["crystal_code"].fillna("")
    df["crystal_code"], _flags = _split_pairs(df["crystal_code"].apply(extract_digits_after_ccdc))
    df["crystal_code"] = pd.Series(df["crystal_code"]).astype(str).str.strip()
    print_header("crystal_code cleaned")
    print(f"crystal_code changed: {count_changes(before, df['crystal_code'])}")

    for lk in ["linker_1", "linker_2", "linker_3"]:
        if lk in df.columns:
            before = df[lk].fillna("")
            df[lk], _flags = _split_pairs(df[lk].apply(remove_linker_trailing_parens))
            df[lk] = pd.Series(df[lk]).astype(str).str.strip()
            print(f"{lk} trailing parens removed: {count_changes(before, df[lk])}")

    # Linker aliases

    print_header("Linker deep clean: synonym merge")

    def _norm_linker_key(s: str) -> str:
        if not is_filled(s):
            return ""
        s = str(s)
        s = s.replace("′", "'").replace("’", "'").replace("‘", "'")
        s = s.replace("–", "-").replace("—", "-").replace("−", "-")
        s = re.sub(r"\s+", " ", s).strip().lower()
        s = re.sub(r"\s*-\s*", "-", s)
        s = re.sub(r"\s*'\s*", "'", s)
        s = re.sub(r"\(\s*", "(", s)
        s = re.sub(r"\s*\)", ")", s)
        return s

    linker_map = {
        "terephthalic acid": "terephthalic acid",
        "benzene-1,4-dicarboxylic acid": "terephthalic acid",
        "1,4-benzenedicarboxylic acid": "terephthalic acid",
        "p-phthalic acid": "terephthalic acid",
        "bdc": "terephthalic acid",

        "2-aminoterephthalic acid": "2-aminoterephthalic acid",
        "2-amino-1,4-benzenedicarboxylic acid": "2-aminoterephthalic acid",
        "nh2-bdc": "2-aminoterephthalic acid",

        "h3btb": "1,3,5-Tris(4-carboxyphenyl)benzene",

        "1,3,5-benzenetricarboxylic acid": "benzene-1,3,5-tricarboxylic acid",
        "benzene-1,3,5-tricarboxylic acid": "benzene-1,3,5-tricarboxylic acid",
        "trimesic acid": "benzene-1,3,5-tricarboxylic acid",
        "btc": "benzene-1,3,5-tricarboxylic acid",

        "isophthalic acid": "isophthalic acid",
        "benzene-1,3-dicarboxylic acid": "isophthalic acid",
        "1,3-benzenedicarboxylic acid": "isophthalic acid",

        "1,4-naphthalenedicarboxylic acid": "1,4-naphthalenedicarboxylic acid",
        "naphthalene-1,4-dicarboxylic acid": "1,4-naphthalenedicarboxylic acid",
        "2,6-naphthalenedicarboxylic acid": "2,6-naphthalenedicarboxylic acid",
        "naphthalene-2,6-dicarboxylic acid": "2,6-naphthalenedicarboxylic acid",

        "2,5-pyridinedicarboxylic acid": "2,5-pyridinedicarboxylic acid",
        "pyridine-2,5-dicarboxylic acid": "2,5-pyridinedicarboxylic acid",
        "2,5-thiophenedicarboxylic acid": "2,5-thiophenedicarboxylic acid",
        "thiophene-2,5-dicarboxylic acid": "2,5-thiophenedicarboxylic acid",

        "tetrafluoroterephthalic acid": "tetrafluoroterephthalic acid",
        "2,3,5,6-tetrafluoro-1,4-benzenedicarboxylic acid": "tetrafluoroterephthalic acid",

        "biphenyl-4,4'-dicarboxylic acid": "biphenyl-4,4'-dicarboxylic acid",
        "biphenyl-4,4′-dicarboxylic acid": "biphenyl-4,4'-dicarboxylic acid",
        "4,4'-biphenyldicarboxylic acid": "biphenyl-4,4'-dicarboxylic acid",
        "4,4′-biphenyldicarboxylic acid": "biphenyl-4,4'-dicarboxylic acid",
        "bpdc": "biphenyl-4,4'-dicarboxylic acid",

        "4,4'-bipyridine": "4,4'-bipyridine",
        "4,4′-bipyridine": "4,4'-bipyridine",

        "4,4'-oxybis(benzoic acid)": "4,4'-oxybis(benzoic acid)",
        "4,4′-oxybis(benzoic acid)": "4,4'-oxybis(benzoic acid)",
        "4,4'-sulfonyldibenzoic acid": "4,4'-sulfonyldibenzoic acid",
        "4,4′-sulfonyldibenzoic acid": "4,4'-sulfonyldibenzoic acid",
        "2-methylimidazole": "2-methylimidazole",
        "2-methyl imidazole": "2-methylimidazole",
        "1,4-diazabicyclo[2.2.2]octane": "1,4-diazabicyclo[2.2.2]octane",
        "dabco": "1,4-diazabicyclo[2.2.2]octane",
        "tetrakis(4-carboxyphenyl)porphyrin": "tetrakis(4-carboxyphenyl)porphyrin",
        "tcpp": "tetrakis(4-carboxyphenyl)porphyrin",
        "1,3-bis(4-pyridyl)propane": "1,3-bis(4-pyridyl)propane",
        "bpp": "1,3-bis(4-pyridyl)propane",
        "1,4-bis(imidazol-1-ylmethyl)benzene": "1,4-bis(imidazol-1-ylmethyl)benzene",
        "bimb": "1,4-bis(imidazol-1-ylmethyl)benzene",
        "2,5-dihydroxyterephthalic acid": "2,5-dihydroxyterephthalic acid",
        "2,5-dihydroxy-1,4-benzenedicarboxylic acid": "2,5-dihydroxyterephthalic acid",
        "2-nitroterephthalic acid": "2-nitroterephthalic acid",
        "2-nitro-1,4-benzenedicarboxylic acid": "2-nitroterephthalic acid",
            "4-bpmp": "bis(pyridylmethyl)piperazine"
    }

    def canon_linker(val):
        if not is_filled(val):
            return val
        s = str(val).strip()
        s, _ = remove_linker_trailing_parens(s) 

        
        key = _norm_linker_key(s)

        if key in linker_map:
            return linker_map[key]

        if re.search(r"\bbenzene[-\s]?1,4[-\s]?dicarboxylic acid\b", key) or re.search(r"\b1,4[-\s]?benzenedicarboxylic acid\b", key):
            return "terephthalic acid"
        if re.search(r"\bbenzene[-\s]?1,3,5[-\s]?tricarboxylic acid\b", key) or "1,3,5-benzenetricarboxylic acid" in key:
            return "benzene-1,3,5-tricarboxylic acid"
        if re.search(r"\bbenzene[-\s]?1,3[-\s]?dicarboxylic acid\b", key) or "1,3-benzenedicarboxylic acid" in key:
            return "isophthalic acid"
        if re.search(r"\bnaphthalene[-\s]?1,4[-\s]?dicarboxylic acid\b", key):
            return "1,4-naphthalenedicarboxylic acid"
        if re.search(r"\bnaphthalene[-\s]?2,6[-\s]?dicarboxylic acid\b", key):
            return "2,6-naphthalenedicarboxylic acid"
        if re.search(r"\bpyridine[-\s]?2,5[-\s]?dicarboxylic acid\b", key):
            return "2,5-pyridinedicarboxylic acid"
        if re.search(r"\bthiophene[-\s]?2,5[-\s]?dicarboxylic acid\b", key):
            return "2,5-thiophenedicarboxylic acid"
        if "4,4'-bipyridine" in key or "4,4′-bipyridine" in key:
            return "4,4'-bipyridine"
        if "biphenyl-4,4'-dicarboxylic acid" in key or "4,4'-biphenyldicarboxylic acid" in key or "4,4′-biphenyldicarboxylic acid" in key:
            return "biphenyl-4,4'-dicarboxylic acid"

        return re.sub(r"\s+", " ", s).strip()

    for lk in ["linker_1", "linker_2", "linker_3"]:
        if lk in df.columns:
            before = df[lk].fillna("")
            df[lk] = df[lk].apply(canon_linker).astype(str).str.strip()
            print(f"{lk}: synonym merge changes: {count_changes(before, df[lk])}")
        
        
    # Reaction conditions
    for col in ["temperature_c", "temperature_c_text"]:
        if col not in df.columns:
            df[col] = np.nan

    txt = df["temperature_c_text"].astype(str)
    needs_25 = (~filled_series(df["temperature_c"])) & (
        txt.str.contains(r"\bRT\b", case=True, na=False) | txt.str.contains("room temperature", case=False, na=False)
    )
    df.loc[needs_25, "temperature_c"] = "25"

    drop_temp_text = txt.str.contains("microwave", case=False, na=False) | \
                     txt.str.contains("evaporation", case=False, na=False) | \
                     txt.str.contains("slow", case=False, na=False)
    print_header("temperature_c cleaning")
    print(f"Rows to drop due to temperature_c_text containing microwave or evaporation or slow: {int(drop_temp_text.sum())}")
    df = df[~drop_temp_text].copy()

    still_empty_temp = ~filled_series(df["temperature_c"])
    print(f"Dropping rows with empty temperature_c after filling: {int(still_empty_temp.sum())}")
    df = df[~still_empty_temp].copy()
    print(f"Rows left after temperature filters: {len(df)}")

    for col in ["time_h", "time_text"]:
        if col not in df.columns:
            df[col] = np.nan
    before = df["time_h"].fillna("")
    df["time_h"] = [normalize_time_hours(value, text) for value, text in zip(df["time_h"], df["time_text"])]
    print(f"time_h filled from duration text: {count_changes(before, df['time_h'].fillna(''))}")

    metal_cols = ["metal_1", "metal_2", "metal_3"]
    for mc in metal_cols:
        if mc not in df.columns:
            df[mc] = np.nan

    for mc in metal_cols:
        before = df[mc].fillna("")
        df[mc], _flags = _split_pairs(df[mc].apply(normalize_x_to_middle_dot))
        df[mc] = pd.Series(df[mc])
        print(f"{mc}: replaced ' × ' with '·' in {count_changes(before, df[mc].fillna(''))} rows")

    for mc in metal_cols:
        before = df[mc].fillna("")
        new_vals = []
        changed_count = 0

        for v in df[mc]:
            nv, ch = strip_trailing_parens(v, keep_when="(anhydrous)")
            new_vals.append("" if not is_filled(nv) else str(nv).strip())
            changed_count += int(ch)

        # assign by position, not by a default-index Series
        df[mc] = new_vals

        print(f"{mc}: trailing parentheses handled in {changed_count} rows")
    
    

    # Precursor aliases
    metal_map = {
        "zrcl4": "ZrCl4",
        "zirconium tetrachloride": "ZrCl4",
        "zrocl2·8h2o": "ZrOCl2·8H2O",
        "zrocl2.8h2o": "ZrOCl2·8H2O",
        "alcl3·6h2o": "AlCl3·6H2O",
        "alcl3.6h2o": "AlCl3·6H2O",
        "aluminium nitrate nonahydrate": "Al(NO3)3·9H2O",
        "fecl3·6h2o": "FeCl3·6H2O",
        "iron(iii) chloride hexahydrate": "FeCl3·6H2O",
        "iron powder": "Fe",
        "zinc nitrate hexahydrate": "Zn(NO3)2·6H2O",
        "cu(no3)2·h2o": "Cu(NO3)2·H2O",
        "cu(no3)2×h2o": "Cu(NO3)2·H2O",
        "copper(ii) nitrate dihydrate (2.5-hydrate)": "Cu(NO3)2·2.5H2O",
        "indium(iii) nitrate tetrahydrate-hemihydrate": "In(NO3)3·4.5H2O",
        "gadolinium(iii) hydroxide": "Gd(OH)3",
        "dysprosium(iii) hydroxide": "Dy(OH)3",
        "holmium(iii) hydroxide": "Ho(OH)3",
        "erbium(iii) hydroxide": "Er(OH)3",
        "tio(acac)2": "TiO(acac)2",
        "ti(i-propoxide)4": "Ti(iPrO)4",
        "ti(ipro)4": "Ti(iPrO)4",
        "tii(pro)4": "Ti(iPrO)4",
    }

    def canon_metal(val):
        if not is_filled(val):
            return val
        s = str(val).strip()
        s_norm = s.replace(" × ", "·")
        s_norm = re.sub(r"\s+", " ", s_norm).strip()
        key = s_norm.lower()
        if key in metal_map:
            return metal_map[key]
        key2 = key.replace("·", ".")
        if key2 in metal_map:
            return metal_map[key2]
        return s_norm

    for mc in metal_cols:
        before = df[mc].fillna("")
        df[mc] = df[mc].apply(canon_metal).astype(str).str.strip()
        print(f"{mc}: standardized entries changed: {count_changes(before, df[mc])}")

    for mc in metal_cols:
        before = df[mc].fillna("")
        df[mc] = df[mc].str.replace(r"\s*×\s*", "·", regex=True)
        print(f"{mc}: final '×' to '·' normalization count: {count_changes(before, df[mc].fillna(''))}")

    
    if "pore_diameter_A" in df.columns:
        pore_vals = pd.to_numeric(df["pore_diameter_A"], errors="coerce")
        mean_val = pore_vals.dropna().mean()
        if not np.isnan(mean_val):
            df.loc[pore_vals > 2 * mean_val, "pore_diameter_A"] = ""
    
    if "topology_code" not in df.columns:
        df["topology_code"] = np.nan

    topo = df["topology_code"].fillna("").astype(str).str.strip()


    valid_topology_pattern = r"^[A-Za-z]{3}(-[A-Za-z])?$"
    invalid_mask = ~topo.str.match(valid_topology_pattern)

    invalid_examples = topo[invalid_mask].replace("", np.nan).dropna().unique()
    print_header("topology_code cleanup")
    print(f"Total rows checked: {len(df)}")
    print(f"Entries with invalid (non-three-letter) topology_code: {invalid_mask.sum()}")

    if len(invalid_examples) > 0:
        print("Examples of removed topology_code values:")
        print(", ".join(invalid_examples[:10]))
    else:
        print("No invalid topology_code values found.")

    df.loc[invalid_mask, "topology_code"] = ""    

    
    
    # Summary statistics
    print_header("Summary after initial curation and filtering")

    if "doi" not in df.columns:
        df["doi"] = np.nan

    papers_left = df["doi"].dropna().astype(str).str.strip().replace("", np.nan).dropna().nunique()
    rows_left = len(df)
    print(f"Papers left (unique doi): {papers_left}")
    print(f"Rows left: {rows_left}")

    yes_articles = df.loc[df[col_atof].str.strip().str.lower() == "yes", "doi"].dropna().astype(str).str.strip().nunique()
    print(f"Articles with article_trial_or_failure == yes (unique doi): {yes_articles}")



    
    
    def print_uniques_and_top(df, cols, title):
        print_header(title)
        for c in cols:
            if c in df.columns:
                series = df[c].dropna().astype(str).str.strip()
                series = series[series != ""]
                u = series.nunique()
                print(f"{c}: unique values = {u}")
                vc = series.value_counts().head(10)
                if len(vc) > 0:
                    print("Top 10:")
                    print(vc.to_string())
                else:
                    print("Top 10: none")
            else:
                print(f"{c}: column not found")

    print_uniques_and_top(df, ["metal_1", "metal_2", "metal_3"], "Unique metals")
    print_uniques_and_top(df, ["linker_1", "linker_2", "linker_3"], "Unique linkers")
    print_uniques_and_top(df, ["modulator_1", "modulator_2", "modulator_3"], "Unique modulators")
    print_uniques_and_top(df, ["solvent_main_abbr"], "Unique solvent_main_abbr")
    print_uniques_and_top(df, ["temperature_c"], "Unique temperature_c")
    print_uniques_and_top(df, ["time_h"], "Unique time_h")
    print_uniques_and_top(df, ["topology_code"], "Unique topology_code")

    def histogram_and_count(df, col, title):
        print_header(f"{title} distribution")
        series = df[col] if col in df.columns else pd.Series(dtype=str)
        nonempty = series.dropna().astype(str).str.strip()
        nonempty = nonempty[nonempty != ""]
        vals = pd.to_numeric(nonempty, errors="coerce")
        count_nonnull = int(vals.notna().sum())
        print(f"{col}: numeric non empty count = {count_nonnull}")
        if count_nonnull > 0 and plot_dir is not None:
            import matplotlib.pyplot as plt
            plt.figure()
            vals.dropna().astype(float).plot(kind="hist", bins=20, title=title)
            plt.xlabel(col)
            plt.ylabel("Count")
            plt.savefig(Path(plot_dir) / f"{col}.png", bbox_inches="tight")
            plt.close()
        return count_nonnull

    _ = histogram_and_count(df, "pore_diameter_A", "Pore diameter (Å)")
    _ = histogram_and_count(df, "BET_surface_area_m2g", "BET surface area (m²/g)")
    _ = histogram_and_count(df, "tga_decomposition_temp_c", "TGA decomposition temp (°C)")


    print_header("Topology report")

    topo_norm = (
        df["topology_code"]
        .astype(str)
        .str.strip()
    )
    topo_nonempty = topo_norm[topo_norm != ""]
    topo_counts = topo_nonempty.str.lower().value_counts()

    print(f"Non-empty topology_code rows: {int(topo_counts.sum())}")
    print(f"Unique topology codes (case-insensitive): {int(topo_counts.size)}")

    print("Top 10 topology codes:")
    print(topo_counts.head(10).to_string())

    def stability_counts(col):
        if col not in df.columns:
            print(f"{col}: column not found")
            return
        s = df[col].apply(safe_lower)
        s = s.replace("", np.nan)
        total_yes = int((s == "yes").sum())
        total_no = int((s == "no").sum())
        total_not_reported = int((s == "not_reported").sum())
        total_empty = int(s.isna().sum())
        print_header(f"{col} counts")
        print(f"yes: {total_yes}")
        print(f"no: {total_no}")
        print(f"not_reported: {total_not_reported}")
        print(f"empty: {total_empty}")
        vc = s.value_counts(dropna=False).head(10)
        print("Top 10 values:")
        print(vc.to_string())

    stability_counts("air_stable")
    stability_counts("water_stable")

    df = df.fillna("")

    df.to_csv(out_path, index=False, encoding="utf-8-sig")

    print_header(f"Wrote processed CSV to {out_path.name}")
    return df


def clean_negative(input_path, output_path, *, plot_dir=None):
    """Apply the initial stage and write the resulting CSV."""
    from pathlib import Path
    input_path, output_path = Path(input_path), Path(output_path)
    in_path = IN = IN_PATH = INOUT = input_path
    out_path = OUT = OUT_PATH = output_path
    if plot_dir is not None:
        Path(plot_dir).mkdir(parents=True, exist_ok=True)
    def _split_pairs(values):
        # Empty selections still produce a valid, header-only table.
        return tuple(zip(*values)) if len(values) else ([], [])

    import pandas as pd
    import numpy as np
    import re
    from collections import Counter
    from pathlib import Path






    def is_filled(x):
        if x is None:
            return False
        if isinstance(x, float) and np.isnan(x):
            return False
        s = str(x).strip()
        return s != "" and s.lower() not in {"nan", "none"}

    def filled_series(s):
        return s.apply(is_filled).astype(bool)

    def count_changes(before, after):
        return int((before.astype(str) != after.astype(str)).sum())

    def print_header(msg):
        print("\n" + "=" * 80)
        print(msg)
        print("=" * 80)

    def safe_lower(x):
        try:
            return str(x).strip().lower()
        except Exception:
            return ""

    def strip_trailing_parens(val, keep_when="(anhydrous)"):
        """Remove a trailing ' ( ... )' only if it is not the allowed exception.
           If the trailing parens looks like a formula, keep only the inside.
           Returns new_val, changed_flag
        """
        if not is_filled(val):
            return val, False
        s = str(val).strip()
        m = re.search(r"\s\(([^)]*)\)\s*$", s)
        if not m:
            return s, False
        inside = m.group(1).strip()
        if keep_when and s.endswith(f" {keep_when}"):
            return s, False
        # Prefer a formula inside parentheses.
        if re.fullmatch(r"[A-Za-z0-9·\[\]\(\)]+", inside):
            return inside, True
        new_s = re.sub(r"\s\([^)]*\)\s*$", "", s)
        return new_s, new_s != s

    def remove_linker_trailing_parens(val):
        """For linker names like 'salicylic acid (H2L1)' remove trailing ' (H2L1)'"""
        if not is_filled(val):
            return val, False
        s = str(val).strip()
        new_s = re.sub(r"\s\([^)]*\)\s*$", "", s)
        return new_s, new_s != s

    def normalize_x_to_middle_dot(s):
        if not is_filled(s):
            return s, False
        new_s = str(s).replace(" × ", "·")
        return new_s, new_s != s

    def extract_digits_after_ccdc(val):
        """For crystal_code: if contains 'CCDC', keep the digits; else if mixed, keep digits only."""
        if not is_filled(val):
            return val, False
        s = str(val).strip()
        if "CCDC" in s.upper():
            digits = "".join(re.findall(r"\d+", s))
            return digits, s != digits
        if re.search(r"[A-Za-z]", s):
            digits = "".join(re.findall(r"\d+", s))
            return (digits if digits != "" else s), digits != s
        return s, False

    def coerce_numeric(series):
        return pd.to_numeric(series, errors="coerce")

    def _reset(df, why):
        """Reset index after a filter to prevent alignment bugs between columns."""
        df = df.reset_index(drop=True)
        assert df.index.equals(pd.RangeIndex(len(df))), f"Index is not contiguous after: {why}"
        return df

    if not in_path.exists():
        raise FileNotFoundError(f"{in_path.name} not found")

    df = pd.read_csv(in_path, dtype=str, encoding="utf-8")
    print_header(f"Loaded {in_path.name}")
    print(f"Total rows: {len(df)}")

    # Document availability
    for col in ["main_pdf", "si_pdf"]:
        if col not in df.columns:
            df[col] = np.nan

    has_main = filled_series(df["main_pdf"])
    has_si = filled_series(df["si_pdf"])

    both = has_main & has_si
    only_main = has_main & ~has_si
    only_si = ~has_main & has_si
    neither = ~has_main & ~has_si

    print_header("PDF availability counts")
    print(f"Have value in main_pdf: {int(has_main.sum())}")
    print(f"Have value in si_pdf: {int(has_si.sum())}")
    print(f"Have both: {int(both.sum())}")
    print(f"Only main not si: {int(only_main.sum())}")
    print(f"Only si not main: {int(only_si.sum())}")
    print(f"Neither: {int(neither.sum())}")

    df = df[~neither].copy()
    df = _reset(df, "drop rows with neither main_pdf nor si_pdf")

    col_atof = "article_trial_or_failure"
    if col_atof not in df.columns:
        df[col_atof] = np.nan

    valnorm = df[col_atof].apply(safe_lower)
    keep_atof = valnorm.isin({"yes", "no"})
    print_header("article_trial_or_failure filter")
    print(f"Rows total before filter: {len(df)}")
    print(f"Dropping rows where '{col_atof}' is neither yes nor no: {int((~keep_atof).sum())}")
    df = df[keep_atof].copy()
    df = _reset(df, "article_trial_or_failure yes/no only")
    print(f"Rows left: {len(df)}")

    required_cols = ["metal_1", "linker_1", "solvent_main", "solvent_main_abbr"]
    for c in required_cols:
        if c not in df.columns:
            df[c] = np.nan

    mask_required = filled_series(df["metal_1"]) & filled_series(df["linker_1"]) & filled_series(df["solvent_main"]) & filled_series(df["solvent_main_abbr"])
    print_header("Drop rows with required empties")
    print(f"Dropping rows where any of {required_cols} is empty: {int((~mask_required).sum())}")
    df = df[mask_required].copy()
    df = _reset(df, "required columns nonempty")
    print(f"Rows left: {len(df)}")

    if "crystal_code" not in df.columns:
        df["crystal_code"] = np.nan
    before = df["crystal_code"].fillna("")
    new_vals, _flags = _split_pairs(df["crystal_code"].apply(extract_digits_after_ccdc))
    df["crystal_code"] = pd.Series(new_vals, index=df.index).astype(str).str.strip()
    print_header("crystal_code cleaned")
    print(f"crystal_code changed: {count_changes(before, df['crystal_code'])}")

    for lk in ["linker_1", "linker_2", "linker_3"]:
        if lk in df.columns:
            before = df[lk].fillna("")
            vals, _flags = _split_pairs(df[lk].apply(remove_linker_trailing_parens))
            df[lk] = pd.Series(vals, index=df.index).astype(str).str.strip()
            print(f"{lk} trailing parens removed: {count_changes(before, df[lk])}")

    # Linker aliases
    print_header("Linker deep clean: synonym merge")

    def _norm_linker_key(s: str) -> str:
        if not is_filled(s):
            return ""
        s = str(s)
        s = s.replace("′", "'").replace("’", "'").replace("‘", "'")
        s = s.replace("–", "-").replace("—", "-").replace("−", "-")
        s = re.sub(r"\s+", " ", s).strip().lower()
        s = re.sub(r"\s*-\s*", "-", s)
        s = re.sub(r"\s*'\s*", "'", s)
        s = re.sub(r"\(\s*", "(", s)
        s = re.sub(r"\s*\)", ")", s)
        return s

    linker_map = {
        "terephthalic acid": "terephthalic acid",
        "benzene-1,4-dicarboxylic acid": "terephthalic acid",
        "1,4-benzenedicarboxylic acid": "terephthalic acid",
        "p-phthalic acid": "terephthalic acid",
        "bdc": "terephthalic acid",

        "2-aminoterephthalic acid": "2-aminoterephthalic acid",
        "2-amino-1,4-benzenedicarboxylic acid": "2-aminoterephthalic acid",
        "nh2-bdc": "2-aminoterephthalic acid",

        "h3btb": "1,3,5-Tris(4-carboxyphenyl)benzene",

        "1,3,5-benzenetricarboxylic acid": "benzene-1,3,5-tricarboxylic acid",
        "benzene-1,3,5-tricarboxylic acid": "benzene-1,3,5-tricarboxylic acid",
        "trimesic acid": "benzene-1,3,5-tricarboxylic acid",
        "btc": "benzene-1,3,5-tricarboxylic acid",

        "isophthalic acid": "isophthalic acid",
        "benzene-1,3-dicarboxylic acid": "isophthalic acid",
        "1,3-benzenedicarboxylic acid": "isophthalic acid",

        "1,4-naphthalenedicarboxylic acid": "1,4-naphthalenedicarboxylic acid",
        "naphthalene-1,4-dicarboxylic acid": "1,4-naphthalenedicarboxylic acid",
        "2,6-naphthalenedicarboxylic acid": "2,6-naphthalenedicarboxylic acid",
        "naphthalene-2,6-dicarboxylic acid": "2,6-naphthalenedicarboxylic acid",

        "2,5-pyridinedicarboxylic acid": "2,5-pyridinedicarboxylic acid",
        "pyridine-2,5-dicarboxylic acid": "2,5-pyridinedicarboxylic acid",
        "2,5-thiophenedicarboxylic acid": "2,5-thiophenedicarboxylic acid",
        "thiophene-2,5-dicarboxylic acid": "2,5-thiophenedicarboxylic acid",

        "tetrafluoroterephthalic acid": "tetrafluoroterephthalic acid",
        "2,3,5,6-tetrafluoro-1,4-benzenedicarboxylic acid": "tetrafluoroterephthalic acid",

        "biphenyl-4,4'-dicarboxylic acid": "biphenyl-4,4'-dicarboxylic acid",
        "biphenyl-4,4′-dicarboxylic acid": "biphenyl-4,4'-dicarboxylic acid",
        "4,4'-biphenyldicarboxylic acid": "biphenyl-4,4'-dicarboxylic acid",
        "4,4′-biphenyldicarboxylic acid": "biphenyl-4,4'-dicarboxylic acid",
        "bpdc": "biphenyl-4,4'-dicarboxylic acid",

        "4,4'-bipyridine": "4,4'-bipyridine",
        "4,4′-bipyridine": "4,4'-bipyridine",

        "4,4'-oxybis(benzoic acid)": "4,4'-oxybis(benzoic acid)",
        "4,4′-oxybis(benzoic acid)": "4,4'-oxybis(benzoic acid)",
        "4,4'-sulfonyldibenzoic acid": "4,4'-sulfonyldibenzoic acid",
        "4,4′-sulfonyldibenzoic acid": "4,4'-sulfonyldibenzoic acid",
        "2-methylimidazole": "2-methylimidazole",
        "2-methyl imidazole": "2-methylimidazole",
        "1,4-diazabicyclo[2.2.2]octane": "1,4-diazabicyclo[2.2.2]octane",
        "dabco": "1,4-diazabicyclo[2.2.2]octane",
        "tetrakis(4-carboxyphenyl)porphyrin": "tetrakis(4-carboxyphenyl)porphyrin",
        "tcpp": "tetrakis(4-carboxyphenyl)porphyrin",
        "1,3-bis(4-pyridyl)propane": "1,3-bis(4-pyridyl)propane",
        "bpp": "1,3-bis(4-pyridyl)propane",
        "1,4-bis(imidazol-1-ylmethyl)benzene": "1,4-bis(imidazol-1-ylmethyl)benzene",
        "bimb": "1,4-bis(imidazol-1-ylmethyl)benzene",
        "2,5-dihydroxyterephthalic acid": "2,5-dihydroxyterephthalic acid",
        "2,5-dihydroxy-1,4-benzenedicarboxylic acid": "2,5-dihydroxyterephthalic acid",
        "2-nitroterephthalic acid": "2-nitroterephthalic acid",
        "2-nitro-1,4-benzenedicarboxylic acid": "2-nitroterephthalic acid",
        "4-bpmp": "bis(pyridylmethyl)piperazine"
    }

    def canon_linker(val):
        if not is_filled(val):
            return val
        s = str(val).strip()
        s, _ = remove_linker_trailing_parens(s)
        key = _norm_linker_key(s)

        if key in linker_map:
            return linker_map[key]

        if re.search(r"\bbenzene[-\s]?1,4[-\s]?dicarboxylic acid\b", key) or re.search(r"\b1,4[-\s]?benzenedicarboxylic acid\b", key):
            return "terephthalic acid"
        if re.search(r"\bbenzene[-\s]?1,3,5[-\s]?tricarboxylic acid\b", key) or "1,3,5-benzenetricarboxylic acid" in key:
            return "benzene-1,3,5-tricarboxylic acid"
        if re.search(r"\bbenzene[-\s]?1,3[-\s]?dicarboxylic acid\b", key) or "1,3-benzenedicarboxylic acid" in key:
            return "isophthalic acid"
        if re.search(r"\bnaphthalene[-\s]?1,4[-\s]?dicarboxylic acid\b", key):
            return "1,4-naphthalenedicarboxylic acid"
        if re.search(r"\bnaphthalene[-\s]?2,6[-\s]?dicarboxylic acid\b", key):
            return "2,6-naphthalenedicarboxylic acid"
        if re.search(r"\bpyridine[-\s]?2,5[-\s]?dicarboxylic acid\b", key):
            return "2,5-pyridinedicarboxylic acid"
        if re.search(r"\bthiophene[-\s]?2,5[-\s]?dicarboxylic acid\b", key):
            return "2,5-thiophenedicarboxylic acid"
        if "4,4'-bipyridine" in key or "4,4′-bipyridine" in key:
            return "4,4'-bipyridine"
        if "biphenyl-4,4'-dicarboxylic acid" in key or "4,4'-biphenyldicarboxylic acid" in key or "4,4′-biphenyldicarboxylic acid" in key:
            return "biphenyl-4,4'-dicarboxylic acid"

        return re.sub(r"\s+", " ", s).strip()

    for lk in ["linker_1", "linker_2", "linker_3"]:
        if lk in df.columns:
            before = df[lk].fillna("")
            df[lk] = df[lk].apply(canon_linker).astype(str).str.strip()
            print(f"{lk}: synonym merge changes: {count_changes(before, df[lk])}")

    # Reaction conditions
    for col in ["temperature_c", "temperature_c_text"]:
        if col not in df.columns:
            df[col] = np.nan

    txt = df["temperature_c_text"].astype(str)
    needs_25 = (~filled_series(df["temperature_c"])) & (
        txt.str.contains(r"\bRT\b", case=True, na=False) | txt.str.contains("room temperature", case=False, na=False)
    )
    df.loc[needs_25, "temperature_c"] = "25"

    # Slow cooling is eligible in this branch.

    drop_temp_text = txt.str.contains(r"\bmicrowave\b", case=False, na=False) | \
                     txt.str.contains(r"\bevaporation\b", case=False, na=False) | \
                     txt.str.contains(r"\bslow evaporation\b|\bslow diffusion\b", case=False, na=False)

    print_header("temperature_c cleaning")
    print(f"Rows to drop due to temperature_c_text containing microwave or (slow) evaporation or slow diffusion: {int(drop_temp_text.sum())}")
    df = df[~drop_temp_text].copy()
    df = _reset(df, "temperature text screen")

    still_empty_temp = ~filled_series(df["temperature_c"])
    print(f"Dropping rows with empty temperature_c after filling: {int(still_empty_temp.sum())}")
    df = df[~still_empty_temp].copy()
    df = _reset(df, "drop rows with empty temperature_c")
    print(f"Rows left after temperature filters: {len(df)}")

    for col in ["time_h", "time_text"]:
        if col not in df.columns:
            df[col] = np.nan
    before = df["time_h"].fillna("")
    df["time_h"] = [normalize_time_hours(value, text) for value, text in zip(df["time_h"], df["time_text"])]
    print(f"time_h filled from duration text: {count_changes(before, df['time_h'].fillna(''))}")

    metal_cols = ["metal_1", "metal_2", "metal_3"]
    for mc in metal_cols:
        if mc not in df.columns:
            df[mc] = np.nan

    for mc in metal_cols:
        before = df[mc].fillna("").astype(str)
        after_list = [normalize_x_to_middle_dot(v)[0] for v in df[mc]]
        after_series = pd.Series(after_list, index=df.index)
        df[mc] = after_series
        print(f"{mc}: replaced ' × ' with '·' in {count_changes(before, after_series.fillna(''))} rows")

    for mc in metal_cols:
        before = df[mc].fillna("").astype(str)
        new_vals = []
        for v in df[mc]:
            nv, _ch = strip_trailing_parens(v, keep_when="(anhydrous)")
            new_vals.append(nv)
        df[mc] = pd.Series(new_vals, index=df.index).astype(str).str.strip()
        print(f"{mc}: trailing parentheses handled in {count_changes(before, df[mc].fillna(''))} rows")

    # Precursor aliases
    metal_map = {
        "zrcl4": "ZrCl4",
        "zirconium tetrachloride": "ZrCl4",
        "zrocl2·8h2o": "ZrOCl2·8H2O",
        "zrocl2.8h2o": "ZrOCl2·8H2O",
        "alcl3·6h2o": "AlCl3·6H2O",
        "alcl3.6h2o": "AlCl3·6H2O",
        "aluminium nitrate nonahydrate": "Al(NO3)3·9H2O",
        "fecl3·6h2o": "FeCl3·6H2O",
        "iron(iii) chloride hexahydrate": "FeCl3·6H2O",
        "iron powder": "Fe",
        "zinc nitrate hexahydrate": "Zn(NO3)2·6H2O",
        "cu(no3)2·h2o": "Cu(NO3)2·H2O",
        "cu(no3)2×h2o": "Cu(NO3)2·H2O",
        "copper(ii) nitrate dihydrate (2.5-hydrate)": "Cu(NO3)2·2.5H2O",
        "indium(iii) nitrate tetrahydrate-hemihydrate": "In(NO3)3·4.5H2O",
        "gadolinium(iii) hydroxide": "Gd(OH)3",
        "dysprosium(iii) hydroxide": "Dy(OH)3",
        "holmium(iii) hydroxide": "Ho(OH)3",
        "erbium(iii) hydroxide": "Er(OH)3",
        "tio(acac)2": "TiO(acac)2",
        "ti(i-propoxide)4": "Ti(iPrO)4",
        "ti(ipro)4": "Ti(iPrO)4",
        "tii(pro)4": "Ti(iPrO)4",
    }

    def canon_metal(val):
        if not is_filled(val):
            return val
        s = str(val).strip()
        s_norm = s.replace(" × ", "·")
        s_norm = re.sub(r"\s+", " ", s_norm).strip()
        key = s_norm.lower()
        if key in metal_map:
            return metal_map[key]
        key2 = key.replace("·", ".")
        if key2 in metal_map:
            return metal_map[key2]
        return s_norm

    for mc in metal_cols:
        before = df[mc].fillna("").astype(str)
        df[mc] = df[mc].apply(canon_metal).astype(str).str.strip()
        print(f"{mc}: standardized entries changed: {count_changes(before, df[mc])}")

    for mc in metal_cols:
        before = df[mc].fillna("").astype(str)
        df[mc] = df[mc].str.replace(r"\s*×\s*", "·", regex=True)
        print(f"{mc}: final '×' to '·' normalization count: {count_changes(before, df[mc].fillna(''))}")

    # The negative branch allows larger pores.
    if "pore_diameter_A" in df.columns:
        pore_vals = pd.to_numeric(df["pore_diameter_A"], errors="coerce")
        q99 = pore_vals.dropna().quantile(0.99) if pore_vals.notna().any() else np.nan
        if np.isfinite(q99):
            df.loc[pore_vals > q99, "pore_diameter_A"] = ""
        else:
            mean_val = pore_vals.dropna().mean()
            if not np.isnan(mean_val):
                df.loc[pore_vals > 2 * mean_val, "pore_diameter_A"] = ""

    if "topology_code" not in df.columns:
        df["topology_code"] = np.nan

    topo = df["topology_code"].fillna("").astype(str).str.strip()

    valid_topology_pattern = r"^[A-Za-z]{3}(-[A-Za-z])?$"
    invalid_mask = ~topo.str.match(valid_topology_pattern)

    invalid_examples = topo[invalid_mask].replace("", np.nan).dropna().unique()
    print_header("topology_code cleanup")
    print(f"Total rows checked: {len(df)}")
    print(f"Entries with invalid (non-three-letter) topology_code: {invalid_mask.sum()}")

    if len(invalid_examples) > 0:
        print("Examples of removed topology_code values:")
        print(", ".join(invalid_examples[:10]))
    else:
        print("No invalid topology_code values found.")

    df.loc[invalid_mask, "topology_code"] = ""

    # Summary statistics
    print_header("Summary after initial curation and filtering")

    if "doi" not in df.columns:
        df["doi"] = np.nan

    papers_left = df["doi"].dropna().astype(str).str.strip().replace("", np.nan).dropna().nunique()
    rows_left = len(df)
    print(f"Papers left (unique doi): {papers_left}")
    print(f"Rows left: {rows_left}")

    yes_articles = df.loc[df[col_atof].str.strip().str.lower() == "yes", "doi"].dropna().astype(str).str.strip().nunique()
    print(f"Articles with article_trial_or_failure == yes (unique doi): {yes_articles}")

    def print_uniques_and_top(df, cols, title):
        print_header(title)
        for c in cols:
            if c in df.columns:
                series = df[c].dropna().astype(str).str.strip()
                series = series[series != ""]
                u = series.nunique()
                print(f"{c}: unique values = {u}")
                vc = series.value_counts().head(10)
                if len(vc) > 0:
                    print("Top 10:")
                    print(vc.to_string())
                else:
                    print("Top 10: none")
            else:
                print(f"{c}: column not found")

    print_uniques_and_top(df, ["metal_1", "metal_2", "metal_3"], "Unique metals")
    print_uniques_and_top(df, ["linker_1", "linker_2", "linker_3"], "Unique linkers")
    print_uniques_and_top(df, ["modulator_1", "modulator_2", "modulator_3"], "Unique modulators")
    print_uniques_and_top(df, ["solvent_main_abbr"], "Unique solvent_main_abbr")
    print_uniques_and_top(df, ["temperature_c"], "Unique temperature_c")
    print_uniques_and_top(df, ["time_h"], "Unique time_h")
    print_uniques_and_top(df, ["topology_code"], "Unique topology_code")

    def histogram_and_count(df, col, title):
        print_header(f"{title} distribution")
        series = df[col] if col in df.columns else pd.Series(dtype=str)
        nonempty = series.dropna().astype(str).str.strip()
        nonempty = nonempty[nonempty != ""]
        vals = pd.to_numeric(nonempty, errors="coerce")
        count_nonnull = int(vals.notna().sum())
        print(f"{col}: numeric non empty count = {count_nonnull}")
        if count_nonnull > 0 and plot_dir is not None:
            import matplotlib.pyplot as plt
            plt.figure()
            vals.dropna().astype(float).plot(kind="hist", bins=20, title=title)
            plt.xlabel(col)
            plt.ylabel("Count")
            plt.savefig(Path(plot_dir) / f"{col}.png", bbox_inches="tight")
            plt.close()
        return count_nonnull

    _ = histogram_and_count(df, "pore_diameter_A", "Pore diameter (Å)")
    _ = histogram_and_count(df, "BET_surface_area_m2g", "BET surface area (m²/g)")
    _ = histogram_and_count(df, "tga_decomposition_temp_c", "TGA decomposition temp (°C)")

    print_header("Topology report")

    topo_norm = (
        df["topology_code"]
        .astype(str)
        .str.strip()
    )
    topo_nonempty = topo_norm[topo_norm != ""]
    topo_counts = topo_nonempty.str.lower().value_counts()

    print(f"Non-empty topology_code rows: {int(topo_counts.sum())}")
    print(f"Unique topology codes (case-insensitive): {int(topo_counts.size)}")

    print("Top 10 topology codes:")
    print(topo_counts.head(10).to_string())

    def stability_counts(col):
        if col not in df.columns:
            print(f"{col}: column not found")
            return
        s = df[col].apply(safe_lower)
        s = s.replace("", np.nan)
        total_yes = int((s == "yes").sum())
        total_no = int((s == "no").sum())
        total_not_reported = int((s == "not_reported").sum())
        total_empty = int(s.isna().sum())
        print_header(f"{col} counts")
        print(f"yes: {total_yes}")
        print(f"no: {total_no}")
        print(f"not_reported: {total_not_reported}")
        print(f"empty: {total_empty}")
        vc = s.value_counts(dropna=False).head(10)
        print("Top 10 values:")
        print(vc.to_string())

    stability_counts("air_stable")
    stability_counts("water_stable")

    df = df.fillna("")

    df.to_csv(out_path, index=False, encoding="utf-8-sig")

    print_header(f"Wrote processed CSV to {out_path.name}")
    return df
