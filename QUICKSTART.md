# Quick Start Guide

**Goal**: Get presentation-ready visualizations in 5 minutes

## Step 1: Generate Visualizations (2 minutes)

```bash
cd examples
python demo_1_difficulty_stability.py
python demo_2_cross_test_calibration.py
python demo_3_score_interpretation.py
python demo_4_comprehensive_comparison.py
```

Or all at once:
```bash
python demo_1_difficulty_stability.py && \
python demo_2_cross_test_calibration.py && \
python demo_3_score_interpretation.py && \
python demo_4_comprehensive_comparison.py
```

**Result**: Four PNG files in `visualization/` directory
- `01_difficulty_stability.png`
- `02_cross_test_calibration.png`
- `03_score_interpretation.png`
- `04_comprehensive_comparison.png`

## Step 2: Open Visualizations

Windows:
```bash
explorer visualization\
```

Or manually open:
- `C:\Users\vidar\PycharmProjects\irt_ctt\visualization\` in file explorer

## Step 3: Use in Your Presentation

### Option A: Insert into PowerPoint/Slides
1. Add the PNG files to your slides
2. Use PRESENTATION_GUIDE.md for script/talking points

### Option B: Display During Live Presentation
1. Open each PNG in image viewer or browser
2. Display full-screen
3. Follow PRESENTATION_GUIDE.md for timing

## What Each Visualization Shows

### 01_difficulty_stability.png (5 min topic)
**Key insight**: CTT p-values change by ability group; IRT b-parameters stay stable

**What to say**:
- "Notice on the left, the p-values vary across groups"
- "But on the right, the IRT estimates are all the same"
- "This is why IRT is more reliable for comparing items"

### 02_cross_test_calibration.png (4 min topic)
**Key insight**: How to link two exam forms using anchor items

**What to say**:
- "Left side: anchor items on different scales (before)"
- "Right side: aligned on common scale (after)"
- "This enables fair comparison of Form A and Form B"

### 03_score_interpretation.png (3 min topic)
**Key insight**: Same ability = different raw scores; solution is ability estimates

**What to say**:
- "Different forms have different difficulties"
- "Raw scores can't be compared fairly"
- "But IRT ability estimates are on the same scale"

### 04_comprehensive_comparison.png (2 min topic)
**Key insight**: Summary of all key differences

**What to say**:
- "Left panels: CTT approach (sample-dependent)"
- "Right panels: IRT approach (sample-independent)"
- "Bottom: how calibration works"

## Presentation Script (10-15 minutes)

### Opening (1 minute)
"Today I want to show you why the way we score tests has evolved. Classical Test Theory served us well, but Item Response Theory changes everything."

### Problem (1-2 minutes)
"Imagine two students. They take different exam forms. One gets a score of 22, the other gets 20. Are they equally able? In Classical Test Theory, we can't tell for sure because the forms have different difficulties."

**Show**: 03_score_interpretation.png
"Look at the distributions. Form A and Form B have different means. Raw scores alone don't tell us about true ability."

### Solution: Item Stability (5 minutes)
"IRT solves this by making item properties stable. Let me show you what I mean."

**Show**: 01_difficulty_stability.png
"On the left, you see how CTT p-values change depending on who takes the test. The same item has different p-values for different ability groups. But on the right, the IRT estimates are constant - the same b-parameter regardless of group. That's the power of IRT."

### Proof: Cross-Test Calibration (4 minutes)
"And here's why this matters practically. If we have multiple forms..."

**Show**: 02_cross_test_calibration.png
"These 10 anchor items appear on both forms. Before equating, they're on different scales - see how the dots are off the diagonal? But IRT lets us link them. The equating constant is just the difference in the means. Now everything's on the same scale. Form A and Form B are directly comparable."

### Summary (2 minutes)
**Show**: 04_comprehensive_comparison.png
"Here's the full picture. CTT treats each form independently - different means, different standards. IRT puts everyone on the same ability scale, making comparisons fair and enabling sophisticated testing systems."

### Closing (1 minute)
"That's why every major standardized test - SAT, ACT, GRE, GMAT - uses IRT. It's not just theory, it's how modern assessment actually works."

## Statistics to Reference

From console output, you can mention:
- "The p-values change from 0.41 to 0.77 across groups"
- "But the IRT estimate stays at 0.38"
- "We need 10 anchor items to link the forms"
- "The correlation of raw scores across forms is only 0.86"
- "But IRT estimates have perfect correlation (same scale)"

## Customization Tips

### Change Sample Size
Edit in `examples/demo_*.py`:
```python
n_students=300  # Change to 100, 500, 1000, etc.
```

### Use Fewer/More Items
```python
n_unique_items=30      # Change to 20, 40, 50, etc.
n_anchor_items=10      # Change to 5, 15, 20, etc.
```

### Change Color Scheme
Edit `seaborn` style at top of demo files:
```python
sns.set_style("whitegrid")  # Try "darkgrid", "white", "dark"
```

## Troubleshooting

**Q: Visualizations look wrong?**
A: Delete the PNG files and regenerate them.

**Q: Script is slow?**
A: That's normal for IRT estimation. Run once and save PNGs, then reuse.

**Q: Can I modify the plots?**
A: Yes! Each demo script has matplotlib code - edit the visualization section.

**Q: What if I want different data?**
A: Change parameters in `generate_two_forms_with_anchor()` call.

## Files You Need

For a minimal presentation:
1. `visualization/01_difficulty_stability.png`
2. `visualization/02_cross_test_calibration.png`
3. `visualization/03_score_interpretation.png`
4. `visualization/04_comprehensive_comparison.png`
5. `PRESENTATION_GUIDE.md` (for talking points)

That's it! Everything else is supporting documentation.

## Two-Minute Elevator Pitch

"Item Response Theory works like a universal ruler for test scores. Classical Test Theory uses different rulers for different tests, so you can't compare scores fairly. IRT puts everything on the same scale, which is why it's used for all major standardized tests."

---

**Ready? Run the demos and you're good to go!**
