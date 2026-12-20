from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = PROJECT_ROOT / "data" / "master_data_completed.csv"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load data
df = pd.read_csv(INPUT_FILE)
df.columns = df.columns.str.strip().str.lower()

# Select PCA features
features = [
    "gdp_per_capita_usd",
    "rd_gdp",
    "researchers_per_million",
    "it_net_secr",
    "internet_users_pct",
    "fixed_broadband_per100",
    "mobile_cellular_per100",
    "tertiary_enrollment_gross",
    "ict_service_exports_pct",
    "computer_comm_services_pct",
    "hightech_exports_pct_manu",
    "electric_power_kwh_per_capita",
    "top500_systems_count",
    "top500_rmax_sum_pflops",
    "ai_publications",
    "ai_policy_initiatives_new",
]

# Create a separate feature matrix
X = df[features].copy()

# Log-transform selected skewed variables
# The log1p transform reduces skewness and preserves zero values.
log_cols = [
    "gdp_per_capita_usd",
    "it_net_secr",
    "electric_power_kwh_per_capita",
    "top500_systems_count",
    "top500_rmax_sum_pflops",
    "ai_publications",
    "ai_policy_initiatives_new",
]

for col in log_cols:
    if col in X.columns:
        X[col] = np.log1p(X[col])

# Standardise features
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Fit PCA to inspect the explained variance of all components
pca_full = PCA()
X_pca_full = pca_full.fit_transform(X_scaled)

explained = pca_full.explained_variance_ratio_
cum_explained = explained.cumsum()

evr_df = pd.DataFrame({
    "pc": [f"PC{i+1}" for i in range(len(explained))],
    "explained_variance_ratio": explained,
    "cumulative_explained_variance": cum_explained
})

evr_df.to_csv(OUTPUT_DIR / "pca_explained_variance.csv", index=False, encoding="utf-8-sig")

# Plot explained variance
plt.figure(figsize=(8, 5))
plt.plot(range(1, len(explained)+1), explained, marker="o")
plt.xlabel("Principal Component")
plt.ylabel("Explained Variance Ratio")
plt.title("Scree Plot")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "pca_scree_plot.png", dpi=200)
plt.close()

# Retain the first two principal components for visualisation
pca_2 = PCA(n_components=2)
scores = pca_2.fit_transform(X_scaled)

scores_df = df[["country", "year", "region", "income_group"]].copy()
scores_df["pc1"] = scores[:, 0]
scores_df["pc2"] = scores[:, 1]
scores_df.to_csv(OUTPUT_DIR / "pca_scores.csv", index=False, encoding="utf-8-sig")

# Export component loadings
loadings_df = pd.DataFrame(
    pca_2.components_.T,
    index=features,
    columns=["pc1_loading", "pc2_loading"]
).reset_index().rename(columns={"index": "variable"})

loadings_df.to_csv(OUTPUT_DIR / "pca_loadings.csv", index=False, encoding="utf-8-sig")

# Plot PCA scores
plt.figure(figsize=(8, 6))
plt.scatter(scores_df["pc1"], scores_df["pc2"], alpha=0.7)
plt.xlabel("PC1")
plt.ylabel("PC2")
plt.title("PCA Scatter Plot")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "pca_scatter.png", dpi=200)
plt.close()

# Report results
print("Complete")
print("Input file:", INPUT_FILE)
print("Number of PCA features:", len(features))
print("\nExplained variance: first 10 components")
print(evr_df.head(10).to_string(index=False))

print("\nCumulative explained variance (PC1 and PC2):", round(cum_explained[1], 4))
print("\nOutput files:")
print(" -", OUTPUT_DIR / "pca_explained_variance.csv")
print(" -", OUTPUT_DIR / "pca_scores.csv")
print(" -", OUTPUT_DIR / "pca_loadings.csv")
print(" -", OUTPUT_DIR / "pca_scree_plot.png")
print(" -", OUTPUT_DIR / "pca_scatter.png")
