from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = PROJECT_ROOT / "outputs" / "pca_scores.csv"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load data
df = pd.read_csv(INPUT_FILE)
df.columns = df.columns.str.strip().str.lower()

# Select PCA coordinates for clustering
X = df[["pc1", "pc2"]].copy()

# Compare candidate cluster counts
results = []

for k in [3, 4, 5, 6]:
    model = KMeans(n_clusters=k, random_state=42, n_init=20)
    labels = model.fit_predict(X)

    inertia = model.inertia_
    sil = silhouette_score(X, labels)

    results.append({
        "k": k,
        "inertia": inertia,
        "silhouette_score": sil
    })

results_df = pd.DataFrame(results)
results_df.to_csv(OUTPUT_DIR / "kmeans_model_selection.csv", index=False, encoding="utf-8-sig")

print("=== KMeans model selection ===")
print(results_df.to_string(index=False))

# Use four clusters for the exploratory dashboard
# Candidate scores are saved above for comparison.
BEST_K = 4

kmeans = KMeans(n_clusters=BEST_K, random_state=42, n_init=20)
df["cluster"] = kmeans.fit_predict(X)

# Export cluster centroids
centers = pd.DataFrame(kmeans.cluster_centers_, columns=["pc1_center", "pc2_center"])
centers["cluster"] = range(BEST_K)
centers.to_csv(OUTPUT_DIR / "kmeans_cluster_centers.csv", index=False, encoding="utf-8-sig")

# Export PCA scores with cluster labels
clustered_file = OUTPUT_DIR / f"pca_scores_with_clusters_k{BEST_K}.csv"
df.to_csv(clustered_file, index=False, encoding="utf-8-sig")

# Plot all country-year observations by cluster
plt.figure(figsize=(9, 7))

for c in sorted(df["cluster"].unique()):
    sub = df[df["cluster"] == c]
    plt.scatter(sub["pc1"], sub["pc2"], alpha=0.6, label=f"Cluster {c}")

# Mark the cluster centroids
plt.scatter(
    centers["pc1_center"],
    centers["pc2_center"],
    s=180,
    marker="X",
    edgecolor="black",
    linewidth=1.0,
    label="Centroids"
)

plt.xlabel("PC1")
plt.ylabel("PC2")
plt.title(f"KMeans Clusters on PCA Space (k={BEST_K})")
plt.legend()
plt.tight_layout()
plt.savefig(OUTPUT_DIR / f"kmeans_clusters_k{BEST_K}_all_years.png", dpi=200)
plt.close()

# Plot and label observations from 2024
df_2024 = df[df["year"] == 2024].copy()

plt.figure(figsize=(10, 8))

for c in sorted(df_2024["cluster"].unique()):
    sub = df_2024[df_2024["cluster"] == c]
    plt.scatter(sub["pc1"], sub["pc2"], alpha=0.8, label=f"Cluster {c}")

for _, row in df_2024.iterrows():
    plt.annotate(
        row["country"],
        (row["pc1"], row["pc2"]),
        fontsize=8,
        xytext=(4, 4),
        textcoords="offset points"
    )

plt.scatter(
    centers["pc1_center"],
    centers["pc2_center"],
    s=180,
    marker="X",
    edgecolor="black",
    linewidth=1.0,
    label="Centroids"
)

plt.xlabel("PC1")
plt.ylabel("PC2")
plt.title(f"KMeans Clusters on PCA Space (2024 Only, k={BEST_K})")
plt.legend()
plt.tight_layout()
plt.savefig(OUTPUT_DIR / f"kmeans_clusters_k{BEST_K}_2024_labeled.png", dpi=200)
plt.close()

print("\nComplete")
print("Output files:")
print(" -", OUTPUT_DIR / "kmeans_model_selection.csv")
print(" -", OUTPUT_DIR / "kmeans_cluster_centers.csv")
print(" -", clustered_file)
print(" -", OUTPUT_DIR / f"kmeans_clusters_k{BEST_K}_all_years.png")
print(" -", OUTPUT_DIR / f"kmeans_clusters_k{BEST_K}_2024_labeled.png")
