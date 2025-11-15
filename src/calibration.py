"""Cross-test calibration and equating methods."""
import numpy as np
from typing import Dict, Tuple
from .data_structures import ExamDataset
from .irt_model import OneParameterLogisticModel


class CrossTestCalibration:
    """Perform cross-test calibration using common-item linking."""

    def __init__(self, dataset: ExamDataset, irt_model: OneParameterLogisticModel):
        """Initialize with dataset and IRT model.

        Args:
            dataset: ExamDataset with forms to be linked
            irt_model: Fitted OneParameterLogisticModel with estimated parameters
        """
        self.dataset = dataset
        self.irt_model = irt_model

    def get_anchor_items(self, form1_id: str, form2_id: str) -> Dict[str, Tuple[float, float]]:
        """Get anchor item difficulties from both forms.

        Returns:
            Dictionary {item_id: (difficulty_form1, difficulty_form2)}
        """
        form1_diffs = self.irt_model.get_item_difficulties(form1_id)
        form2_diffs = self.irt_model.get_item_difficulties(form2_id)

        anchor_items = self.dataset.get_anchor_items(form1_id, form2_id)

        anchors = {}
        for item in anchor_items:
            item_id = item.item_id
            if item_id in form1_diffs and item_id in form2_diffs:
                anchors[item_id] = (form1_diffs[item_id], form2_diffs[item_id])

        return anchors

    def mean_mean_equating(
        self,
        form1_id: str,
        form2_id: str
    ) -> Tuple[Dict[str, float], float, float]:
        """Perform mean-mean equating.

        Aligns difficulty parameters using anchor items:
        b_form1_equated = (b_form1 - mean_b_form1) + mean_b_form2

        Args:
            form1_id: Form to be equated to Form 2 scale
            form2_id: Reference form (target scale)

        Returns:
            Tuple of (equated_difficulties_form1, mean_diff_form1, mean_diff_form2)
        """
        anchors = self.get_anchor_items(form1_id, form2_id)

        if not anchors:
            raise ValueError(f"No anchor items found between {form1_id} and {form2_id}")

        # Extract anchor difficulties
        form1_diffs = np.array([anchor[0] for anchor in anchors.values()])
        form2_diffs = np.array([anchor[1] for anchor in anchors.values()])

        # Calculate means
        mean_form1 = np.mean(form1_diffs)
        mean_form2 = np.mean(form2_diffs)

        # Equating constant
        constant = mean_form2 - mean_form1

        # Apply equating to all Form 1 items
        form1_difficulties = self.irt_model.get_item_difficulties(form1_id)
        equated_difficulties = {
            item_id: difficulty + constant
            for item_id, difficulty in form1_difficulties.items()
        }

        return equated_difficulties, mean_form1, mean_form2

    def mean_sigma_equating(
        self,
        form1_id: str,
        form2_id: str
    ) -> Tuple[Dict[str, float], float, float]:
        """Perform mean-sigma (linear) equating.

        Aligns both mean and standard deviation:
        b_form1_equated = slope * (b_form1 - mean_b_form1) + mean_b_form2

        Args:
            form1_id: Form to be equated to Form 2 scale
            form2_id: Reference form (target scale)

        Returns:
            Tuple of (equated_difficulties_form1, slope, intercept)
        """
        anchors = self.get_anchor_items(form1_id, form2_id)

        if not anchors:
            raise ValueError(f"No anchor items found between {form1_id} and {form2_id}")

        # Extract anchor difficulties
        form1_diffs = np.array([anchor[0] for anchor in anchors.values()])
        form2_diffs = np.array([anchor[1] for anchor in anchors.values()])

        # Calculate statistics
        mean_form1 = np.mean(form1_diffs)
        mean_form2 = np.mean(form2_diffs)
        std_form1 = np.std(form1_diffs, ddof=1)
        std_form2 = np.std(form2_diffs, ddof=1)

        # Slope and intercept for linear transformation
        slope = std_form2 / std_form1 if std_form1 > 0 else 1.0
        intercept = mean_form2 - slope * mean_form1

        # Apply equating to all Form 1 items
        form1_difficulties = self.irt_model.get_item_difficulties(form1_id)
        equated_difficulties = {
            item_id: slope * difficulty + intercept
            for item_id, difficulty in form1_difficulties.items()
        }

        return equated_difficulties, slope, intercept

    def calibration_statistics(
        self,
        form1_id: str,
        form2_id: str
    ) -> Dict:
        """Calculate statistics about the calibration.

        Returns:
            Dictionary with calibration details
        """
        anchors = self.get_anchor_items(form1_id, form2_id)

        if not anchors:
            return {'error': 'No anchor items found'}

        # Extract anchor difficulties
        form1_diffs = np.array([anchor[0] for anchor in anchors.values()])
        form2_diffs = np.array([anchor[1] for anchor in anchors.values()])

        # Calculate difference statistics
        differences = form2_diffs - form1_diffs

        return {
            'n_anchor_items': len(anchors),
            'mean_difference': float(np.mean(differences)),
            'std_difference': float(np.std(differences, ddof=1)),
            'rmse': float(np.sqrt(np.mean(differences**2))),
            'max_difference': float(np.max(np.abs(differences))),
            'mean_form1_difficulty': float(np.mean(form1_diffs)),
            'mean_form2_difficulty': float(np.mean(form2_diffs))
        }

    def equated_form_statistics(
        self,
        form1_id: str,
        form2_id: str
    ) -> Dict:
        """Get statistics comparing original and equated difficulties.

        Returns:
            Dictionary with comparison statistics
        """
        form2_diffs = self.irt_model.get_item_difficulties(form2_id)
        equated_form1, _, _ = self.mean_mean_equating(form1_id, form2_id)

        form1_all_diffs = np.array(list(equated_form1.values()))
        form2_all_diffs = np.array(list(form2_diffs.values()))

        return {
            'form1_mean_difficulty': float(np.mean(form1_all_diffs)),
            'form1_std_difficulty': float(np.std(form1_all_diffs, ddof=1)),
            'form2_mean_difficulty': float(np.mean(form2_all_diffs)),
            'form2_std_difficulty': float(np.std(form2_all_diffs, ddof=1))
        }
