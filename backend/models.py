from dataclasses import dataclass, field
from typing import List, Dict, Any


@dataclass
class Lesson:
    id: str
    title: str
    difficulty: int
    duration_hours: float
    prerequisites: List[str] = field(default_factory=list)
    objective_tags: List[str] = field(default_factory=list)
    summary: str = ""


@dataclass
class StudentProfile:
    name: str
    level: str
    available_hours: float
    objective: str
    mastered_ids: List[str] = field(default_factory=list)


@dataclass
class ACOResult:
    included_in_budget: List[Lesson]
    deferred_lessons: List[Lesson]
    total_hours: float
    best_cost: float
    convergence: List[float]
    prerequisite_violations: int
    notes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_hours": round(self.total_hours, 2),
            "best_cost": round(self.best_cost, 4),
            "prerequisite_violations": self.prerequisite_violations,
            "recommended_path": [
                {
                    "order": idx + 1,
                    "title": l.title,
                    "difficulty": l.difficulty,
                    "duration_hours": l.duration_hours,
                }
                for idx, l in enumerate(self.included_in_budget)
            ],
            "deferred_for_later": [l.title for l in self.deferred_lessons],
        }
