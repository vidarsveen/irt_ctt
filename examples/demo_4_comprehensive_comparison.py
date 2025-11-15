"""
Demo 4: Comprehensive CTT vs IRT Comparison
===========================================

Creates a detailed side-by-side comparison of CTT and IRT methodologies.
Best used as the summary/conclusion slide for the presentation.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import seaborn as sns

from src.synthetic_data import SyntheticDataGenerator
from src.ctt_model import CTTAnalysis
from src.irt_model import OneParameterLogisticModel
from src.calibration import CrossTestCalibration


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
    print("Performing analyses...")
    ctt = CTTAnalysis(dataset)
    irt = OneParameterLogisticModel(dataset)

    ctt_stats_a = ctt.get_test_statistics("Form_A")
    ctt_stats_b = ctt.get_test_statistics("Form_B")

    irt_diffs_a, irt_abilities_a = irt.estimate_parameters("Form_A")
    irt_diffs_b, irt_abilities_b = irt.estimate_parameters("Form_B")

    calibration = CrossTestCalibration(dataset, irt)
    calib_stats = calibration.calibration_statistics("Form_A", "Form_B")

    # Create comprehensive figure
    fig = plt.figure(figsize=(18, 12))
    gs = fig.add_gridspec(3, 4, hspace=0.4, wspace=0.35)

    fig.suptitle('Comprehensive Comparison: Classical Test Theory vs Item Response Theory',
                 fontsize=18, fontweight='bold', y=0.98)

    # ===== TOP ROW: CTT Analysis =====
    ax = fig.add_subplot(gs[0, 0])
    ctt_diffs_a = list(ctt.item_difficulty("Form_A").values())
    ax.hist(ctt_diffs_a, bins=12, alpha=0.7, color='#1f77b4', edgecolor='black')
    ax.set_xlabel('Difficulty (p-value)', fontweight='bold', fontsize=10)
    ax.set_ylabel('Frequency', fontweight='bold', fontsize=10)
    ax.set_title('CTT: Item Difficulties\n(Proportion correct)', fontsize=11, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)
    ax.set_xlim(0, 1)

    ax = fig.add_subplot(gs[0, 1])
    discriminations = list(ctt.point_biserial_correlation("Form_A").values())
    ax.hist(discriminations, bins=12, alpha=0.7, color='#ff7f0e', edgecolor='black')
    ax.set_xlabel('Discrimination (r)', fontweight='bold', fontsize=10)
    ax.set_ylabel('Frequency', fontweight='bold', fontsize=10)
    ax.set_title('CTT: Item Discrimination\n(Point-biserial correlation)', fontsize=11, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)

    ax = fig.add_subplot(gs[0, 2])
    scores_a = [sub.get_raw_score() for sub in dataset.get_form_submissions("Form_A")]
    ax.hist(scores_a, bins=15, alpha=0.7, color='#2ca02c', edgecolor='black')
    ax.axvline(ctt_stats_a['mean_score'], color='darkgreen', linestyle='--', linewidth=2)
    ax.set_xlabel('Raw Score', fontweight='bold', fontsize=10)
    ax.set_ylabel('Frequency', fontweight='bold', fontsize=10)
    ax.set_title('CTT: Score Distribution\nForm A', fontsize=11, fontweight='bold')
    ax.text(0.98, 0.95, f"α = {ctt_stats_a['reliability']:.3f}\nSEM = {ctt_stats_a['sem']:.2f}",
            transform=ax.transAxes, ha='right', va='top', fontsize=9,
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    ax.grid(axis='y', alpha=0.3)

    ax = fig.add_subplot(gs[0, 3])
    scores_b = [sub.get_raw_score() for sub in dataset.get_form_submissions("Form_B")]
    ax.hist(scores_b, bins=15, alpha=0.7, color='#d62728', edgecolor='black')
    ax.axvline(ctt_stats_b['mean_score'], color='darkred', linestyle='--', linewidth=2)
    ax.set_xlabel('Raw Score', fontweight='bold', fontsize=10)
    ax.set_ylabel('Frequency', fontweight='bold', fontsize=10)
    ax.set_title('CTT: Score Distribution\nForm B', fontsize=11, fontweight='bold')
    ax.text(0.98, 0.95, f"α = {ctt_stats_b['reliability']:.3f}\nSEM = {ctt_stats_b['sem']:.2f}",
            transform=ax.transAxes, ha='right', va='top', fontsize=9,
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    ax.grid(axis='y', alpha=0.3)

    # ===== MIDDLE ROW: IRT Analysis =====
    ax = fig.add_subplot(gs[1, 0])
    irt_diffs_a_vals = list(irt_diffs_a.values())
    ax.hist(irt_diffs_a_vals, bins=12, alpha=0.7, color='#1f77b4', edgecolor='black')
    ax.set_xlabel('Difficulty (b-parameter)', fontweight='bold', fontsize=10)
    ax.set_ylabel('Frequency', fontweight='bold', fontsize=10)
    ax.set_title('IRT: Item Difficulties\n(1-PL/Rasch Model)', fontsize=11, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)

    ax = fig.add_subplot(gs[1, 1])
    abilities_a = list(irt_abilities_a.values())
    ax.hist(abilities_a, bins=15, alpha=0.7, color='#ff7f0e', edgecolor='black')
    ax.axvline(0, color='black', linestyle='--', linewidth=1.5, alpha=0.5)
    ax.set_xlabel('Ability (θ)', fontweight='bold', fontsize=10)
    ax.set_ylabel('Frequency', fontweight='bold', fontsize=10)
    ax.set_title('IRT: Person Abilities\nForm A', fontsize=11, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)

    ax = fig.add_subplot(gs[1, 2])
    abilities_b = list(irt_abilities_b.values())
    ax.hist(abilities_b, bins=15, alpha=0.7, color='#d62728', edgecolor='black')
    ax.axvline(0, color='black', linestyle='--', linewidth=1.5, alpha=0.5)
    ax.set_xlabel('Ability (θ)', fontweight='bold', fontsize=10)
    ax.set_ylabel('Frequency', fontweight='bold', fontsize=10)
    ax.set_title('IRT: Person Abilities\nForm B', fontsize=11, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)

    # ICC for selected items
    ax = fig.add_subplot(gs[1, 3])
    theta_range = np.linspace(-4, 4, 100)
    form_a = dataset.forms["Form_A"]
    selected_items = [item for item in form_a.items if not item.is_anchor][:3]

    for item in selected_items:
        icc_probs = [irt.item_response_function(t, "Form_A", item.item_id) for t in theta_range]
        ax.plot(theta_range, icc_probs, linewidth=2, label=item.item_id[:5])

    ax.set_xlabel('Ability (θ)', fontweight='bold', fontsize=10)
    ax.set_ylabel('P(correct)', fontweight='bold', fontsize=10)
    ax.set_title('IRT: Item Characteristic Curves\n(Sample items)', fontsize=11, fontweight='bold')
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    ax.set_ylim(0, 1)

    # ===== BOTTOM ROW: Comparisons and Linking =====
    ax = fig.add_subplot(gs[2, 0])
    groups = ['Form A', 'Form B']
    ctt_means = [ctt_stats_a['mean_score'], ctt_stats_b['mean_score']]
    ctt_sds = [ctt_stats_a['std_score'], ctt_stats_b['std_score']]

    x = np.arange(len(groups))
    width = 0.35
    ax.bar(x - width/2, ctt_means, width, label='Mean', alpha=0.8, color='#1f77b4')
    ax.bar(x + width/2, ctt_sds, width, label='SD', alpha=0.8, color='#ff7f0e')

    ax.set_ylabel('Value', fontweight='bold', fontsize=10)
    ax.set_title('CTT: Cannot Directly Link\n(Different metrics)', fontsize=11, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(groups)
    ax.legend(fontsize=9)
    ax.grid(axis='y', alpha=0.3)

    ax = fig.add_subplot(gs[2, 1])
    irt_means = [np.mean(abilities_a), np.mean(abilities_b)]
    irt_sds = [np.std(abilities_a, ddof=1), np.std(abilities_b, ddof=1)]

    ax.bar(x - width/2, irt_means, width, label='Mean θ', alpha=0.8, color='#1f77b4')
    ax.bar(x + width/2, irt_sds, width, label='SD θ', alpha=0.8, color='#ff7f0e')

    ax.set_ylabel('Value', fontweight='bold', fontsize=10)
    ax.set_title('IRT: Common Scale\n(Invariant metric)', fontsize=11, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(groups)
    ax.legend(fontsize=9)
    ax.grid(axis='y', alpha=0.3)

    ax = fig.add_subplot(gs[2, 2])
    anchor_items = dataset.get_anchor_items("Form_A", "Form_B")
    anchor_ids = [item.item_id for item in anchor_items]

    form_a_anchor_diffs = [irt_diffs_a.get(iid, 0) for iid in anchor_ids]
    form_b_anchor_diffs = [irt_diffs_b.get(iid, 0) for iid in anchor_ids]

    x_anchors = np.arange(len(anchor_ids))[:6]  # Show first 6
    width = 0.35

    ax.bar(x_anchors - width/2, form_a_anchor_diffs[:6], width, label='Form A', alpha=0.8, color='#1f77b4')
    ax.bar(x_anchors + width/2, form_b_anchor_diffs[:6], width, label='Form B', alpha=0.8, color='#ff7f0e')

    ax.set_ylabel('Difficulty (b)', fontweight='bold', fontsize=10)
    ax.set_xlabel('Anchor Items', fontweight='bold', fontsize=10)
    ax.set_title('IRT: Anchor Item Linking\n(Enables calibration)', fontsize=11, fontweight='bold')
    ax.set_xticks(x_anchors)
    ax.set_xticklabels([iid.replace('ANCHOR_', 'A') for iid in anchor_ids[:6]], fontsize=8)
    ax.legend(fontsize=9)
    ax.grid(axis='y', alpha=0.3)

    # Summary table
    ax = fig.add_subplot(gs[2, 3])
    ax.axis('off')

    summary_text = f"""
SUMMARY COMPARISON

CTT Limitations:
• p-values sample-dependent
• Raw scores not invariant
• Cannot link test forms
• Fixed SEM across range
• Difficult item banking

IRT Advantages:
✓ Invariant item parameters
✓ Invariant ability scale
✓ Enables linking/equating
✓ Conditional precision (TIF)
✓ Flexible item banking
✓ Adaptive testing capable

This Project Example:
• Forms: A, B
• Items: 30 unique + 10 anchor
• Students: 500
• Model: 1-PL (Rasch)
• Anchor RMSE: {calib_stats['rmse']:.3f}
"""

    ax.text(0.05, 0.95, summary_text, transform=ax.transAxes, fontsize=9,
            verticalalignment='top', fontfamily='monospace',
            bbox=dict(boxstyle='round', facecolor='#ffffcc', alpha=0.8))

    plt.savefig('../visualization/04_comprehensive_comparison.png', dpi=300, bbox_inches='tight')
    print(f"Saved: ../visualization/04_comprehensive_comparison.png")

    plt.close()  # Close without displaying

    # Print summary statistics
    print("\n" + "="*70)
    print("COMPREHENSIVE COMPARISON SUMMARY")
    print("="*70)

    print("\nCLASSICAL TEST THEORY (CTT)")
    print("-" * 70)
    print(f"Form A: M={ctt_stats_a['mean_score']:.2f}, SD={ctt_stats_a['std_score']:.2f}, "
          f"alpha={ctt_stats_a['reliability']:.3f}")
    print(f"Form B: M={ctt_stats_b['mean_score']:.2f}, SD={ctt_stats_b['std_score']:.2f}, "
          f"alpha={ctt_stats_b['reliability']:.3f}")
    print(f"Problem: Different means and SDs across forms -> Raw scores not comparable")

    print("\nITEM RESPONSE THEORY (1-PL MODEL)")
    print("-" * 70)
    print(f"Form A: Mean theta={np.mean(abilities_a):.3f}, SD theta={np.std(abilities_a, ddof=1):.3f}")
    print(f"Form B: Mean theta={np.mean(abilities_b):.3f}, SD theta={np.std(abilities_b, ddof=1):.3f}")
    print(f"Solution: Same scale across all forms -> Ability estimates comparable!")

    print("\nCROSS-TEST CALIBRATION")
    print("-" * 70)
    print(f"Anchor Items: {calib_stats['n_anchor_items']}")
    print(f"Mean Difficulty Difference: {calib_stats['mean_difference']:.3f}")
    print(f"RMSE: {calib_stats['rmse']:.3f}")
    print(f"Max Difference: {calib_stats['max_difference']:.3f}")


if __name__ == '__main__':
    main()
