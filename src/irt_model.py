"""Item Response Theory (IRT) model implementations."""
import numpy as np
from typing import Dict, Tuple, Optional
from scipy.optimize import minimize_scalar, minimize
from .data_structures import Exam, StudentSubmission, ExamDataset


class OneParameterLogisticModel:
    """1-Parameter Logistic Model (Rasch Model) for IRT analysis."""

    def __init__(self, dataset: ExamDataset):
        """Initialize with exam dataset."""
        self.dataset = dataset
        self.item_difficulties = {}  # {form_id: {item_id: difficulty}}
        self.student_abilities = {}  # {form_id: {student_id: ability}}

    def _irf(self, ability: float, difficulty: float) -> float:
        """Item Response Function for 1-PL model.

        P(X=1|theta) = 1 / (1 + exp(-(theta - b)))

        Args:
            ability: Student ability parameter (theta)
            difficulty: Item difficulty parameter (b)

        Returns:
            Probability of correct response
        """
        exponent = ability - difficulty
        exponent = np.clip(exponent, -500, 500)
        return 1.0 / (1.0 + np.exp(-exponent))

    def _likelihood_item(
        self,
        difficulty: float,
        ability_estimates: np.ndarray,
        item_responses: np.ndarray
    ) -> float:
        """Calculate likelihood for an item given ability estimates.

        Args:
            difficulty: Item difficulty parameter
            ability_estimates: Array of student abilities
            item_responses: Array of student responses (0 or 1)

        Returns:
            Negative log-likelihood (for minimization)
        """
        probs = np.array([
            self._irf(theta, difficulty) for theta in ability_estimates
        ])

        # Avoid log(0)
        probs = np.clip(probs, 1e-10, 1 - 1e-10)

        log_likelihood = np.sum(
            item_responses * np.log(probs) +
            (1 - item_responses) * np.log(1 - probs)
        )

        return -log_likelihood

    def _likelihood_ability(
        self,
        ability: float,
        item_difficulties: np.ndarray,
        item_responses: np.ndarray
    ) -> float:
        """Calculate likelihood for an ability estimate given item parameters.

        Args:
            ability: Student ability parameter
            item_difficulties: Array of item difficulties
            item_responses: Array of student responses (0 or 1)

        Returns:
            Negative log-likelihood (for minimization)
        """
        probs = np.array([
            self._irf(ability, b) for b in item_difficulties
        ])

        # Avoid log(0)
        probs = np.clip(probs, 1e-10, 1 - 1e-10)

        log_likelihood = np.sum(
            item_responses * np.log(probs) +
            (1 - item_responses) * np.log(1 - probs)
        )

        return -log_likelihood

    def estimate_parameters(
        self,
        form_id: str,
        n_iterations: int = 2,  # Reduced iterations for speed
        ability_range: Tuple[float, float] = (-4, 4),
        fast_mode: bool = True  # Use fast estimation mode
    ) -> Tuple[Dict[str, float], Dict[str, float]]:
        """Estimate item difficulties and student abilities using JMLE.

        Args:
            form_id: Exam form to estimate parameters for
            n_iterations: Number of EM iterations
            ability_range: Range for ability estimates
            fast_mode: If True, use faster heuristic estimation instead of optimization

        Returns:
            Tuple of (item_difficulties, student_abilities)
        """
        submissions = self.dataset.get_form_submissions(form_id)
        form = self.dataset.forms[form_id]

        if not submissions:
            return {}, {}

        student_ids = [sub.student_id for sub in submissions]
        n_students = len(student_ids)
        n_items = len(form.items)

        # Create response matrix
        item_list = form.items
        response_matrix = np.array([
            [sub.responses.get(item.item_id, 0) for item in item_list]
            for sub in submissions
        ])

        if fast_mode:
            # Fast estimation: use p-values for items, raw scores for abilities
            item_difficulties = {}
            for j, item in enumerate(item_list):
                p_value = np.mean(response_matrix[:, j])
                # Convert p-value to b-parameter using logit transformation
                if 0 < p_value < 1:
                    difficulty = -np.log(1 / p_value - 1)
                else:
                    difficulty = 0 if p_value >= 0.5 else 0
                item_difficulties[item.item_id] = float(difficulty)

            # Estimate abilities from raw scores using normal approximation
            raw_scores = response_matrix.sum(axis=1)
            mean_score = np.mean(raw_scores)
            std_score = np.std(raw_scores, ddof=1) if np.std(raw_scores) > 0 else 1

            student_abilities = {}
            for i, student_id in enumerate(student_ids):
                # Normalize raw score to approximate ability
                score_normalized = (raw_scores[i] - mean_score) / std_score if std_score > 0 else 0
                student_abilities[student_id] = float(score_normalized * 1.5)  # Scale for IRT range

        else:
            # Full JMLE (slower but more accurate)
            abilities = np.zeros(n_students)

            # Get initial difficulty estimates from p-values
            initial_difficulties = {}
            for item in item_list:
                correct_count = response_matrix[:, item_list.index(item)].sum()
                p_value = correct_count / n_students if n_students > 0 else 0.5
                difficulty = -np.log(1 / p_value - 1) if 0 < p_value < 1 else 0
                initial_difficulties[item.item_id] = difficulty

            difficulties = np.array([initial_difficulties[item.item_id] for item in item_list])

            # Joint Maximum Likelihood Estimation iterations
            for iteration in range(n_iterations):
                # Estimate item difficulties
                for j, item in enumerate(item_list):
                    item_responses = response_matrix[:, j]

                    result = minimize_scalar(
                        lambda b: self._likelihood_item(b, abilities, item_responses),
                        bounds=(-4, 4),
                        method='bounded'
                    )

                    difficulties[j] = result.x

                # Estimate student abilities
                for i, student_id in enumerate(student_ids):
                    student_responses = response_matrix[i, :]

                    result = minimize_scalar(
                        lambda theta: self._likelihood_ability(theta, difficulties, student_responses),
                        bounds=ability_range,
                        method='bounded'
                    )

                    abilities[i] = result.x

            # Convert to dictionaries
            item_difficulties = {item.item_id: difficulties[j] for j, item in enumerate(item_list)}
            student_abilities = {student_id: abilities[i] for i, student_id in enumerate(student_ids)}

        # Store for later use
        self.item_difficulties[form_id] = item_difficulties
        self.student_abilities[form_id] = student_abilities

        return item_difficulties, student_abilities

    def get_item_difficulties(self, form_id: str) -> Dict[str, float]:
        """Get estimated item difficulties for a form."""
        if form_id not in self.item_difficulties:
            self.estimate_parameters(form_id)

        return self.item_difficulties[form_id]

    def get_student_abilities(self, form_id: str) -> Dict[str, float]:
        """Get estimated student abilities for a form."""
        if form_id not in self.student_abilities:
            self.estimate_parameters(form_id)

        return self.student_abilities[form_id]

    def get_item_statistics(self, form_id: str) -> Dict:
        """Get comprehensive item statistics for a form.

        Returns:
            Dictionary with item-level IRT statistics
        """
        difficulties = self.get_item_difficulties(form_id)
        form = self.dataset.forms[form_id]

        stats = {}
        for item in form.items:
            stats[item.item_id] = {
                'difficulty': difficulties.get(item.item_id, 0),
                'is_anchor': item.is_anchor,
                'form': item.form,
                'true_difficulty': item.true_difficulty
            }

        return stats

    def get_test_statistics(self, form_id: str) -> Dict:
        """Get comprehensive test-level statistics.

        Returns:
            Dictionary with test-level IRT statistics
        """
        submissions = self.dataset.get_form_submissions(form_id)
        if not submissions:
            return {}

        abilities = self.get_student_abilities(form_id)
        ability_array = np.array([abilities[sub.student_id] for sub in submissions])

        difficulties = self.get_item_difficulties(form_id)
        difficulty_array = np.array(list(difficulties.values()))

        return {
            'form_id': form_id,
            'n_items': len(difficulties),
            'n_students': len(submissions),
            'mean_ability': float(np.mean(ability_array)),
            'std_ability': float(np.std(ability_array, ddof=1)),
            'min_ability': float(np.min(ability_array)),
            'max_ability': float(np.max(ability_array)),
            'mean_difficulty': float(np.mean(difficulty_array)),
            'std_difficulty': float(np.std(difficulty_array, ddof=1))
        }

    def item_response_function(
        self,
        ability: float,
        form_id: str,
        item_id: str
    ) -> float:
        """Calculate probability of correct response for an item.

        Args:
            ability: Student ability
            form_id: Exam form
            item_id: Item ID

        Returns:
            Probability of correct response
        """
        difficulties = self.get_item_difficulties(form_id)
        if item_id not in difficulties:
            return 0.5

        return self._irf(ability, difficulties[item_id])
