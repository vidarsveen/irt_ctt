"""
Demo 3: Score Interpretation and Invariance
===========================================

Demonstrates that IRT ability estimates are on an invariant scale while
CTT raw scores depend on the difficulty of the test form.

The same student ability results in different raw scores on different forms,
making score interpretation confusing with CTT.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from src.synthetic_data import SyntheticDataGenerator
from src.ctt_model import CTTAnalysis
from src.irt_model import OneParameterLogisticModel


def main():
    # Generate synthetic data
    print("Generating synthetic exam data...")
    generator = SyntheticDataGenerator(random_seed=42)
    dataset = generator.generate_two_forms_with_anchor(
        form1_id="Form_A",
        form2_id="Form_B",
        n_unique_items=30,
        n_anchor_items=10,
        n_students=300,  # Reduced for faster demo
        ability_mean=0.0,
        ability_std=1.0
    )

    # Perform analyses
    print("Performing CTT and IRT analyses...")
    ctt = CTTAnalysis(dataset)
    irt = OneParameterLogisticModel(dataset)

    ctt_stats_a = ctt.get_test_statistics("Form_A")
    ctt_stats_b = ctt.get_test_statistics("Form_B")

    irt_diffs_a, irt_abilities = irt.estimate_parameters("Form_A")
    irt_diffs_b, _ = irt.estimate_parameters("Form_B")

    # Get student data who took both forms
    submissions_a = dataset.get_form_submissions("Form_A")
    submissions_b = dataset.get_form_submissions("Form_B")

    # Create mapping of students to their submissions
    student_to_sub_a = {sub.student_id: sub for sub in submissions_a}
    student_to_sub_b = {sub.student_id: sub for sub in submissions_b}

    # Find students who took both
    students_both = set(student_to_sub_a.keys()) & set(student_to_sub_b.keys())

    # Prepare data for selected students
    selected_students = sorted(list(students_both))[:100]  # Use first 100 for clarity

    raw_scores_a = [student_to_sub_a[sid].get_raw_score() for sid in selected_students]
    raw_scores_b = [student_to_sub_b[sid].get_raw_score() for sid in selected_students]
    abilities = [irt_abilities[sid] for sid in selected_students]

    # Create visualization
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('Score Interpretation: CTT vs IRT\nSame Student Ability - Different Scores',
                 fontsize=16, fontweight='bold')

    # --- Plot 1: Raw score distributions ---
    ax = axes[0, 0]

    ax.hist([s.get_raw_score() for s in submissions_a], bins=15, alpha=0.6, label='Form A', color='#1f77b4')
    ax.hist([s.get_raw_score() for s in submissions_b], bins=15, alpha=0.6, label='Form B', color='#ff7f0e')

    ax.axvline(ctt_stats_a['mean_score'], color='#1f77b4', linestyle='--', linewidth=2,
               label=f"Form A mean: {ctt_stats_a['mean_score']:.1f}")
    ax.axvline(ctt_stats_b['mean_score'], color='#ff7f0e', linestyle='--', linewidth=2,
               label=f"Form B mean: {ctt_stats_b['mean_score']:.1f}")

    ax.set_xlabel('Raw Score', fontsize=11, fontweight='bold')
    ax.set_ylabel('Frequency', fontsize=11)
    ax.set_title('CTT: Raw Score Distributions\n(Different because forms have different difficulties)',
                 fontsize=12, fontweight='bold')
    ax.legend(fontsize=9)
    ax.grid(axis='y', alpha=0.3)

    # --- Plot 2: Ability distribution (IRT) ---
    ax = axes[0, 1]

    all_abilities = list(irt_abilities.values())
    ax.hist(all_abilities, bins=20, alpha=0.7, color='#2ca02c', edgecolor='black')

    ax.axvline(np.mean(all_abilities), color='darkgreen', linestyle='--', linewidth=2,
               label=f"Mean: {np.mean(all_abilities):.3f}")
    ax.axvline(0, color='black', linestyle=':', linewidth=1.5, alpha=0.5)

    ax.set_xlabel('Ability Estimate (theta)', fontsize=11, fontweight='bold')
    ax.set_ylabel('Frequency', fontsize=11)
    ax.set_title('IRT: Ability Estimates\n(Same scale for all students, regardless of form)',
                 fontsize=12, fontweight='bold')
    ax.legend(fontsize=9)
    ax.grid(axis='y', alpha=0.3)

    # --- Plot 3: Scatter - raw scores A vs B (same students) ---
    ax = axes[1, 0]

    scatter = ax.scatter(raw_scores_a[:100], raw_scores_b[:100], s=80, alpha=0.6,
                        c=abilities[:100], cmap='RdYlGn', edgecolors='black', linewidths=0.5)

    # Add diagonal line (perfect agreement)
    lim = [min(min(raw_scores_a), min(raw_scores_b)), max(max(raw_scores_a), max(raw_scores_b))]
    ax.plot(lim, lim, 'k--', alpha=0.5, linewidth=1.5, label='Same score on both forms')

    ax.set_xlabel('Raw Score on Form A', fontsize=11, fontweight='bold')
    ax.set_ylabel('Raw Score on Form B', fontsize=11, fontweight='bold')
    ax.set_title('CTT Problem: Same Student = Different Raw Scores',
                 fontsize=12, fontweight='bold')
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)

    cbar = plt.colorbar(scatter, ax=ax)
    cbar.set_label('Ability (θ)', fontweight='bold')

    # --- Plot 4: Key insight and implications ---
    ax = axes[1, 1]
    ax.axis('off')

    insight_text = f"""
INTERPRETATION PROBLEM (CTT):

Same Student, Two Forms:
  • Ability same (true θ)
  • Score Form A: {ctt_stats_a['mean_score']:.1f} (avg)
  • Score Form B: {ctt_stats_b['mean_score']:.1f} (avg)
  • Raw scores DIFFER!

Why? Forms have different difficulties:
  • Form A avg difficulty: {np.mean(list(ctt.item_difficulty('Form_A').values())):.3f}
  • Form B avg difficulty: {np.mean(list(ctt.item_difficulty('Form_B').values())):.3f}

SOLUTION (IRT):

Same Student, Two Forms:
  • Score Form A: varies
  • Score Form B: varies
  • Ability estimate: SAME!
  • Θ ≈ {np.mean(all_abilities):.2f} (common scale)

Consequences:

CTT Issues:
✗ Raw scores not comparable
✗ Can't use item bank
✗ Hard to track growth

IRT Advantages:
✓ Ability on invariant scale
✓ Forms fully comparable
✓ Enable adaptive testing
✓ Fair score interpretation
"""

    ax.text(0.05, 0.95, insight_text, transform=ax.transAxes, fontsize=9,
            verticalalignment='top', fontfamily='monospace',
            bbox=dict(boxstyle='round', facecolor='lightcyan', alpha=0.7))

    plt.tight_layout()
    plt.savefig('../visualization/03_score_interpretation.png', dpi=300, bbox_inches='tight')
    print(f"Saved: ../visualization/03_score_interpretation.png")

    plt.close()  # Close without displaying

    # Print detailed analysis
    print("\n" + "="*70)
    print("SCORE INTERPRETATION ANALYSIS")
    print("="*70)

    print("\nFORM A:")
    print(f"  Test length: {ctt_stats_a['n_items']} items")
    print(f"  Mean raw score: {ctt_stats_a['mean_score']:.2f}")
    print(f"  SD raw score: {ctt_stats_a['std_score']:.2f}")
    print(f"  Mean item difficulty: {np.mean(list(ctt.item_difficulty('Form_A').values())):.3f}")

    print("\nFORM B:")
    print(f"  Test length: {ctt_stats_b['n_items']} items")
    print(f"  Mean raw score: {ctt_stats_b['mean_score']:.2f}")
    print(f"  SD raw score: {ctt_stats_b['std_score']:.2f}")
    print(f"  Mean item difficulty: {np.mean(list(ctt.item_difficulty('Form_B').values())):.3f}")

    print("\nRaw Score Difference (B - A):")
    score_diff = ctt_stats_b['mean_score'] - ctt_stats_a['mean_score']
    print(f"  Mean difference: {score_diff:.2f} points")
    print(f"  This is due to form difficulty, NOT student ability!")

    print("\nIRT Ability Estimates (Form A):")
    print(f"  Mean ability: {np.mean(all_abilities):.3f}")
    print(f"  SD ability: {np.std(all_abilities, ddof=1):.3f}")
    print(f"  Range: [{np.min(all_abilities):.2f}, {np.max(all_abilities):.2f}]")

    # Correlation analysis
    corr_a_b = np.corrcoef(raw_scores_a, raw_scores_b)[0, 1]
    corr_a_theta = np.corrcoef(raw_scores_a, abilities)[0, 1]
    corr_b_theta = np.corrcoef(raw_scores_b, abilities)[0, 1]

    print(f"\nCorrelations:")
    print(f"  Raw Score A vs B: {corr_a_b:.3f}")
    print(f"  Raw Score A vs Ability: {corr_a_theta:.3f}")
    print(f"  Raw Score B vs Ability: {corr_b_theta:.3f}")
    print(f"  (Same ability, different raw scores - demonstrates CTT limitation)")


if __name__ == '__main__':
    main()
