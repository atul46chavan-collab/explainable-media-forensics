# Quick Test Execution Guide

## Overview

Two test resources are provided:

1. **TEST_CASES.md** - Comprehensive documentation of all 50+ test cases
2. **run_tests.py** - Automated test runner (scripts all tests)

---

## Running Tests

### Option 1: Quick Smoke Test (5 minutes)
```bash
python run_tests.py
```

**Tests:**
- Model loading and serialization
- Feature extraction (26 features)
- Image prediction
- Explainability generation
- Report generation
- Prediction speed

**Expected Output:**
```
✅ PASS | Test 1.1: Model Loading
✅ PASS | Test 1.2: Feature Extraction
✅ PASS | Test 2.1: Image Prediction
...
🎉 ALL TESTS PASSED! System is ready for deployment.
```

### Option 2: Full Test Suite Including API (15 minutes)
```bash
# Terminal 1: Start API server
cd backend
python forensic_api.py

# Terminal 2: Run tests with API
python run_tests.py --api
```

**Additional Tests:**
- Health check endpoint
- Model info endpoint
- Image analysis endpoint
- Error handling
- Concurrent requests

### Option 3: Manual Test Execution
Follow detailed test cases in TEST_CASES.md (section-by-section)

---

## Test Coverage by Module

| Module | Tests | Status |
|--------|-------|--------|
| Model Training | 3 tests | ✅ Automated |
| Image Prediction | 3 tests | ✅ Automated |
| Explainability | 3 tests | ✅ Automated |
| Report Generation | 3 tests | ✅ Automated |
| Video Analysis | 4 tests | 📋 Manual (TEST_CASES.md) |
| Flask API | 8 tests | ✅ Automated (with --api) |
| Real-time Analyzer | 5 tests | 📋 Manual (TEST_CASES.md) |
| Integration | 3 tests | 📋 Manual (TEST_CASES.md) |
| Performance | 3 tests | ✅ Automated |
| Acceptance | 3 tests | 📋 Manual (TEST_CASES.md) |

---

## Test Execution Checklist

### Pre-Testing Setup
- [ ] Virtual environment activated
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] Model file exists: `backend/forensic_model.pkl`
- [ ] Test data exists: `archive/test/` directory
- [ ] 200+ test images available (real and fake)

### Running Tests

#### Basic Test Suite (Recommended First)
```bash
python run_tests.py
```
- [ ] All tests pass
- [ ] No errors reported
- [ ] Report generated: TEST_RESULTS.json

#### API Tests (Optional, requires server)
```bash
# In separate terminal
cd backend && python forensic_api.py

# In main terminal
python run_tests.py --api
```
- [ ] API server running on localhost:5000
- [ ] All API tests pass
- [ ] No connection errors

#### Video Analysis (Manual)
Follow Test 5.1-5.4 in TEST_CASES.md:
- [ ] Frame extraction works
- [ ] Aggregation correct
- [ ] Video reports generate

#### Real-time Analysis (Manual)
Follow Test 7.1-7.5 in TEST_CASES.md:
- [ ] Webcam accessible
- [ ] Frame buffering works
- [ ] Visual overlay displays

### Post-Testing Validation
- [ ] Review TEST_RESULTS.json
- [ ] Pass rate >= 95%
- [ ] No ❌ FAIL results
- [ ] Performance acceptable (<100ms/image)
- [ ] All features working as expected

---

## Test Results Interpretation

### Automated Test Output

```
GROUP 1: MODEL TRAINING & LOADING
✅ PASS | Test 1.1: Model Loading
✅ PASS | Test 1.2: Feature Extraction
✅ PASS | Test 1.3: Model Structure

GROUP 2: IMAGE PREDICTION
✅ PASS | Test 2.1: Image Prediction
✅ PASS | Test 2.2: Batch Prediction
✅ PASS | Test 2.3: Prediction with Explanation

GROUP 3: EXPLAINABILITY
✅ PASS | Test 3.1: Explainer Initialization
✅ PASS | Test 3.2: Generate Explanation
✅ PASS | Test 3.3: Confidence Mapping

GROUP 4: REPORT GENERATION
✅ PASS | Test 4.1: Image Report Generation
✅ PASS | Test 4.2: JSON Report Saving
✅ PASS | Test 4.3: TXT Report Saving

GROUP 5: API ENDPOINTS
⏭️  SKIPPED (Run with --api to test API endpoints)

GROUP 6: PERFORMANCE
✅ PASS | Test 9.1: Prediction Speed

TEST SUMMARY
Total Tests:    13
Passed:         13 ✅
Failed:         0 ❌
Pass Rate:      100.0%

🎉 ALL TESTS PASSED! System is ready for deployment.
```

### Failure Analysis

If a test fails, check the error message:

```
❌ FAIL | Test 2.1: Image Prediction
         [Error message explaining why]
```

**Common Failures:**

| Failure | Cause | Fix |
|---------|-------|-----|
| Model Loading Failed | Model not trained | Run `python training/train_model.py` |
| Feature Extraction Failed | Missing dependencies | `pip install scikit-image` |
| API Tests Failed | Server not running | Start API: `python backend/forensic_api.py` |
| Prediction Failed | Invalid test image | Check `archive/test/` directory |
| Report Failed | No write permissions | Ensure `outputs/` is writable |

### Performance Results

Expected metrics:

```
Test 9.1: Prediction Speed
✅ PASS | Average 45.2ms per image
        (Target: <200ms, Actual: 45.2ms)
```

| Metric | Target | Acceptable | Warning |
|--------|--------|-----------|---------|
| Image prediction | <100ms | <150ms | >200ms |
| Batch prediction | <500ms for 5 | <750ms | >1000ms |
| API response | <50ms | <100ms | >200ms |
| Video frame rate | >1 fps | >0.5 fps | <0.5 fps |

---

## Manual Testing Instructions

For tests marked as 📋 Manual:

### Test 5.4: Complete Video Analysis
```python
import sys
sys.path.insert(0, 'training')
from video_analyzer import VideoForensicAnalyzer

analyzer = VideoForensicAnalyzer("backend/forensic_model.pkl")
result = analyzer.analyze_video("sample_video.mp4", frame_interval=5)

# Verify
assert result['frames_analyzed'] > 0
assert 'aggregated_prediction' in result
assert result['aggregated_prediction'] in [0, 1]
print("✅ Video analysis complete")
```

### Test 7.5: Real-time Webcam
```python
import sys
sys.path.insert(0, 'services')
from realtime_analyzer import RealtimeForensicAnalyzer

analyzer = RealtimeForensicAnalyzer("backend/forensic_model.pkl")
analyzer.run_webcam_analysis()
# Press 'q' to quit, 's' to screenshot
```

### Test 8.1: Full Image Pipeline
```python
import sys
sys.path.insert(0, 'training')
from predict_image import predict_image_with_explanation
from report_generator import ForensicReportGenerator
import joblib

model = joblib.load("backend/forensic_model.pkl")
pred, conf, feat, expl = predict_image_with_explanation("test.jpg", model)
report = ForensicReportGenerator.create_image_report(
    "test.jpg", pred, conf, feat, model.feature_importances_, expl
)
ForensicReportGenerator.save_report_json(report, "report.json")
ForensicReportGenerator.save_report_txt(report, "report.txt")
print("✅ Full pipeline complete")
```

---

## Test Report Location

After running tests, find results here:

```
TEST_RESULTS.json
├── timestamp: "2026-01-24 12:30:45"
├── total_tests: 13
├── passed: 13
├── failed: 0
├── pass_rate: 100.0
└── results: [
    {
      "test": "Test 1.1: Model Loading",
      "passed": true,
      "message": "Model loaded: 5.84MB"
    },
    ...
]
```

---

## Continuous Testing

### Run Tests After Changes
```bash
# After modifying code
python run_tests.py

# After git commits
python run_tests.py && git commit -m "Code change with test verification"
```

### Automated Testing with Watchers
```bash
# Watch for file changes and run tests
pip install pytest-watch
ptw -- run_tests.py
```

### Integration with CI/CD
```bash
# Example GitHub Actions / Jenkins
python run_tests.py --api || exit 1
python -m pytest  # If using pytest
```

---

## Troubleshooting Tests

### Issue: "Model file not found"
```bash
# Solution: Train the model first
cd training
python train_model.py
```

### Issue: "API server not running"
```bash
# Solution: Start API in separate terminal
cd backend
python forensic_api.py
# Keep this terminal open while running API tests
```

### Issue: "Test images not found"
```bash
# Solution: Ensure archive directory exists
ls archive/test/REAL/
ls archive/test/FAKE/
# Should show 100+ images in each directory
```

### Issue: "Permission denied" on report saving
```bash
# Solution: Create outputs directory with write permissions
mkdir -p outputs/test_reports
chmod 755 outputs/
# Try tests again
```

---

## Success Criteria

Your system is **READY FOR DEPLOYMENT** when:

✅ **Automated Tests Pass**
- [ ] 13/13 core tests pass
- [ ] Pass rate 100%
- [ ] No ❌ FAIL results
- [ ] TEST_RESULTS.json generated

✅ **Performance Acceptable**
- [ ] Image prediction < 100ms
- [ ] API response < 50ms
- [ ] Video frame rate > 1 fps

✅ **Core Functionality**
- [ ] Model loads and predicts correctly
- [ ] Explanations generated with contributing factors
- [ ] Reports save in JSON and TXT format

✅ **API Operational** (if using)
- [ ] Server starts without errors
- [ ] All endpoints respond correctly
- [ ] Error handling working

✅ **Features Consistent**
- [ ] Same image produces same prediction everywhere
- [ ] 26 features extracted consistently
- [ ] Explanations match predictions

---

## Next Steps After Testing

1. **All Tests Pass** → Ready for deployment
   ```bash
   python backend/forensic_api.py  # Deploy API
   ```

2. **Some Tests Fail** → Debug and fix issues
   - Review error messages in TEST_RESULTS.json
   - Check troubleshooting section above
   - Re-run tests

3. **Performance Issues** → Optimize
   - Check prediction speed with detailed timing
   - Consider batch processing for videos
   - Profile code bottlenecks

4. **Deploy to Production**
   - Use API server for REST endpoints
   - Update documentation
   - Set up monitoring/logging
   - Conduct security review

---

## Contact & Support

For issues with tests:
1. Check TEST_CASES.md for detailed test descriptions
2. Review error message in TEST_RESULTS.json
3. Run single test manually following TEST_CASES.md
4. Check requirements.txt for missing dependencies

---

**Last Updated:** January 24, 2026
**Test Framework:** Python unittest style
**Coverage:** 50+ test cases across 10 modules
