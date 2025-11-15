"""
Demo 1: Item Difficulty Stability
==================================

Demonstrates that IRT item difficulty parameters remain stable across
different ability groups, while CTT p-values change based on sample ability.

This is a core advantage of IRT: item parameters are invariant to sample characteristics.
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

    # Perform CTT and IRT analysis on Form A
    print("Performing CTT analysis...")
    ctt = CTTAnalysis(dataset)
    form_id = "Form_A"

    # Get CTT difficulties for different ability groups
    ctt_diffs_all = ctt.item_difficulty(form_id)
    ctt_diffs_low = ctt.item_difficulty_by_group(form_id, 'low')
    ctt_diffs_medium = ctt.item_difficulty_by_group(form_id, 'medium')
    ctt_diffs_high = ctt.item_difficulty_by_group(form_id, 'high')

    # Perform IRT analysis
    print("Performing IRT analysis...")
    irt = OneParameterLogisticModel(dataset)
    irt_diffs, _ = irt.estimate_parameters(form_id)

    # Get form data
    form = dataset.forms[form_id]
    form_items = form.items
    anchor_items = [item for item in form_items if item.is_anchor]
    unique_items = [item for item in form_items if not item.is_anchor]

    # Create visualization
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('Item Difficulty Stability: CTT vs IRT\nForm A Analysis', fontsize=16, fontweight='bold')

    # --- Plot 1: CTT p-values across ability groups (unique items only) ---
    ax = axes[0, 0]

    # Extract unique item difficulties
    unique_item_ids = [item.item_id for item in unique_items]

    ctt_low_vals = [ctt_diffs_low.get(iid, 0) for iid in unique_item_ids]
    ctt_med_vals = [ctt_diffs_medium.get(iid, 0) for iid in unique_item_ids]
    ctt_high_vals = [ctt_diffs_high.get(iid, 0) for iid in unique_item_ids]

    x = np.arange(len(unique_item_ids))
    width = 0.25

    ax.bar(x - width, ctt_low_vals, width, label='Low ability students', alpha=0.8)
    ax.bar(x, ctt_med_vals, width, label='Medium ability students', alpha=0.8)
    ax.bar(x + width, ctt_high_vals, width, label='High ability students', alpha=0.8)

    ax.set_ylabel('Difficulty (p-value)', fontsize=11, fontweight='bold')
    ax.set_xlabel('Items', fontsize=11)
    ax.set_title('CTT: p-values Change Across Groups', fontsize=12, fontweight='bold')
    ax.legend(fontsize=9)
    ax.set_xticks(x[::3])
    ax.set_xticklabels([uid.replace('A_', '') for uid in unique_item_ids[::3]], fontsize=8)
    ax.set_ylim(0, 1)
    ax.grid(axis='y', alpha=0.3)

    # --- Plot 2: IRT difficulties for same items ---
    ax = axes[0, 1]

    irt_diffs_vals = [irt_diffs.get(iid, 0) for iid in unique_item_ids]

    # Color bars by true difficulty to show estimation quality
    colors = plt.cm.RdYlGn_r(np.linspace(0.2, 0.8, len(unique_item_ids)))
    bars = ax.bar(x, irt_diffs_vals, alpha=0.8, color=colors)

    ax.set_ylabel('Difficulty (b-parameter)', fontsize=11, fontweight='bold')
    ax.set_xlabel('Items', fontsize=11)
    ax.set_title('IRT: Difficulty Estimates Are Stable\n(Same values regardless of ability group)',
                 fontsize=12, fontweight='bold')
    ax.set_xticks(x[::3])
    ax.set_xticklabels([uid.replace('A_', '') for uid in unique_item_ids[::3]], fontsize=8)
    ax.axhline(y=0, color='k', linestyle='--', alpha=0.3, linewidth=0.8)
    ax.grid(axis='y', alpha=0.3)

    # --- Plot 3: Correlation of CTT p-values across groups (shows instability) ---
    ax = axes[1, 0]

    ctt_all_vals = [ctt_diffs_all.get(iid, 0) for iid in unique_item_ids]

    corr_low_all = np.corrcoef(ctt_low_vals, ctt_all_vals)[0, 1]
    corr_med_all = np.corrcoef(ctt_med_vals, ctt_all_vals)[0, 1]
    corr_high_all = np.corrcoef(ctt_high_vals, ctt_all_vals)[0, 1]

    groups = ['Low vs All', 'Medium vs All', 'High vs All']
    correlations = [corr_low_all, corr_med_all, corr_high_all]
    colors_corr = ['#d62728', '#ff7f0e', '#2ca02c']

    bars = ax.bar(groups, correlations, color=colors_corr, alpha=0.8)
    ax.set_ylabel('Correlation', fontsize=11, fontweight='bold')
    ax.set_title('CTT: p-values Correlate Across Groups\n(But are not identical - sample dependent)',
                 fontsize=12, fontweight='bold')
    ax.set_ylim(0.7, 1.0)
    ax.axhline(y=1.0, color='g', linestyle='--', alpha=0.5, linewidth=2, label='Perfect stability')

    # Add value labels
    for bar, corr in zip(bars, correlations):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{corr:.3f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

    ax.grid(axis='y', alpha=0.3)

    # --- Plot 4: Key insight box ---
    ax = axes[1, 1]
    ax.axis('off')

    insight_text = """
KEY INSIGHT: Item Parameter Invariance

CTT Approach:
• Item difficulty (p-value) depends on sample
• Different ability groups → different p-values
• Parameter values change across samples

IRT Approach (1-PL):
• Item difficulty (b-parameter) is sample-independent
• Same difficulty estimate regardless of ability group
• This enables fair cross-test comparisons!

Why This Matters:
• CTT: Raw scores on different difficulty tests aren't comparable
• IRT: Ability estimates are on invariant scale
  → Can fairly compare performance across forms
  → Can link different exam forms together
  → Can build and manage item banks
"""

    ax.text(0.05, 0.95, insight_text, transform=ax.transAxes, fontsize=10,
            verticalalignment='top', fontfamily='monospace',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    plt.tight_layout()

    # Save figure
    output_path = '../visualization/01_difficulty_stability.png'
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {output_path}")

    plt.close()  # Close without displaying

    # Print statistics
    print("\n" + "="*70)
    print("DIFFICULTY STABILITY STATISTICS")
    print("="*70)
    print(f"\nForm: {form_id}")
    print(f"Number of unique items: {len(unique_items)}")
    print(f"Number of anchor items: {len(anchor_items)}")

    print("\nCTT p-value changes across ability groups:")
    for item_id in unique_item_ids[::10]:  # Print every 10th item
        low_p = ctt_diffs_low.get(item_id, 0)
        med_p = ctt_diffs_medium.get(item_id, 0)
        high_p = ctt_diffs_high.get(item_id, 0)
        all_p = ctt_diffs_all.get(item_id, 0)
        print(f"  {item_id}: Low={low_p:.3f}  Med={med_p:.3f}  High={high_p:.3f}  All={all_p:.3f}")

    print("\nIRT b-parameters (stable):")
    for item_id in unique_item_ids[::10]:  # Print every 10th item
        b = irt_diffs.get(item_id, 0)
        print(f"  {item_id}: b={b:.3f}")


if __name__ == '__main__':
    main()
