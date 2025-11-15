# CTT vs IRT Presentation Guide

**Duration**: 10-15 minutes
**Audience**: Mixed technical/non-technical
**Key Focus**: 1-PL Model, Item Difficulty Stability, Cross-Test Calibration, Score Interpretation

---

## Presentation Structure

### Slide Flow (Recommended)

**[Slide 0] Title Slide** (30 seconds)
- Title: "Classical Test Theory vs Item Response Theory"
- Subtitle: "Why IRT Changes How We Think About Testing"

---

**[Slide 1] The Problem: Raw Scores Depend on Test Difficulty** (1 minute)
- **Scenario**: Students take two different exams
- **CTT Issue**: Same student gets different raw scores
- **Show**: Demo 3 visualization (score interpretation)
- **Key Message**: "Raw scores aren't comparable across forms!"

---

**[Slide 2] CTT: What is it?** (1.5 minutes)
- **Classical Test Theory basics**:
  - Item Difficulty = Proportion Correct (p-value)
  - Item Discrimination = Correlation with total score
  - Reliability = Cronbach's alpha
  - Test Score = Sum of item responses

- **Limitation**: p-values are sample-dependent
- **Show**: Demo 1 left panels (CTT p-values changing)
- **Key Message**: "CTT metrics change based on who takes the test"

---

**[Slide 3] IRT: A Better Approach** (1.5 minutes)
- **Item Response Theory (1-PL/Rasch Model)**:
  - Item Difficulty = Fixed b-parameter (logit scale)
  - Person Ability = Ability estimate (theta)
  - Model: P(correct) = 1/(1 + exp(-(theta - b)))

- **Key Advantage**: Parameters are sample-independent!
- **Show**: Demo 1 right panels (stable IRT estimates)
- **Key Message**: "IRT item parameters don't change with sample!"

---

**[Slide 4] Item Difficulty Stability** (3-4 minutes)
- **Deep Dive**: Why stability matters
- **Show**: Demo 1 - Full visualization
  - CTT p-values across ability groups (varying)
  - IRT b-parameters (stable, same values)
  - Correlation analysis (why CTT isn't invariant)

- **Speaking Points**:
  - "Look at item A_001: p changes from 0.41 to 0.77 across groups"
  - "But the IRT b-parameter stays at 0.378 - stable!"
  - "This is because IRT models the underlying item difficulty"
  - "CTT just counts proportions - which depends on sample"

- **Why it Matters**:
  - Can confidently compare items across student groups
  - Build item banks with consistent metrics
  - Track item performance over years

- **Key Message**: "Stability → Reliability across time and samples"

---

**[Slide 5] Cross-Test Calibration** (4-5 minutes)
- **The Scenario**: You have two exam forms with some common items
- **The Goal**: Link them on a common scale

- **Show**: Demo 2 - Full visualization (Recommended, most impressive!)
  - Before equating: anchor items on different scales (scatter off-diagonal)
  - Equating procedure: mean-mean linking
  - After equating: anchor items aligned (scatter on diagonal)

- **Speaking Points**:
  - "These 10 anchor items appear on both forms"
  - "Form A is slightly harder than Form B"
  - "We calculate: Form B_mean - Form A_mean = 0.026"
  - "This becomes our equating constant"
  - "Now all Form A items are transformed to Form B scale"

- **Why CTT Can't Do This**:
  - No mathematical framework for score comparability
  - Raw score 20 on Form A ≠ Raw score 20 on Form B
  - Would need complex equating procedures (if possible at all)

- **Why IRT Enables This**:
  - Item parameters on metric scale
  - Anchor items directly link the forms
  - Mathematically principled

- **Key Message**: "IRT linking → Fair score comparisons across forms"

---

**[Slide 6] Score Interpretation Problem** (2-3 minutes)
- **The Challenge**: Interpreting student scores fairly
- **Show**: Demo 3 - Full visualization

- **Speaking Points**:
  - "Form A mean score: 21.5"
  - "Form B mean score: 20.8"
  - "Difference: -0.7 points - due to form difficulty, not student ability!"
  - "But both forms measure the same ability distribution"
  - "IRT solution: estimate ability (theta) instead of using raw score"

- **CTT Problem**:
  - Student A: 22 on Form A (above Form A mean)
  - Student B: 21 on Form B (below Form B mean)
  - Are they equally able? CTT doesn't tell us!

- **IRT Solution**:
  - Both get theta ≈ 0.3
  - We know they have similar ability
  - Forms are directly comparable

- **Key Message**: "Ability estimates beat raw scores for fairness"

---

**[Slide 7] Comprehensive Comparison** (1-2 minutes)
- **Show**: Demo 4 - Full comparison visualization
- **Quick Summary**:
  - Left: CTT metrics (varying distributions)
  - Right: IRT metrics (stable, comparable)
  - Bottom: Calibration process

- **Key Message**: "IRT solves three critical problems CTT has"

---

**[Slide 8] Practical Implications** (1 minute)
- **When to Use CTT**:
  - Quick assessments (fewer than 20 items)
  - One-time tests
  - When interpretability > precision

- **When to Use IRT**:
  - Item banking / test assembly
  - Multiple test forms
  - Adaptive testing
  - Long-term testing programs
  - Need fair comparisons across forms

- **Reality**: Modern large-scale testing uses IRT
  - SAT, ACT, GRE, GMAT all use IRT
  - Educational assessments worldwide

---

**[Slide 9] Key Takeaways** (1 minute)
1. **CTT p-values are sample-dependent**
2. **IRT item parameters are invariant**
3. **Cross-test calibration requires IRT framework**
4. **Fair score comparison needs ability estimates, not raw scores**
5. **IRT enables sophisticated assessment systems**

---

**[Slide 10] Questions?** (Remaining time)
- Ready to discuss
- Have stats ready from console output

---

## Console Output to Reference

Each demo prints detailed statistics. Key numbers to mention:

**Demo 1 Output**:
```
CTT p-value changes: A_001: Low=0.410 Med=0.600 High=0.770
IRT b-parameters (stable): A_001: b=0.378
```
→ "Notice the p-value varies widely, but the b-parameter is the same"

**Demo 2 Output**:
```
Form A Mean Difficulty (before): 0.165
Form A Mean Difficulty (after): 0.191
Equating constant: 0.026
RMSE: 0.205
```
→ "That constant (0.026) is what we use to transform all Form A items"

**Demo 3 Output**:
```
Form A mean score: 21.49
Form B mean score: 20.83
Difference: -0.66 points (due to form difficulty!)

IRT Mean ability: 0.000 (same scale for both!)
```
→ "Different raw scores, same ability estimates!"

**Demo 4 Output**:
```
CTT alpha: 0.851, 0.856 (similar but different scales)
IRT theta: same 0.000 mean (identical scale!)
```
→ "Forms are on completely different metrics in CTT, but same in IRT"

---

## Presentation Tips

### Visual Presentation
- **Display size**: Visualizations are 300 DPI, suitable for projection
- **Color scheme**: Consistent throughout (seaborn style)
- **Readability**: Clear fonts and legends on all plots

### Verbal Delivery
1. **Start with the problem** (Slide 1-2): Hook audience with real issue
2. **Build context** (Slide 3-4): Explain why stability matters
3. **Show the solution** (Slide 5-7): How IRT solves each problem
4. **Wrap up** (Slide 8-10): Practical implications

### Engagement
- **Ask questions**: "What score difference is too big?" (before Slide 6)
- **Point to data**: Use specific numbers from visualizations
- **Use analogies**: "Like having a ruler that changes length" (for CTT)
- **Highlight impact**: "Every large-scale test uses this" (Slide 8)

### Timing (10-15 minutes target)
- Slides 0-2: 2 minutes (hook, problem)
- Slides 3-4: 3 minutes (CTT vs IRT basics)
- Slide 5: 5 minutes (difficulty stability - most complex)
- Slide 6: 3 minutes (cross-test calibration - most impressive)
- Slide 7: 2 minutes (score interpretation - ties it together)
- Slide 8: 1 minute (practical use)
- Slides 9-10: 1-2 minutes (wrap up, questions)

---

## Quick Reference: What Each Demo Shows

| Demo | Main Message | Key Visualization | Duration |
|------|-------------|-------------------|----------|
| **Demo 1** | Item difficulty stability | CTT p-values vs IRT b-parameters across ability groups | 5 min |
| **Demo 2** | Cross-test calibration | Before/after equating, anchor items alignment | 4 min |
| **Demo 3** | Score interpretation | Raw score distributions vs ability estimates | 3 min |
| **Demo 4** | Comprehensive summary | All key metrics side-by-side | 2 min |

---

## Handling Questions

**Q: "Can't CTT do this with more items?"**
A: "More items improve reliability, but don't solve the sample-dependency problem. CTT p-values will still change with sample ability."

**Q: "How many anchor items do we need?"**
A: "At least 5-10 for stable equating. More items = better linking. We use 10 in this example."

**Q: "Is 1-PL too simple?"**
A: "It's simpler, but perfect for showing these concepts. 2-PL and 3-PL add complexity for diminishing returns in most cases."

**Q: "How do we implement this?"**
A: "Use packages like 'py-irt' or 'mirt' in R, or implement custom code. This system is a teaching tool."

**Q: "Isn't CTT still used?"**
A: "Yes! For quick classroom tests. But all standardized tests use IRT."

---

## Files to Have Open During Presentation

1. **visualization/01_difficulty_stability.png** - Demo 1
2. **visualization/02_cross_test_calibration.png** - Demo 2
3. **visualization/03_score_interpretation.png** - Demo 3
4. **visualization/04_comprehensive_comparison.png** - Demo 4
5. **Console output** from running demos (for statistics)

---

## Practice Run

Before your actual presentation:
1. Run all four demos in sequence
2. Note the printed statistics
3. Open each visualization in sequence
4. Time your talking points for each
5. Practice pointing to specific elements

**Total execution time**: ~2-3 minutes
**Presentation time**: 10-15 minutes

---

**Good luck with your presentation!**

For questions or customization, modify the demo scripts in `examples/` directory.
