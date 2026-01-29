#!/usr/bin/env python3
"""
Automated Test Suite for Explainable Media Forensics System

Runs all critical tests and generates a test report.
Usage: python run_tests.py [--full] [--api] [--video] [--realtime]
"""

import sys
import os
import time
import json
import subprocess
from pathlib import Path

# Add paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TRAINING_DIR = os.path.join(BASE_DIR, "training")
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
SERVICES_DIR = os.path.join(BASE_DIR, "services")

sys.path.insert(0, TRAINING_DIR)
sys.path.insert(0, BACKEND_DIR)
sys.path.insert(0, SERVICES_DIR)

# Test results tracking
TESTS_PASSED = 0
TESTS_FAILED = 0
TEST_RESULTS = []


def log_test(test_name: str, passed: bool, message: str = ""):
    """Log test result."""
    global TESTS_PASSED, TESTS_FAILED
    
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status} | {test_name}")
    if message:
        print(f"       {message}")
    
    if passed:
        TESTS_PASSED += 1
    else:
        TESTS_FAILED += 1
    
    TEST_RESULTS.append({
        "test": test_name,
        "passed": passed,
        "message": message
    })


def print_header(title: str):
    """Print section header."""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)


# ============================================================================
# TEST GROUP 1: Model Training and Loading
# ============================================================================

def test_model_loading():
    """Test 1.1: Model loads successfully."""
    try:
        import joblib
        model_path = os.path.join(BACKEND_DIR, "forensic_model.pkl")
        
        if not os.path.exists(model_path):
            log_test("Test 1.1: Model Loading", False, "Model file not found")
            return False
        
        model = joblib.load(model_path)
        assert model is not None, "Model is None"
        assert hasattr(model, 'predict'), "Missing predict method"
        assert hasattr(model, 'predict_proba'), "Missing predict_proba method"
        
        log_test("Test 1.1: Model Loading", True, f"Model loaded: {os.path.getsize(model_path)/1024/1024:.2f}MB")
        return model
    
    except Exception as e:
        log_test("Test 1.1: Model Loading", False, str(e))
        return None


def test_feature_extraction(model):
    """Test 1.2: Feature extraction returns 26 features."""
    try:
        from train_model import extract_forensic_features
        import cv2
        
        # Use first available image from REAL directory
        real_dir = os.path.join(BASE_DIR, "archive/train/REAL")
        images = [f for f in os.listdir(real_dir) if f.endswith('.jpg')]
        if not images:
            log_test("Test 1.2: Feature Extraction", False, "No test images found")
            return False
        test_image = os.path.join(real_dir, images[0])
        if not os.path.exists(test_image):
            log_test("Test 1.2: Feature Extraction", False, "Test image not found")
            return False
        
        img = cv2.imread(test_image)
        features = extract_forensic_features(img)
        
        assert len(features) == 26, f"Expected 26 features, got {len(features)}"
        assert all(isinstance(f, (int, float)) for f in features), "Features not numeric"
        assert not any(v != v for v in features), "Features contain NaN"  # NaN check
        
        log_test("Test 1.2: Feature Extraction", True, f"Extracted 26 features successfully")
        return True
    
    except Exception as e:
        log_test("Test 1.2: Feature Extraction", False, str(e))
        return False


def test_model_structure(model):
    """Test 1.3: Model has correct structure."""
    try:
        assert model.n_estimators == 200, f"Expected 200 estimators, got {model.n_estimators}"
        assert len(model.feature_importances_) == 26, "Wrong feature importance size"
        
        log_test("Test 1.3: Model Structure", True, 
                f"200 estimators, 26 features, importance scores available")
        return True
    
    except Exception as e:
        log_test("Test 1.3: Model Structure", False, str(e))
        return False


# ============================================================================
# TEST GROUP 2: Image Prediction
# ============================================================================

def test_image_prediction(model):
    """Test 2.1: Image prediction works."""
    try:
        from predict_image import predict_image
        
        # Use first available image from test/REAL directory
        test_dir = os.path.join(BASE_DIR, "archive/test/REAL")
        images = [f for f in os.listdir(test_dir) if f.endswith('.jpg')]
        if not images:
            log_test("Test 2.1: Image Prediction", False, "No test images found")
            return False
        test_image = os.path.join(test_dir, images[0])
        if not os.path.exists(test_image):
            log_test("Test 2.1: Image Prediction", False, "Test image not found")
            return False
        
        start = time.time()
        prediction, confidence = predict_image(test_image, model)
        elapsed = time.time() - start
        
        assert prediction in [0, 1], f"Invalid prediction: {prediction}"
        assert len(confidence) == 2, f"Invalid confidence shape: {confidence}"
        assert abs(sum(confidence) - 1.0) < 0.001, f"Confidence doesn't sum to 1: {sum(confidence)}"
        
        pred_label = "REAL" if prediction == 0 else "FAKE"
        log_test("Test 2.1: Image Prediction", True, 
                f"Prediction: {pred_label} ({max(confidence):.2%}) in {elapsed*1000:.1f}ms")
        return True
    
    except Exception as e:
        log_test("Test 2.1: Image Prediction", False, str(e))
        return False


def test_batch_prediction(model):
    """Test 2.2: Batch prediction works."""
    try:
        from predict_image import predict_image
        import cv2
        
        test_dir = os.path.join(BASE_DIR, "archive/test/REAL")
        if not os.path.exists(test_dir):
            log_test("Test 2.2: Batch Prediction", False, "Test directory not found")
            return False
        
        files = [f for f in os.listdir(test_dir) if f.endswith('.jpg')][:5]
        
        if not files:
            log_test("Test 2.2: Batch Prediction", False, "No test images found")
            return False
        
        predictions = []
        for img_file in files:
            img_path = os.path.join(test_dir, img_file)
            pred, conf = predict_image(img_path, model)
            predictions.append(pred)
        
        assert len(predictions) == len(files), "Not all images predicted"
        assert all(p in [0, 1] for p in predictions), "Invalid predictions"
        
        log_test("Test 2.2: Batch Prediction", True, f"Predicted {len(files)} images successfully")
        return True
    
    except Exception as e:
        log_test("Test 2.2: Batch Prediction", False, str(e))
        return False


def test_image_prediction_with_explanation(model):
    """Test 2.3: Image prediction with explanation works."""
    try:
        from predict_image import predict_image_with_explanation
        
        # Use first available image from test/REAL directory
        test_dir = os.path.join(BASE_DIR, "archive/test/REAL")
        images = [f for f in os.listdir(test_dir) if f.endswith('.jpg')]
        if not images:
            log_test("Test 2.3: Prediction with Explanation", False, "No test images found")
            return False
        test_image = os.path.join(test_dir, images[0])
        if not os.path.exists(test_image):
            log_test("Test 2.3: Prediction with Explanation", False, "Test image not found")
            return False
        
        prediction, confidence, features, explanation = predict_image_with_explanation(test_image, model)
        
        assert prediction in [0, 1], "Invalid prediction"
        assert explanation is not None, "No explanation generated"
        assert 'contributing_factors' in explanation, "Missing contributing_factors"
        assert 'top_features' in explanation, "Missing top_features"
        assert 'confidence_level' in explanation, "Missing confidence_level"
        
        log_test("Test 2.3: Prediction with Explanation", True, 
                f"Generated explanation with {len(explanation['contributing_factors'])} factors")
        return True
    
    except Exception as e:
        log_test("Test 2.3: Prediction with Explanation", False, str(e))
        return False


# ============================================================================
# TEST GROUP 3: Explainability
# ============================================================================

def test_explainer_initialization(model):
    """Test 3.1: Explainer initializes correctly."""
    try:
        from explainability import ForensicExplainer
        
        explainer = ForensicExplainer(model)
        
        assert explainer is not None, "Explainer not created"
        assert explainer.model is not None, "Model not set"
        
        log_test("Test 3.1: Explainer Initialization", True, "ForensicExplainer ready")
        return explainer
    
    except Exception as e:
        log_test("Test 3.1: Explainer Initialization", False, str(e))
        return None


def test_explainer_generate_explanation(explainer):
    """Test 3.2: Explainer generates explanations."""
    try:
        test_features = [5.2, 3.1, 45.8] + [0.1]*23
        
        explanation = explainer.explain_features(test_features, confidence=[0.7, 0.3], prediction=0)
        
        assert explanation is not None, "No explanation"
        assert 'contributing_factors' in explanation, "Missing factors"
        assert 'top_features' in explanation, "Missing top features"
        assert len(explanation['contributing_factors']) > 0, "No factors generated"
        
        log_test("Test 3.2: Generate Explanation", True, 
                f"Generated {len(explanation['contributing_factors'])} contributing factors")
        return True
    
    except Exception as e:
        log_test("Test 3.2: Generate Explanation", False, str(e))
        return False


def test_confidence_level_mapping():
    """Test 3.3: Confidence levels map correctly."""
    try:
        from explainability import ForensicExplainer
        import joblib
        
        model = joblib.load(os.path.join(BACKEND_DIR, "forensic_model.pkl"))
        explainer = ForensicExplainer(model)
        
        test_features = [5.2, 3.1, 45.8] + [0.1]*23
        
        test_cases = [
            ([0.95, 0.05], "HIGH"),
            ([0.70, 0.30], "MODERATE"),
            ([0.55, 0.45], "LOW"),
        ]
        
        for confidence, expected_level in test_cases:
            explanation = explainer.explain_features(test_features, confidence, 0)
            actual_level = explanation['confidence_level']
            assert actual_level == expected_level, f"Expected {expected_level}, got {actual_level}"
        
        log_test("Test 3.3: Confidence Mapping", True, "All confidence levels map correctly")
        return True
    
    except Exception as e:
        log_test("Test 3.3: Confidence Mapping", False, str(e))
        return False


# ============================================================================
# TEST GROUP 4: Report Generation
# ============================================================================

def test_image_report_generation(model):
    """Test 4.1: Image report generation works."""
    try:
        from report_generator import ForensicReportGenerator
        
        # Use first available image from test/REAL directory
        test_dir = os.path.join(BASE_DIR, "archive/test/REAL")
        images = [f for f in os.listdir(test_dir) if f.endswith('.jpg')]
        if not images:
            log_test("Test 4.1: Image Report Generation", False, "No test images found")
            return None
        test_image = os.path.join(test_dir, images[0])
        if not os.path.exists(test_image):
            log_test("Test 4.1: Image Report Generation", False, "Test image not found")
            return None
        
        report = ForensicReportGenerator.create_image_report(
            test_image,
            prediction=0,
            confidence=[0.72, 0.28],
            features=[5.2]*26,
            feature_importance=model.feature_importances_,
            explanation={'contributing_factors': ['Factor 1'], 'confidence_level': 'MODERATE'}
        )
        
        assert report is not None, "No report created"
        assert 'media' in report, "Missing media info"
        assert 'analysis' in report, "Missing analysis"
        
        log_test("Test 4.1: Image Report Generation", True, "Report created with media and analysis")
        return report
    
    except Exception as e:
        log_test("Test 4.1: Image Report Generation", False, str(e))
        return None


def test_json_report_saving(report):
    """Test 4.2: JSON report saves correctly."""
    try:
        from report_generator import ForensicReportGenerator
        import json
        
        report_path = os.path.join(BASE_DIR, "outputs/test_report_unit.json")
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
        
        ForensicReportGenerator.save_report_json(report, report_path)
        
        assert os.path.exists(report_path), "JSON file not created"
        
        with open(report_path) as f:
            loaded = json.load(f)
        
        # Check filename is in report (dynamic, not hardcoded)
        assert 'filename' in loaded['media'], "Filename not in report"
        
        os.remove(report_path)
        
        log_test("Test 4.2: JSON Report Saving", True, "JSON report saves and loads correctly")
        return True
    
    except Exception as e:
        log_test("Test 4.2: JSON Report Saving", False, str(e))
        return False


def test_txt_report_saving(report):
    """Test 4.3: TXT report saves correctly."""
    try:
        from report_generator import ForensicReportGenerator
        
        report_path = os.path.join(BASE_DIR, "outputs/test_report_unit.txt")
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
        
        ForensicReportGenerator.save_report_txt(report, report_path)
        
        assert os.path.exists(report_path), "TXT file not created"
        
        with open(report_path) as f:
            content = f.read()
        
        assert "FORENSIC ANALYSIS REPORT" in content, "Report header missing"
        assert len(content) > 100, "Report too short"
        
        os.remove(report_path)
        
        log_test("Test 4.3: TXT Report Saving", True, "TXT report saves and is readable")
        return True
    
    except Exception as e:
        log_test("Test 4.3: TXT Report Saving", False, str(e))
        return False


# ============================================================================
# TEST GROUP 5: API Endpoints
# ============================================================================

def test_api_health_check():
    """Test 6.2: API health endpoint works."""
    try:
        import requests
        
        response = requests.get("http://localhost:5000/health", timeout=5)
        
        assert response.status_code == 200, f"HTTP {response.status_code}"
        data = response.json()
        assert data['status'] == 'healthy', "Not healthy"
        assert data['model_loaded'] == True, "Model not loaded"
        
        log_test("Test 6.2: API Health Check", True, "API healthy and responsive")
        return True
    
    except requests.exceptions.ConnectionError:
        log_test("Test 6.2: API Health Check", False, "API server not running on localhost:5000")
        return False
    except Exception as e:
        log_test("Test 6.2: API Health Check", False, str(e))
        return False


def test_api_model_info():
    """Test 6.3: API model info endpoint works."""
    try:
        import requests
        
        response = requests.get("http://localhost:5000/model-info", timeout=5)
        
        assert response.status_code == 200, f"HTTP {response.status_code}"
        data = response.json()
        assert data['total_features'] == 26, "Wrong feature count"
        assert len(data['features']) == 26, "Wrong feature list size"
        
        log_test("Test 6.3: API Model Info", True, "Model info endpoint working")
        return True
    
    except requests.exceptions.ConnectionError:
        log_test("Test 6.3: API Model Info", False, "API server not running")
        return False
    except Exception as e:
        log_test("Test 6.3: API Model Info", False, str(e))
        return False


def test_api_image_analysis():
    """Test 6.4: API image analysis endpoint works."""
    try:
        import requests
        
        test_image = os.path.join(BASE_DIR, "archive/test/REAL/1000.jpg")
        if not os.path.exists(test_image):
            log_test("Test 6.4: API Image Analysis", False, "Test image not found")
            return False
        
        with open(test_image, "rb") as f:
            files = {'image': f}
            response = requests.post("http://localhost:5000/analyze-image", 
                                    files=files, timeout=10)
        
        assert response.status_code == 200, f"HTTP {response.status_code}: {response.text}"
        data = response.json()
        assert data['success'] == True, "Analysis not successful"
        assert data['prediction'] in ['REAL', 'FAKE'], "Invalid prediction"
        assert 'confidence' in data, "Missing confidence"
        
        log_test("Test 6.4: API Image Analysis", True, 
                f"Analysis successful: {data['prediction']}")
        return True
    
    except requests.exceptions.ConnectionError:
        log_test("Test 6.4: API Image Analysis", False, "API server not running")
        return False
    except Exception as e:
        log_test("Test 6.4: API Image Analysis", False, str(e))
        return False


# ============================================================================
# TEST GROUP 6: Performance
# ============================================================================

def test_prediction_speed(model):
    """Test 9.1: Image prediction speed."""
    try:
        from predict_image import predict_image
        
        test_dir = os.path.join(BASE_DIR, "archive/test/REAL")
        files = [f for f in os.listdir(test_dir) if f.endswith('.jpg')][:5]
        
        times = []
        for img_file in files:
            img_path = os.path.join(test_dir, img_file)
            start = time.time()
            predict_image(img_path, model)
            times.append(time.time() - start)
        
        avg_time = sum(times) / len(times)
        assert avg_time < 0.2, f"Prediction too slow: {avg_time:.3f}s"
        
        log_test("Test 9.1: Prediction Speed", True, 
                f"Average {avg_time*1000:.1f}ms per image")
        return True
    
    except Exception as e:
        log_test("Test 9.1: Prediction Speed", False, str(e))
        return False


# ============================================================================
# MAIN TEST RUNNER
# ============================================================================

def run_tests(run_api_tests=False):
    """Run all tests."""
    global TESTS_PASSED, TESTS_FAILED, TEST_RESULTS
    
    print("\n")
    print("[" + "="*68 + "]")
    print("|" + " EXPLAINABLE MEDIA FORENSICS SYSTEM - TEST SUITE ".center(68) + "|")
    print("[" + "="*68 + "]")
    
    # Group 1: Model
    print_header("GROUP 1: MODEL TRAINING & LOADING")
    model = test_model_loading()
    if model:
        test_feature_extraction(model)
        test_model_structure(model)
    
    # Group 2: Image Prediction
    print_header("GROUP 2: IMAGE PREDICTION")
    if model:
        test_image_prediction(model)
        test_batch_prediction(model)
        test_image_prediction_with_explanation(model)
    
    # Group 3: Explainability
    print_header("GROUP 3: EXPLAINABILITY")
    if model:
        explainer = test_explainer_initialization(model)
        if explainer:
            test_explainer_generate_explanation(explainer)
        test_confidence_level_mapping()
    
    # Group 4: Reports
    print_header("GROUP 4: REPORT GENERATION")
    if model:
        report = test_image_report_generation(model)
        if report:
            test_json_report_saving(report)
            test_txt_report_saving(report)
    
    # Group 5: API (optional)
    if run_api_tests:
        print_header("GROUP 5: API ENDPOINTS")
        test_api_health_check()
        test_api_model_info()
        test_api_image_analysis()
    else:
        print_header("GROUP 5: API ENDPOINTS")
        print("⏭️  SKIPPED (Run with --api to test API endpoints)")
    
    # Group 6: Performance
    print_header("GROUP 6: PERFORMANCE")
    if model:
        test_prediction_speed(model)
    
    # Summary
    print_header("TEST SUMMARY")
    total_tests = TESTS_PASSED + TESTS_FAILED
    pass_rate = (TESTS_PASSED / total_tests * 100) if total_tests > 0 else 0
    
    print(f"Total Tests:    {total_tests}")
    print(f"Passed:         {TESTS_PASSED} ✅")
    print(f"Failed:         {TESTS_FAILED} ❌")
    print(f"Pass Rate:      {pass_rate:.1f}%")
    
    if TESTS_FAILED == 0:
        print("\n🎉 ALL TESTS PASSED! System is ready for deployment.")
    else:
        print(f"\n⚠️  {TESTS_FAILED} test(s) failed. Review results above.")
    
    # Save report
    report_path = os.path.join(BASE_DIR, "TEST_RESULTS.json")
    with open(report_path, 'w') as f:
        json.dump({
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "total_tests": total_tests,
            "passed": TESTS_PASSED,
            "failed": TESTS_FAILED,
            "pass_rate": pass_rate,
            "results": TEST_RESULTS
        }, f, indent=2)
    
    print(f"\n📄 Test report saved to: {report_path}")
    
    return TESTS_FAILED == 0


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Run test suite for forensic system")
    parser.add_argument("--api", action="store_true", help="Include API endpoint tests")
    parser.add_argument("--full", action="store_true", help="Run full test suite including API")
    
    args = parser.parse_args()
    
    run_api = args.api or args.full
    success = run_tests(run_api_tests=run_api)
    
    sys.exit(0 if success else 1)
