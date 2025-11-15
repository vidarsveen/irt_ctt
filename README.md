# CTT vs IRT: Visual Demonstration System

A comprehensive Python system for demonstrating the differences between Classical Test Theory (CTT) and Item Response Theory (IRT), with a focus on the 1-PL (Rasch) model and cross-test calibration.

## Overview

This project generates synthetic exam data and creates publication-quality visualizations that effectively demonstrate:
- **Item Difficulty Stability**: How IRT item parameters remain sample-independent while CTT p-values change
- **Cross-Test Calibration**: How IRT enables linking multiple exam forms using anchor items
- **Score Interpretation**: How IRT provides invariant ability scales vs CTT's form-dependent raw scores

Perfect for a 10-15 minute presentation on CTT vs IRT methodologies.

## Project Structure

```
irt_ctt/
├── src/
│   ├── data_structures.py      # Item, Exam, Submission, Dataset classes
│   ├── synthetic_data.py       # Synthetic exam data generation
│   ├── ctt_model.py            # CTT analysis (p-values, discrimination, reliability)
│   ├── irt_model.py            # 1-PL IRT model (fast heuristic estimation)
│   └── calibration.py          # Cross-test calibration & equating
├── examples/
│   ├── demo_1_difficulty_stability.py              # Demo 1: Item difficulty stability
│   ├── demo_2_cross_test_calibration.py            # Demo 2: Cross-test calibration
│   ├── demo_3_score_interpretation.py              # Demo 3: Score interpretation
│   └── demo_4_comprehensive_comparison.py          # Demo 4: Comprehensive comparison
├── visualization/
│   ├── 01_difficulty_stability.png
│   ├── 02_cross_test_calibration.png
│   ├── 03_score_interpretation.png
│   └── 04_comprehensive_comparison.png
├── requirements.txt
└── README.md
```

## Installation

```bash
pip install -r requirements.txt
```

## Running the Demos

Each demo script generates a single high-quality visualization and prints detailed statistics:

```bash
cd examples

# Demo 1: Item Difficulty Stability (5 min talk)
python demo_1_difficulty_stability.py

# Demo 2: Cross-Test Calibration (3 min talk)
python demo_2_cross_test_calibration.py

# Demo 3: Score Interpretation (3 min talk)
python demo_3_score_interpretation.py

# Demo 4: Comprehensive Comparison (Conclusion/Summary)
python demo_4_comprehensive_comparison.py
```

Or run all at once:
```bash
python demo_1_difficulty_stability.py && \
python demo_2_cross_test_calibration.py && \
python demo_3_score_interpretation.py && \
python demo_4_comprehensive_comparison.py
```

All visualizations are saved to `visualization/` directory as high-resolution PNG files suitable for presentations.

## Visualization Descriptions

### Demo 1: Difficulty Stability (01_difficulty_stability.png)

**Message**: "IRT item parameters are invariant to sample characteristics"

**Shows**:
- CTT p-values vary across ability groups (low, medium, high)
- IRT b-parameters remain stable across groups
- Correlations of CTT p-values across groups (~0.9-1.0)
- Why this matters for cross-test comparisons

**Talking Points**:
- CTT p-value depends on who takes the test
- IRT difficulty is a fixed property of the item
- Enables fair comparison of items across different student populations
- Foundation for item banking and test assembly

**Duration**: ~5 minutes

---

### Demo 2: Cross-Test Calibration (02_cross_test_calibration.png)

**Message**: "IRT enables linking different test forms using anchor items"

**Shows**:
- Before equating: anchor items on different scales
- Mean-mean equating procedure (linking constant)
- After equating: anchor items aligned on common scale
- How all items from Form A get transformed to Form B scale

**Talking Points**:
- CTT cannot directly compare raw scores across forms
- IRT allows mathematical linking using shared items
- Enables fair score comparisons across multiple forms
- Critical for maintaining test equity over time
- Practical for building item banks

**Duration**: ~4 minutes

---

### Demo 3: Score Interpretation (03_score_interpretation.png)

**Message**: "Same student ability = different raw scores on different forms"

**Shows**:
- Distribution of raw scores (different for each form)
- Distribution of ability estimates (same scale for both forms)
- Scatter plot: same student, different raw scores
- Correlations between raw scores and ability

**Talking Points**:
- Problem: Raw score of 25 on easy test vs hard test?
- Solution: Ability estimates on common scale
- Same ability gets different raw scores (form-dependent)
- IRT ability is form-independent
- Enables fair score comparisons and student growth tracking

**Duration**: ~3 minutes

---

### Demo 4: Comprehensive Comparison (04_comprehensive_comparison.png)

**Message**: "Summary of key CTT vs IRT differences"

**Shows**:
- Item difficulty distributions (CTT vs IRT)
- Person ability/score distributions
- Item characteristic curves (ICC)
- Anchor item linking comparison
- Summary statistics and key insights

**Talking Points**:
- Visual synthesis of all key concepts
- CTT metrics vs IRT metrics
- Practical implications for assessment
- When to use each approach

**Duration**: ~2 minutes (conclusion)

---

## Key Concepts for Your Presentation

### Classical Test Theory (CTT)
- **Item Difficulty**: Proportion correct (p-value)
- **Sample-Dependent**: p-values vary with student ability level
- **Score Interpretation**: Raw scores, total scores
- **Linking**: Difficult/impossible without sophisticated methods
- **Reliability**: Cronbach's alpha, split-half

### Item Response Theory (1-PL/Rasch Model)
- **Item Difficulty**: Logit scale (b-parameter)
- **Sample-Independent**: Same b regardless of sample ability
- **Score Interpretation**: Ability estimates (theta) on invariant scale
- **Linking**: Direct using common-item equating
- **Precision**: Varies across ability range (Test Information Function)

### Cross-Test Calibration
- **What**: Linking two test forms on a common scale
- **How**: Use anchor items (items appearing on both forms)
- **Method**: Mean-mean or mean-sigma equating
- **Why**: Enables fair comparison, item banking, score tracking

## Technical Details

### Data Generation
- Creates two exam forms (Form A & B) with 30 unique items each + 10 anchor items
- Generates synthetic student responses using 1-PL IRT model
- 300 students with normally distributed abilities (M=0, SD=1)

### IRT Estimation
- **Fast Mode** (default): Heuristic estimation for quick results
  - Item difficulties from logit-transformed p-values
  - Student abilities from normalized raw scores
  - Suitable for demonstrations and presentations

- **Full JMLE Mode**: Joint Maximum Likelihood Estimation
  - Iterative optimization for parameter estimation
  - More accurate but slower
  - Set `fast_mode=False` in `estimate_parameters()`

### Calibration Methods
- **Mean-Mean**: Aligns means of anchor item difficulties
- **Mean-Sigma**: Aligns both means and standard deviations (more sophisticated)

## Customization

### Change Sample Size
Edit the `generate_two_forms_with_anchor()` call in examples:
```python
n_students=300  # Change to desired sample size
```

### Change Number of Items
```python
n_unique_items=30     # Unique items per form
n_anchor_items=10     # Shared anchor items
```

### Use Full JMLE Estimation
In any demo, modify the estimate_parameters call:
```python
irt_diffs, irt_abilities = irt.estimate_parameters(
    "Form_A",
    fast_mode=False,  # Use full JMLE
    n_iterations=3    # Fewer iterations for speed
)
```

### Change Plot Style
Edit colors, fonts, and layout in the visualization code sections.

## For Your Presentation

### Suggested Flow (10-15 minutes)
1. **Introduction** (1 min)
   - "Let's see how CTT and IRT approach testing differently"

2. **Demo 1** (5 min)
   - "Here's why item difficulty matters..."
   - Show how p-values change but b-parameters stay stable

3. **Demo 2** (4 min)
   - "This is the game-changer: linking exam forms"
   - Show anchor items enabling calibration

4. **Demo 3** (3 min)
   - "Same student, different scores - why that's a problem"
   - Show how IRT solves this

5. **Demo 4** (1-2 min)
   - Wrap up with comprehensive comparison

6. **Discussion** (1 min)
   - Q&A and implications

### Tips
- Have the PNG files open in an image viewer or slide deck
- Point to specific patterns in the plots
- Use the printed statistics (printed to console) to highlight key numbers
- The visualizations are high-resolution (300 DPI) - suitable for printing

## Python Version & Dependencies
- Python 3.8+
- numpy >= 1.21.0
- scipy >= 1.7.0
- pandas >= 1.3.0
- matplotlib >= 3.4.0
- seaborn >= 0.11.0

## Notes

- The fast IRT estimation mode uses heuristics that are sufficient for demonstration but less precise than full JMLE
- For publication-quality research, use `fast_mode=False` and increase iterations
- Synthetic data is generated reproducibly with `random_seed=42`
- All visualizations use seaborn styling for consistency

## Future Enhancements

- Add 2-PL model (separate difficulty and discrimination parameters)
- Add 3-PL model (with guessing parameter)
- Implement Test Information Function (TIF) visualization
- Add Person-Item Map (Wright Map) visualization
- Support for real exam data import
- Interactive Jupyter notebooks for exploration

---

**Created for: CTT vs IRT Presentation**
**Use Case**: 10-15 minute technical presentation/demonstration
**Audience**: Mixed technical and non-technical
