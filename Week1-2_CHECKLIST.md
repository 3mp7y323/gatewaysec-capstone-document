# TUẦN 1-2 CHECKLIST - THEO DÕI TIẾN ĐỘ

## 📅 Timeline: 07/05 - 20/05/2026

---

## 🗓️ NGÀY 1-2: Setup Môi trường (Thứ 3-4)

### Environment Setup
- [ ] Python 3.9+ installed on Windows
- [ ] PATH configured correctly
- [ ] Virtual environment created (`venv`)
- [ ] Virtual environment activated

### Project Structure
- [ ] Main project folder created: `AI-HIDS-Project`
- [ ] Subfolders created: data, notebooks, models, scripts, docs, tests
- [ ] requirements.txt created

### Dependencies
- [ ] pandas installed
- [ ] numpy installed
- [ ] scikit-learn installed
- [ ] matplotlib installed
- [ ] seaborn installed
- [ ] jupyter installed
- [ ] All dependencies verified (no errors)

### Dataset
- [ ] CICIDS2017 dataset downloaded (~7GB)
- [ ] Dataset extracted to `data/raw/`
- [ ] 7 CSV files confirmed present
- [ ] Test load successful

### Jupyter Setup
- [ ] Jupyter kernel created
- [ ] Jupyter notebook launched
- [ ] Test notebook created and works

**Time spent**: _____ hours  
**Issues encountered**: _________________________________  
**Status**: ⬜ Not Started | ⬜ In Progress | ⬜ Completed

---

## 🗓️ NGÀY 3-5: EDA (Thứ 5-CN)

### Data Loading
- [ ] All 7 CSV files loaded
- [ ] Files concatenated successfully
- [ ] Total shape confirmed: ~2.8M rows, 79 columns
- [ ] Label column identified

### Basic Analysis
- [ ] Dataset info printed
- [ ] Data types analyzed
- [ ] Label distribution calculated
- [ ] Benign vs Malicious ratio: ~80/20

### Quality Checks
- [ ] Missing values checked
- [ ] Infinite values identified
- [ ] Duplicate count calculated
- [ ] Outliers identified

### Visualizations
- [ ] Label distribution bar chart
- [ ] Benign vs Malicious pie chart
- [ ] Feature distribution plots (sample features)
- [ ] Correlation heatmap created

### Analysis
- [ ] Attack type characteristics analyzed
- [ ] Top correlated features identified
- [ ] Statistical summary generated

### Documentation
- [ ] EDA summary saved (JSON)
- [ ] Feature documentation created (`docs/feature_documentation.md`)
- [ ] Key findings documented
- [ ] EDA notebook saved and committed

**Time spent**: _____ hours  
**Key findings**: _________________________________  
**Status**: ⬜ Not Started | ⬜ In Progress | ⬜ Completed

---

## 🗓️ NGÀY 6-8: Data Preprocessing (Thứ 2-3)

### Script Creation
- [ ] preprocessing.py created
- [ ] CICIDSPreprocessor class implemented
- [ ] All methods implemented:
  - [ ] load_data()
  - [ ] handle_missing_values()
  - [ ] handle_infinite_values()
  - [ ] remove_duplicates()
  - [ ] encode_labels()
  - [ ] normalize_features()
  - [ ] save_processed_data()

### Preprocessing Execution
- [ ] Pipeline executed successfully
- [ ] Missing values handled (if any)
- [ ] Infinite values replaced
- [ ] Duplicates removed (~1-2%)
- [ ] Labels encoded (0-14)
- [ ] Features normalized (StandardScaler)

### Output Files
- [ ] processed_data.csv created
- [ ] scaler.pkl saved
- [ ] label_encoder.pkl saved
- [ ] Files verified (no corruption)

### Utilities
- [ ] preprocessing_utils.py created
- [ ] Helper functions implemented:
  - [ ] load_processed_data()
  - [ ] load_scaler()
  - [ ] load_label_encoder()
  - [ ] create_binary_labels()
  - [ ] sample_balanced_data()

### Verification
- [ ] Verification notebook created
- [ ] No missing values confirmed
- [ ] No infinite values confirmed
- [ ] Label encoding verified
- [ ] Normalization checked

**Time spent**: _____ hours  
**Rows removed**: _____ (due to duplicates)  
**Status**: ⬜ Not Started | ⬜ In Progress | ⬜ Completed

---

## 🗓️ NGÀY 9-12: Feature Selection (Thứ 4-CN)

### Setup
- [ ] feature_selection.ipynb created
- [ ] Data loaded successfully
- [ ] X, y separated
- [ ] Initial feature count: 78

### Method 1: Variance Filtering
- [ ] Variance calculated for all features
- [ ] Low variance threshold set (0.01)
- [ ] Low variance features removed
- [ ] Remaining features: ~60-70

### Method 2: Correlation Filtering
- [ ] Correlation matrix calculated
- [ ] High correlation threshold set (0.95)
- [ ] Highly correlated features removed
- [ ] Remaining features: ~40-50

### Method 3: Feature Importance
- [ ] Random Forest trained (sample data)
- [ ] Feature importance calculated
- [ ] Features ranked by importance
- [ ] Top 30 features selected

### Final Selection
- [ ] Final 30 features confirmed
- [ ] Feature list saved (JSON)
- [ ] Feature list saved (TXT)
- [ ] Feature importance visualized

### Final Dataset
- [ ] final_training_data.csv created
- [ ] Dataset verified (30 features + 2 labels)
- [ ] File size checked (~smaller than original)

### Documentation
- [ ] Feature selection report created
- [ ] Selection criteria documented
- [ ] Top 10 features listed

### Utilities Update
- [ ] load_selected_features() added
- [ ] load_final_training_data() added
- [ ] prepare_train_data() added
- [ ] Functions tested successfully

**Time spent**: _____ hours  
**Final feature count**: 30  
**Status**: ⬜ Not Started | ⬜ In Progress | ⬜ Completed

---

## 📊 TUẦN 1-2 SUMMARY

### Overall Progress
- [ ] All 4 phases completed (Setup, EDA, Preprocessing, Feature Selection)
- [ ] All deliverables created
- [ ] No blockers remaining

### Key Deliverables
- [ ] `data/processed/final_training_data.csv` ⭐
- [ ] `data/features/selected_features.json`
- [ ] `scripts/preprocessing.py`
- [ ] `scripts/preprocessing_utils.py`
- [ ] `notebooks/EDA_analysis.ipynb`
- [ ] `notebooks/feature_selection.ipynb`
- [ ] `docs/feature_documentation.md`
- [ ] `docs/feature_selection_report.txt`

### Dataset Statistics (Final)
- Total Records: ~2.8M (after removing duplicates)
- Features: 30 (selected from 78)
- Labels: 15 attack types + Benign
- File Size: ~XXX MB
- Ready for ML: ✅ Yes

### Time Tracking
- Total hours spent: _____ hours
- Average hours/day: _____ hours
- Ahead/Behind schedule: _____

### Lessons Learned
1. _________________________________
2. _________________________________
3. _________________________________

### Issues & Solutions
| Issue | Solution | Status |
|-------|----------|--------|
| _____ | ________ | ✅/❌  |
| _____ | ________ | ✅/❌  |

---

## ✅ READY FOR NEXT PHASE?

### Pre-requisites for Tuần 3-4 (ML Models)
- [ ] final_training_data.csv exists and verified
- [ ] Selected features (30) documented
- [ ] Preprocessing pipeline tested
- [ ] All utilities working
- [ ] No data quality issues

### Next Steps Preview
**Tuần 3-4 Goals:**
1. Train Random Forest baseline (Accuracy ≥ 85%)
2. Train Isolation Forest
3. Model evaluation and comparison
4. Save trained models

**Estimated time**: 7-10 days

---

## 📝 NOTES

**Important reminders:**
- Backup files regularly to cloud/USB
- Keep venv activated when working
- Document any deviations from plan
- Update this checklist daily

**Contact for help:**
- Python issues: Stack Overflow, Python docs
- ML questions: scikit-learn documentation
- Dataset issues: CICIDS2017 official page

---

**Last updated**: __________  
**Next review**: __________

**Overall Status**: ⬜ On Track | ⬜ Delayed | ⬜ Ahead of Schedule
