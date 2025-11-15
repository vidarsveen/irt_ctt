"""Data structures for CTT vs IRT comparison."""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
import numpy as np


@dataclass
class Item:
    """Represents a single test item/question."""
    item_id: str
    correct_answer: int
    form: str  # Which exam form this item belongs to
    is_anchor: bool = False  # True if item appears on multiple forms for linking
    true_difficulty: Optional[float] = None  # True IRT b-parameter (for synthetic data)
    content_area: Optional[str] = None

    def __hash__(self):
        return hash(self.item_id)

    def __eq__(self, other):
        if isinstance(other, Item):
            return self.item_id == other.item_id
        return False


@dataclass
class Exam:
    """Represents a complete exam/test form."""
    form_id: str
    items: List[Item] = field(default_factory=list)
    n_items: Optional[int] = None

    def __post_init__(self):
        if self.n_items is None:
            self.n_items = len(self.items)

    def get_anchor_items(self) -> List[Item]:
        """Return anchor items for this form."""
        return [item for item in self.items if item.is_anchor]

    def get_unique_items(self) -> List[Item]:
        """Return items unique to this form."""
        return [item for item in self.items if not item.is_anchor]


@dataclass
class StudentSubmission:
    """Represents a student's responses to an exam."""
    student_id: str
    form_id: str
    responses: Dict[str, int]  # {item_id: response} where response is 0 (incorrect) or 1 (correct)
    true_ability: Optional[float] = None  # True IRT theta (for synthetic data)

    def get_raw_score(self) -> int:
        """Calculate total number of correct responses."""
        return sum(self.responses.values())

    def get_item_response(self, item_id: str) -> Optional[int]:
        """Get response to specific item."""
        return self.responses.get(item_id)


@dataclass
class ExamDataset:
    """Collection of exam forms and student submissions."""
    forms: Dict[str, Exam] = field(default_factory=dict)  # {form_id: Exam}
    submissions: List[StudentSubmission] = field(default_factory=list)

    def add_form(self, exam: Exam):
        """Add an exam form to the dataset."""
        self.forms[exam.form_id] = exam

    def add_submission(self, submission: StudentSubmission):
        """Add a student submission to the dataset."""
        self.submissions.append(submission)

    def get_form_submissions(self, form_id: str) -> List[StudentSubmission]:
        """Get all submissions for a specific form."""
        return [s for s in self.submissions if s.form_id == form_id]

    def get_student_submissions(self, student_id: str) -> List[StudentSubmission]:
        """Get all submissions by a specific student."""
        return [s for s in self.submissions if s.student_id == student_id]

    def get_anchor_items(self, form1_id: str, form2_id: str) -> List[Item]:
        """Get anchor items common to two forms."""
        form1_items = {item.item_id for item in self.forms[form1_id].items if item.is_anchor}
        form2_items = {item.item_id for item in self.forms[form2_id].items if item.is_anchor}

        anchor_ids = form1_items & form2_items
        return [item for item in self.forms[form1_id].items if item.item_id in anchor_ids]

    def get_ability_groups(self, form_id: str, n_groups: int = 3) -> Dict[str, List[StudentSubmission]]:
        """Split submissions into ability groups based on raw scores.

        Returns:
            Dictionary with keys 'low', 'medium', 'high' containing submissions
        """
        submissions = self.get_form_submissions(form_id)
        scores = [s.get_raw_score() for s in submissions]

        # Sort by score
        sorted_subs = sorted(submissions, key=lambda s: s.get_raw_score())
        n_per_group = len(sorted_subs) // n_groups

        groups = {
            'low': sorted_subs[:n_per_group],
            'medium': sorted_subs[n_per_group:2*n_per_group],
            'high': sorted_subs[2*n_per_group:]
        }

        return groups
