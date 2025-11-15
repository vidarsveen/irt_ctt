"""Generate synthetic exam data for CTT vs IRT comparison."""
import numpy as np
from typing import Tuple, Dict
from .data_structures import Item, Exam, StudentSubmission, ExamDataset


class SyntheticDataGenerator:
    """Generate synthetic exam data using IRT model."""

    def __init__(self, random_seed: int = 42):
        """Initialize generator with optional random seed."""
        np.random.seed(random_seed)
        self.random_seed = random_seed

    def generate_two_forms_with_anchor(
        self,
        form1_id: str = "Form_A",
        form2_id: str = "Form_B",
        n_unique_items: int = 30,
        n_anchor_items: int = 10,
        item_difficulty_range: Tuple[float, float] = (-2.0, 2.0),
        n_students: int = 500,
        ability_mean: float = 0.0,
        ability_std: float = 1.0,
    ) -> ExamDataset:
        """Generate two exam forms with anchor items for linking.

        Args:
            form1_id: ID for first exam form
            form2_id: ID for second exam form
            n_unique_items: Number of unique items per form
            n_anchor_items: Number of anchor items shared between forms
            item_difficulty_range: (min, max) difficulty parameters
            n_students: Number of students to simulate
            ability_mean: Mean of student ability distribution
            ability_std: Standard deviation of ability distribution

        Returns:
            ExamDataset with two forms and student submissions
        """
        dataset = ExamDataset()

        # Generate item difficulties
        all_difficulties = np.random.uniform(
            item_difficulty_range[0],
            item_difficulty_range[1],
            n_unique_items * 2 + n_anchor_items
        )

        # Create Form A
        form_a_items = []
        item_counter = 0

        # Unique items for Form A
        for i in range(n_unique_items):
            item = Item(
                item_id=f"A_{i+1:03d}",
                correct_answer=1,
                form=form1_id,
                is_anchor=False,
                true_difficulty=all_difficulties[item_counter],
                content_area="main"
            )
            form_a_items.append(item)
            item_counter += 1

        # Anchor items (same items appear on both forms)
        anchor_items_a = []
        for i in range(n_anchor_items):
            item = Item(
                item_id=f"ANCHOR_{i+1:03d}",
                correct_answer=1,
                form=form1_id,
                is_anchor=True,
                true_difficulty=all_difficulties[item_counter],
                content_area="anchor"
            )
            anchor_items_a.append(item)
            form_a_items.append(item)
            item_counter += 1

        form_a = Exam(form_id=form1_id, items=form_a_items)
        dataset.add_form(form_a)

        # Create Form B (anchor items will be same as Form A)
        form_b_items = []

        # Unique items for Form B
        for i in range(n_unique_items):
            item = Item(
                item_id=f"B_{i+1:03d}",
                correct_answer=1,
                form=form2_id,
                is_anchor=False,
                true_difficulty=all_difficulties[item_counter],
                content_area="main"
            )
            form_b_items.append(item)
            item_counter += 1

        # Add same anchor items to Form B (but marked with form=form2_id)
        for anchor_item in anchor_items_a:
            item = Item(
                item_id=anchor_item.item_id,
                correct_answer=1,
                form=form2_id,
                is_anchor=True,
                true_difficulty=anchor_item.true_difficulty,
                content_area="anchor"
            )
            form_b_items.append(item)

        form_b = Exam(form_id=form2_id, items=form_b_items)
        dataset.add_form(form_b)

        # Generate student data
        student_abilities = np.random.normal(ability_mean, ability_std, n_students)

        # Create submissions for both forms
        for student_idx, theta in enumerate(student_abilities):
            student_id = f"student_{student_idx:04d}"

            # Form A responses
            form_a_responses = {}
            for item in form_a.items:
                # 1-PL model: P(X=1|theta) = 1 / (1 + exp(-(theta - b)))
                prob_correct = self._item_response_function(theta, item.true_difficulty)
                response = 1 if np.random.random() < prob_correct else 0
                form_a_responses[item.item_id] = response

            submission_a = StudentSubmission(
                student_id=student_id,
                form_id=form1_id,
                responses=form_a_responses,
                true_ability=theta
            )
            dataset.add_submission(submission_a)

            # Form B responses
            form_b_responses = {}
            for item in form_b.items:
                prob_correct = self._item_response_function(theta, item.true_difficulty)
                response = 1 if np.random.random() < prob_correct else 0
                form_b_responses[item.item_id] = response

            submission_b = StudentSubmission(
                student_id=student_id,
                form_id=form2_id,
                responses=form_b_responses,
                true_ability=theta
            )
            dataset.add_submission(submission_b)

        return dataset

    @staticmethod
    def _item_response_function(theta: float, difficulty: float) -> float:
        """Calculate probability of correct response using 1-PL model.

        Args:
            theta: Student ability parameter
            difficulty: Item difficulty parameter (b)

        Returns:
            Probability of correct response P(X=1|theta)
        """
        # Logistic function: P = 1 / (1 + exp(-(theta - b)))
        exponent = theta - difficulty
        # Clip to prevent overflow
        exponent = np.clip(exponent, -500, 500)
        return 1.0 / (1.0 + np.exp(-exponent))
