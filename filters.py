import pandas as pd

def search_filter(df, search_text):
    if search_text:
        mask = df.astype(str).apply(
            lambda col: col.str.contains(
                search_text, case=False, na=False
            )
        ).any(axis=1)
        return df[mask]

    return df