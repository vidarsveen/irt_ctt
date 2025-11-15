"""
Demo 2: Cross-Test Calibration and Linking
==========================================

Demonstrates how IRT enables linking of different exam forms using anchor items.
Shows the before and after calibration difficulties on a common scale.

This is one of the most powerful features of IRT that CTT cannot easily do.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from src.synthetic_data import SyntheticDataGenerator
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

    # Perform IRT analysis on both forms
    print("Performing IRT analysis...")
    irt = OneParameterLogisticModel(dataset)

    form_a_diffs, _ = irt.estimate_parameters("Form_A")
    form_b_diffs, _ = irt.estimate_parameters("Form_B")

    # Perform cross-test calibration
    print("Performing cross-test calibration...")
    calibration = CrossTestCalibration(dataset, irt)
    equated_form_a, mean_a, mean_b = calibration.mean_mean_equating("Form_A", "Form_B")

    # Get anchor items
    form_a = dataset.forms["Form_A"]
    form_b = dataset.forms["Form_B"]

    anchor_items_a = [item for item in form_a.items if item.is_anchor]
    anchor_item_ids = [item.item_id for item in anchor_items_a]

    unique_items_a = [item for item in form_a.items if not item.is_anchor]
    unique_items_b = [item for item in form_b.items if not item.is_anchor]

    # Create visualization
    fig = plt.figure(figsize=(16, 10))
    gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)

    fig.suptitle('Cross-Test Calibration Using IRT\nLinking Form A to Form B using Anchor Items',
                 fontsize=16, fontweight='bold')

    # --- Plot 1: Anchor items before equating ---
    ax = fig.add_subplot(gs[0, :2])

    form_a_anchor_diffs = [form_a_diffs.get(iid, 0) for iid in anchor_item_ids]
    form_b_anchor_diffs = [form_b_diffs.get(iid, 0) for iid in anchor_item_ids]

    x = np.arange(len(anchor_item_ids))
    width = 0.35

    ax.bar(x - width/2, form_a_anchor_diffs, width, label='Form A (before equating)',
           alpha=0.8, color='#1f77b4')
    ax.bar(x + width/2, form_b_anchor_diffs, width, label='Form B (reference)',
           alpha=0.8, color='#ff7f0e')

    ax.set_ylabel('Difficulty (b-parameter)', fontsize=11, fontweight='bold')
    ax.set_xlabel('Anchor Items', fontsize=11)
    ax.set_title('BEFORE: Anchor Items on Different Scales', fontsize=12, fontweight='bold')
    ax.legend(fontsize=10)
    ax.set_xticks(x)
    ax.set_xticklabels([iid.replace('ANCHOR_', 'A') for iid in anchor_item_ids], fontsize=8)
    ax.grid(axis='y', alpha=0.3)

    # Add difference annotations
    for i, (a, b) in enumerate(zip(form_a_anchor_diffs, form_b_anchor_diffs)):
        diff = b - a
        ax.annotate(f'Δ={diff:.2f}', xy=(i, max(a, b) + 0.15), ha='center', fontsize=8,
                   color='red', fontweight='bold')

    # --- Plot 2: Calibration statistics ---
    ax = fig.add_subplot(gs[0, 2])
    ax.axis('off')

    calib_stats = calibration.calibration_statistics("Form_A", "Form_B")

    stats_text = f"""
CALIBRATION STATISTICS

Anchor Items: {calib_stats['n_anchor_items']}

Mean Difference:
  {calib_stats['mean_difference']:.3f}

Std Dev Difference:
  {calib_stats['std_difference']:.3f}

RMSE: {calib_stats['rmse']:.3f}

Max Difference:
  {calib_stats['max_difference']:.3f}
"""

    ax.text(0.05, 0.95, stats_text, transform=ax.transAxes, fontsize=9,
            verticalalignment='top', fontfamily='monospace',
            bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))

    # --- Plot 3: Scatter plot of anchor items before equating ---
    ax = fig.add_subplot(gs[1, 0])

    ax.scatter(form_a_anchor_diffs, form_b_anchor_diffs, s=100, alpha=0.6, color='#d62728', edgecolors='black')

    # Add diagonal line (perfect agreement)
    lim = [min(form_a_anchor_diffs + form_b_anchor_diffs), max(form_a_anchor_diffs + form_b_anchor_diffs)]
    ax.plot(lim, lim, 'k--', alpha=0.5, linewidth=1, label='Perfect agreement')

    ax.set_xlabel('Form A Difficulty', fontsize=11, fontweight='bold')
    ax.set_ylabel('Form B Difficulty', fontsize=11, fontweight='bold')
    ax.set_title('BEFORE: Anchor Item Comparison\n(Not on same scale)', fontsize=12, fontweight='bold')
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)

    # --- Plot 4: Anchor items after equating ---
    ax = fig.add_subplot(gs[1, 1:])

    equated_form_a_anchor = [equated_form_a.get(iid, 0) for iid in anchor_item_ids]

    ax.bar(x - width/2, equated_form_a_anchor, width, label='Form A (after equating)',
           alpha=0.8, color='#2ca02c')
    ax.bar(x + width/2, form_b_anchor_diffs, width, label='Form B (reference)',
           alpha=0.8, color='#ff7f0e')

    ax.set_ylabel('Difficulty (b-parameter)', fontsize=11, fontweight='bold')
    ax.set_xlabel('Anchor Items', fontsize=11)
    ax.set_title('AFTER: Anchor Items Aligned on Common Scale', fontsize=12, fontweight='bold')
    ax.legend(fontsize=10)
    ax.set_xticks(x)
    ax.set_xticklabels([iid.replace('ANCHOR_', 'A') for iid in anchor_item_ids], fontsize=8)
    ax.grid(axis='y', alpha=0.3)

    # --- Plot 5: Scatter plot after equating ---
    ax = fig.add_subplot(gs[2, 0])

    ax.scatter(equated_form_a_anchor, form_b_anchor_diffs, s=100, alpha=0.6, color='#2ca02c', edgecolors='black')

    lim = [min(equated_form_a_anchor + form_b_anchor_diffs), max(equated_form_a_anchor + form_b_anchor_diffs)]
    ax.plot(lim, lim, 'k--', alpha=0.5, linewidth=1, label='Perfect agreement')

    ax.set_xlabel('Form A Difficulty (equated)', fontsize=11, fontweight='bold')
    ax.set_ylabel('Form B Difficulty', fontsize=11, fontweight='bold')
    ax.set_title('AFTER: Anchor Items Aligned\n(On same scale now!)', fontsize=12, fontweight='bold')
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)

    # --- Plot 6: All items comparison (Form A before vs after) ---
    ax = fig.add_subplot(gs[2, 1])

    all_items_a = [item for item in form_a.items]
    all_item_ids_a = [item.item_id for item in all_items_a]

    form_a_all_diffs = [form_a_diffs.get(iid, 0) for iid in all_item_ids_a]
    equated_form_a_all = [equated_form_a.get(iid, 0) for iid in all_item_ids_a]

    # Color by item type
    colors_by_type = ['#ff7f0e' if 'ANCHOR' in iid else '#1f77b4' for iid in all_item_ids_a]

    ax.scatter(form_a_all_diffs, equated_form_a_all, s=50, alpha=0.6, c=colors_by_type, edgecolors='black')

    # Add legend
    from matplotlib.patches import Patch
    legend_elements = [Patch(facecolor='#1f77b4', alpha=0.6, label='Unique items'),
                       Patch(facecolor='#ff7f0e', alpha=0.6, label='Anchor items')]
    ax.legend(handles=legend_elements, fontsize=9)

    ax.set_xlabel('Before Equating', fontsize=11, fontweight='bold')
    ax.set_ylabel('After Equating', fontsize=11, fontweight='bold')
    ax.set_title('All Form A Items:\nBefore vs After Equating', fontsize=12, fontweight='bold')
    ax.grid(alpha=0.3)

    # --- Plot 7: Key insight box ---
    ax = fig.add_subplot(gs[2, 2])
    ax.axis('off')

    insight_text = """
WHY THIS MATTERS:

Before Equating:
• Forms on different scales
• Can't directly compare
• Item difficulties shifted

After Equating:
• Common metric
• Can compare across forms
• Fair assessment

CTT Cannot Do This:
• Cannot link forms
• Raw scores incomparable
• No common scale

IRT Advantage:
✓ Uses anchor items
✓ Mathematically principled
✓ Enables item banking
✓ Fair score comparisons
"""

    ax.text(0.05, 0.95, insight_text, transform=ax.transAxes, fontsize=9,
            verticalalignment='top', fontfamily='monospace',
            bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.7))

    plt.savefig('../visualization/02_cross_test_calibration.png', dpi=300, bbox_inches='tight')
    print(f"Saved: ../visualization/02_cross_test_calibration.png")

    plt.close()  # Close without displaying

    # Print detailed statistics
    print("\n" + "="*70)
    print("CROSS-TEST CALIBRATION ANALYSIS")
    print("="*70)

    print(f"\nForm A Mean Difficulty (before equating): {np.mean(form_a_all_diffs):.3f}")
    print(f"Form A Mean Difficulty (after equating):  {np.mean(equated_form_a_all):.3f}")
    print(f"Form B Mean Difficulty:                   {np.mean([form_b_diffs.get(item.item_id, 0) for item in form_b.items]):.3f}")

    print(f"\nEquating constant (mean-mean): {calib_stats['mean_difference']:.3f}")
    print(f"  (Form B mean - Form A mean = {mean_b:.3f} - {mean_a:.3f})")

    print(f"\nNumber of anchor items: {len(anchor_item_ids)}")
    print(f"RMSE of anchor item agreement: {calib_stats['rmse']:.3f}")


if __name__ == '__main__':
    main()
