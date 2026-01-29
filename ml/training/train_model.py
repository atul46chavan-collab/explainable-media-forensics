# Training script for the deepfake detection model
# Enhanced with LBP (Local Binary Patterns) and HOG (Histogram of Oriented Gradients)
import os
import cv2
import numpy as np
import joblib

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from skimage.feature import local_binary_pattern, hog


# -----------------------------
# CONFIG
# -----------------------------
# Get the directory where this script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Define paths relative to script location
# Define paths relative to script location - Adjusted to match archive folder
BASE_DIR = os.path.dirname(SCRIPT_DIR)
TRAIN_REAL_DIR = os.path.join(BASE_DIR, "archive/train/REAL")
TRAIN_FAKE_DIR = os.path.join(BASE_DIR, "archive/train/FAKE")
VAL_REAL_DIR   = os.path.join(BASE_DIR, "archive/test/REAL")
VAL_FAKE_DIR   = os.path.join(BASE_DIR, "archive/test/FAKE")

IMAGE_SIZE = (128, 128)
MODEL_SAVE_PATH = os.path.join(SCRIPT_DIR, "forensic_model.pkl")


# -----------------------------
# FORENSIC FEATURE EXTRACTION (Enhanced)
# -----------------------------

def extract_edge_density_features(gray_image):
    """
    Extract edge-based forensic features using Canny edge detection.
    
    Features:
    - edge_density: Proportion of edge pixels (normalized)
    - edge_variance: Variation in edge distribution
    
    Forensic rationale: AI-generated images often have inconsistent edge patterns
    """
    edges = cv2.Canny(gray_image, 100, 200)
    edge_density = np.sum(edges > 0) / edges.size
    
    # Edge variance: how evenly distributed are edges
    edge_variance = np.var(edges.astype(float)) / 255.0
    
    return [edge_density, edge_variance]


def extract_texture_features(gray_image):
    """
    Extract texture forensic features using Laplacian variance and Local Binary Patterns.
    
    Features:
    - laplacian_var: Texture smoothness/blur detection
    - lbp_histogram: 10 LBP histogram bins (normalized)
    
    Forensic rationale: AI-generated content often has artificial texture patterns
    LBP detects local texture inconsistencies that indicate compression or generation artifacts
    """
    # Laplacian Variance (detects blur/texture smoothness)
    laplacian_var = cv2.Laplacian(gray_image, cv2.CV_64F).var()
    
    # Local Binary Patterns (LBP) - captures local texture patterns
    # Parameters: P=8 (number of points), R=1 (radius) for fine-grained texture analysis
    lbp = local_binary_pattern(gray_image, P=8, R=1, method='uniform')
    lbp_hist, _ = np.histogram(lbp.ravel(), bins=10, range=(0, 10))
    lbp_hist = lbp_hist / lbp_hist.sum()  # Normalize
    
    return [laplacian_var] + lbp_hist.tolist()


def extract_intensity_features(gray_image):
    """
    Extract intensity-based forensic features.
    
    Features:
    - mean_intensity: Average pixel brightness
    - std_intensity: Variation in brightness
    - intensity_range: Difference between max and min
    
    Forensic rationale: AI-generated images may have unusual intensity distributions
    """
    mean_intensity = np.mean(gray_image)
    std_intensity = np.std(gray_image)
    intensity_range = np.max(gray_image) - np.min(gray_image)
    
    return [mean_intensity, std_intensity, intensity_range]


def extract_frequency_features(gray_image):
    """
    Extract frequency domain forensic features using FFT and HOG.
    
    Features:
    - high_freq_energy: Energy in high-frequency components
    - hog_histogram: 9 HOG orientation bins (normalized)
    
    Forensic rationale: Frequency patterns reveal compression and generation artifacts
    HOG detects edge orientations; AI-generated images have different edge patterns than natural images
    """
    # Frequency Domain Analysis (FFT)
    fft = np.fft.fft2(gray_image)
    fft_shift = np.fft.fftshift(fft)
    magnitude = np.abs(fft_shift)
    high_freq_energy = np.mean(magnitude)
    
    # Histogram of Oriented Gradients (HOG)
    # pixels_per_cell: smaller cell size for 128x128 images
    # cells_per_block: neighborhood size for contrast normalization
    hog_features = hog(
        gray_image,
        orientations=9,
        pixels_per_cell=(8, 8),
        cells_per_block=(2, 2),
        block_norm='L2-Hys',
        visualize=False
    )
    # Reduce HOG dimensionality: take mean of blocks
    hog_hist = np.array(hog_features)
    hog_hist = hog_hist / (np.linalg.norm(hog_hist) + 1e-6)  # L2 normalization
    
    return [high_freq_energy] + hog_hist[:9].tolist()


def extract_forensic_features(image_path):
    """
    Extract comprehensive explainable forensic features from an image.
    
    This function combines multiple forensic analysis techniques:
    1. Edge Density Features (2): Edge-based artifacts
    2. Texture Features (11): LBP histogram + Laplacian variance
    3. Intensity Features (3): Brightness and distribution analysis
    4. Frequency Features (10): FFT energy + HOG histogram
    
    Total: 26 features
    
    Args:
        image_path (str): Path to image file
        
    Returns:
        list: Feature vector of length 26, or None if image cannot be loaded
        
    Forensic Principle:
        AI-generated images exhibit inconsistencies in:
        - Edge patterns (generation artifacts)
        - Local texture patterns (compression/synthesis patterns)
        - Intensity distributions (unrealistic uniformity)
        - Frequency spectra (missing natural patterns)
        - Gradient orientations (unnatural edge directions)
    """
    img = cv2.imread(image_path)
    if img is None:
        return None

    # Standardize image size (critical for consistent feature extraction)
    img = cv2.resize(img, IMAGE_SIZE)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Extract feature groups
    edge_features = extract_edge_density_features(gray)
    texture_features = extract_texture_features(gray)
    intensity_features = extract_intensity_features(gray)
    frequency_features = extract_frequency_features(gray)

    # Combine all features
    all_features = edge_features + texture_features + intensity_features + frequency_features
    
    return all_features


# -----------------------------
# DATASET LOADING
# -----------------------------
def load_dataset(real_dir, fake_dir):
    """
    Load dataset from directory structure.
    
    Args:
        real_dir (str): Directory containing real images
        fake_dir (str): Directory containing AI-generated/fake images
        
    Returns:
        tuple: (X, y) where X is feature matrix and y is label vector
               Labels: 0 = REAL, 1 = FAKE
    """
    X = []
    y = []
    
    # Load real images (label = 0)
    print(f"   Loading REAL images from {real_dir}...")
    real_count = 0
    images = os.listdir(real_dir)
    for img_name in images[:1000]:  # Added limit for speed
        img_path = os.path.join(real_dir, img_name)
        features = extract_forensic_features(img_path)
        if features:
            X.append(features)
            y.append(0)
            real_count += 1
    print(f"   ✓ Loaded {real_count} real images")
    
    # Load fake images (label = 1)
    print(f"   Loading FAKE images from {fake_dir}...")
    fake_count = 0
    images = os.listdir(fake_dir)
    for img_name in images[:1000]:  # Added limit for speed
        img_path = os.path.join(fake_dir, img_name)
        features = extract_forensic_features(img_path)
        if features:
            X.append(features)
            y.append(1)
            fake_count += 1
    print(f"   ✓ Loaded {fake_count} fake images")

    return np.array(X), np.array(y)


# -----------------------------
# MAIN TRAINING PIPELINE
# -----------------------------
def print_feature_summary():
    """Print summary of features being extracted"""
    print("\n" + "="*70)
    print("FORENSIC FEATURE EXTRACTION SUMMARY")
    print("="*70)
    print("\n📊 Feature Groups (Total: 26 features)")
    print("-" * 70)
    print("1. EDGE FEATURES (2):")
    print("   - Edge Density: Proportion of edge pixels (Canny detector)")
    print("   - Edge Variance: Variation in edge distribution")
    print("\n2. TEXTURE FEATURES (11):")
    print("   - Laplacian Variance: Texture smoothness/blur indicator")
    print("   - LBP Histogram: 10 bins of Local Binary Patterns (uniform method)")
    print("     → Detects local texture inconsistencies in AI-generated content")
    print("\n3. INTENSITY FEATURES (3):")
    print("   - Mean Intensity: Average pixel brightness")
    print("   - Std Intensity: Variation in brightness (texture detail)")
    print("   - Intensity Range: Max - Min pixel value")
    print("\n4. FREQUENCY FEATURES (10):")
    print("   - FFT High-Freq Energy: Energy in Fourier domain high frequencies")
    print("   - HOG Histogram: 9 orientation bins from Histogram of Gradients")
    print("     → Captures edge direction patterns (natural vs synthetic)")
    print("\n" + "="*70)
    print()


def main():
    """
    Main training pipeline for forensic deepfake detection model.
    
    Pipeline:
    1. Print feature summary
    2. Load training dataset
    3. Load validation dataset
    4. Train Random Forest classifier
    5. Evaluate on validation set
    6. Save trained model
    """
    print("\n" + "="*70)
    print("FORENSIC DEEPFAKE DETECTION MODEL - TRAINING")
    print("="*70)
    
    # Print feature extraction details
    print_feature_summary()
    
    # Load training data
    print("📥 Loading TRAINING DATA...")
    X_train, y_train = load_dataset(TRAIN_REAL_DIR, TRAIN_FAKE_DIR)
    print(f"   Total training samples: {len(X_train)}")
    print(f"   - Real: {np.sum(y_train == 0)}")
    print(f"   - Fake: {np.sum(y_train == 1)}")
    print(f"   Feature dimension: {X_train.shape[1]}")

    # Load validation data
    print("\n📥 Loading VALIDATION DATA...")
    X_val, y_val = load_dataset(VAL_REAL_DIR, VAL_FAKE_DIR)
    print(f"   Total validation samples: {len(X_val)}")
    print(f"   - Real: {np.sum(y_val == 0)}")
    print(f"   - Fake: {np.sum(y_val == 1)}")

    # Train model
    print("\n🤖 Training Random Forest Classifier...")
    print("   Configuration: n_estimators=200, random_state=42")
    model = RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        n_jobs=-1,  # Use all available cores
        verbose=0
    )
    
    model.fit(X_train, y_train)
    print("   ✓ Training complete")

    # Evaluate on validation set
    print("\n📊 EVALUATION ON VALIDATION SET")
    print("-" * 70)
    y_pred = model.predict(X_val)
    
    acc = accuracy_score(y_val, y_pred)
    print(f"\n✅ Validation Accuracy: {acc:.4f} ({acc*100:.2f}%)")
    
    print("\n📈 Classification Report:")
    print("-" * 70)
    print(classification_report(y_val, y_pred, target_names=["REAL", "FAKE"]))
    
    # Feature importance analysis
    print("\n🔍 Top 10 Most Important Features:")
    print("-" * 70)
    feature_importance = model.feature_importances_
    feature_names = [
        "Edge Density", "Edge Variance",
        "Laplacian Var", "LBP_1", "LBP_2", "LBP_3", "LBP_4", "LBP_5", 
        "LBP_6", "LBP_7", "LBP_8", "LBP_9", "LBP_10",
        "Mean Intensity", "Std Intensity", "Intensity Range",
        "FFT Energy", "HOG_1", "HOG_2", "HOG_3", "HOG_4", "HOG_5", 
        "HOG_6", "HOG_7", "HOG_8", "HOG_9"
    ]
    
    top_indices = np.argsort(feature_importance)[-10:][::-1]
    for rank, idx in enumerate(top_indices, 1):
        print(f"   {rank:2d}. {feature_names[idx]:20s} - {feature_importance[idx]:.4f}")

    # Save model
    print("\n" + "="*70)
    print("💾 SAVING MODEL")
    print("="*70)
    joblib.dump(model, MODEL_SAVE_PATH)
    print(f"✅ Model successfully saved as: {MODEL_SAVE_PATH}")
    print(f"   Size: {os.path.getsize(MODEL_SAVE_PATH) / (1024*1024):.2f} MB")
    
    print("\n" + "="*70)
    print("🎉 TRAINING COMPLETE")
    print("="*70)
    print("\nNext steps:")
    print("   1. Use predict_image.py to test on new images")
    print("   2. Deploy to backend Flask API")
    print("   3. Monitor performance on production data")
    print()


if __name__ == "__main__":
    main()
