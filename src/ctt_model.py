"""Classical Test Theory (CTT) model implementations."""
import numpy as np
from typing import Dict, List, Tuple
from .data_structures import Exam, StudentSubmission, ExamDataset


class CTTAnalysis:
    """Perform Classical Test Theory analysis on exam data."""

    def __init__(self, dataset: ExamDataset):
        """Initialize with exam dataset."""
        self.dataset = dataset

    def item_difficulty(self, form_id: str) -> Dict[str, float]:
        """Calculate item difficulty (p-value) for each item.

        p-value = proportion of students answering item correctly

        Returns:
            Dictionary {item_id: p_value}
        """
        submissions = self.dataset.get_form_submissions(form_id)
        form = self.dataset.forms[form_id]

        p_values = {}
        for item in form.items:
            correct_count = sum(
                1 for sub in submissions
                if sub.responses.get(item.item_id, 0) == 1
            )
            p_value = correct_count / len(submissions) if submissions else 0
            p_values[item.item_id] = p_value

        return p_values

    def item_difficulty_by_group(
        self,
        form_id: str,
        group_name: str
    ) -> Dict[str, float]:
        """Calculate item difficulty within a specific ability group.

        Args:
            form_id: Exam form ID
            group_name: 'low', 'medium', or 'high' ability group

        Returns:
            Dictionary {item_id: p_value}
        """
        groups = self.dataset.get_ability_groups(form_id)
        submissions = groups.get(group_name, [])
        form = self.dataset.forms[form_id]

        p_values = {}
        for item in form.items:
            correct_count = sum(
                1 for sub in submissions
                if sub.responses.get(item.item_id, 0) == 1
            )
            p_value = correct_count / len(submissions) if submissions else 0
            p_values[item.item_id] = p_value

        return p_values

    def point_biserial_correlation(self, form_id: str) -> Dict[str, float]:
        """Calculate point-biserial correlation (discrimination) for each item.

        Correlates item performance with total test score.

        Returns:
            Dictionary {item_id: correlation}
        """
        submissions = self.dataset.get_form_submissions(form_id)
        if not submissions:
            return {}

        # Get total scores
        total_scores = np.array([sub.get_raw_score() for sub in submissions])

        form = self.dataset.forms[form_id]
        correlations = {}

        for item in form.items:
            item_responses = np.array([
                sub.responses.get(item.item_id, 0) for sub in submissions
            ])

            # Point-biserial correlation
            if np.std(item_responses) == 0 or np.std(total_scores) == 0:
                correlations[item.item_id] = 0
            else:
                corr = np.corrcoef(item_responses, total_scores)[0, 1]
                correlations[item.item_id] = corr if not np.isnan(corr) else 0

        return correlations

    def cronbach_alpha(self, form_id: str) -> float:
        """Calculate Cronbach's alpha reliability coefficient.

        Returns:
            Alpha coefficient (0 to 1, higher = more reliable)
        """
        submissions = self.dataset.get_form_submissions(form_id)
        if not submissions:
            return 0

        form = self.dataset.forms[form_id]
        n_items = len(form.items)

        # Create item response matrix (students x items)
        responses_matrix = np.array([
            [sub.responses.get(item.item_id, 0) for item in form.items]
            for sub in submissions
        ])

        # Calculate variances
        item_variances = np.var(responses_matrix, axis=0, ddof=1)
        total_variance = np.var(
            responses_matrix.sum(axis=1),
            ddof=1
        )

        # Cronbach's alpha
        alpha = (n_items / (n_items - 1)) * (1 - (item_variances.sum() / total_variance))
        return max(0, alpha)  # Ensure non-negative

    def standard_error_of_measurement(self, form_id: str) -> float:
        """Calculate standard error of measurement (SEM).

        SEM = SD * sqrt(1 - reliability)

        Returns:
            Standard error of measurement
        """
        submissions = self.dataset.get_form_submissions(form_id)
        if not submissions:
            return 0

        scores = np.array([sub.get_raw_score() for sub in submissions])
        reliability = self.cronbach_alpha(form_id)

        sem = np.std(scores, ddof=1) * np.sqrt(1 - reliability)
        return sem

    def test_length(self, form_id: str) -> int:
        """Get number of items on the test."""
        return len(self.dataset.forms[form_id].items)

    def get_item_statistics(self, form_id: str) -> Dict:
        """Get comprehensive item statistics for a form.

        Returns:
            Dictionary with item-level CTT statistics
        """
        difficulties = self.item_difficulty(form_id)
        discriminations = self.point_biserial_correlation(form_id)

        form = self.dataset.forms[form_id]
        stats = {}

        for item in form.items:
            stats[item.item_id] = {
                'difficulty': difficulties.get(item.item_id, 0),
                'discrimination': discriminations.get(item.item_id, 0),
                'is_anchor': item.is_anchor,
                'form': item.form
            }

        return stats

    def get_test_statistics(self, form_id: str) -> Dict:
        """Get comprehensive test-level statistics.

        Returns:
            Dictionary with test-level CTT statistics
        """
        submissions = self.dataset.get_form_submissions(form_id)
        if not submissions:
            return {}

        scores = np.array([sub.get_raw_score() for sub in submissions])

        return {
            'form_id': form_id,
            'n_items': self.test_length(form_id),
            'n_students': len(submissions),
            'mean_score': float(np.mean(scores)),
            'std_score': float(np.std(scores, ddof=1)),
            'min_score': int(np.min(scores)),
            'max_score': int(np.max(scores)),
            'reliability': self.cronbach_alpha(form_id),
            'sem': self.standard_error_of_measurement(form_id)
        }
