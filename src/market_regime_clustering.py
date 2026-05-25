import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.mixture import GaussianMixture

from .config import N_CLUSTERS, FEATURES_FOR_CLUSTERING, RANDOM_SEED

def cluster_data(df):
    """
    Performs Gaussian Mixture Model (GMM) clustering on the provided DataFrame.
    """
    print(f"Clustering data into {N_CLUSTERS} regimes using GMM...")
    print(f"Features for clustering: {FEATURES_FOR_CLUSTERING}")

    if not all(feature in df.columns for feature in FEATURES_FOR_CLUSTERING):
        missing = [f for f in FEATURES_FOR_CLUSTERING if f not in df.columns]
        raise ValueError(f"Missing features for clustering: {missing}")

    X = df[FEATURES_FOR_CLUSTERING]

    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Apply GMM
    gmm = GaussianMixture(n_components=N_CLUSTERS, random_state=RANDOM_SEED)
    df['Market_Regime'] = gmm.fit_predict(X_scaled)

    print("Clustering complete. 'Market_Regime' column added.")
    # You can also return the gmm model if you need to inspect it
    return df