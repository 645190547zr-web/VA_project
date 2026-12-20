from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOADINGS_FILE = PROJECT_ROOT / "outputs" / "pca_loadings.csv"

df = pd.read_csv(LOADINGS_FILE)
df.columns = df.columns.str.strip().str.lower()

# Compare the absolute magnitudes of component loadings
df["abs_pc1"] = df["pc1_loading"].abs()
df["abs_pc2"] = df["pc2_loading"].abs()

# Largest PC1 loadings by absolute magnitude
pc1_top = df.sort_values("abs_pc1", ascending=False).copy()

# Largest PC2 loadings by absolute magnitude
pc2_top = df.sort_values("abs_pc2", ascending=False).copy()

print("=== Eight largest absolute PC1 loadings ===")
print(pc1_top[["variable", "pc1_loading"]].head(8).to_string(index=False))

print("\n=== Eight largest absolute PC2 loadings ===")
print(pc2_top[["variable", "pc2_loading"]].head(8).to_string(index=False))

print("\n=== Five most positive PC1 loadings ===")
print(df.sort_values("pc1_loading", ascending=False)[["variable", "pc1_loading"]].head(5).to_string(index=False))

print("\n=== Five lowest PC1 loadings ===")
print(df.sort_values("pc1_loading", ascending=True)[["variable", "pc1_loading"]].head(5).to_string(index=False))

print("\n=== Five most positive PC2 loadings ===")
print(df.sort_values("pc2_loading", ascending=False)[["variable", "pc2_loading"]].head(5).to_string(index=False))

print("\n=== Five lowest PC2 loadings ===")
print(df.sort_values("pc2_loading", ascending=True)[["variable", "pc2_loading"]].head(5).to_string(index=False))
