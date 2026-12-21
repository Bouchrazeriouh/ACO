import random
from typing import List, Tuple
from backend.models import Lesson, StudentProfile, ACOResult


LEVEL_TARGET = {
    "Débutant": 1.8,
    "Intermédiaire": 3.0,
    "Avancé": 4.2,
}


class ACOPathOptimizer:
    """Algorithme de colonie de fourmis (ACO) simple et clair pour ordonner les leçons."""

    def __init__(
        self,
        lessons: List[Lesson],
        n_ants: int = 25,
        n_iterations: int = 40,
        alpha: float = 1.0,
        beta: float = 2.5,
        evaporation: float = 0.3,
        seed: int = 42,
    ):
        self.lessons = lessons
        self.n = len(lessons)
        self.n_ants = n_ants
        self.n_iterations = n_iterations
        self.alpha = alpha
        self.beta = beta
        self.evaporation = evaporation
        self.rng = random.Random(seed)

    def _heuristic(self, lesson: Lesson, profile: StudentProfile, completed: set) -> float:
        target = LEVEL_TARGET.get(profile.level, 2.0)
        diff_score = 1.0 / (1.0 + 0.4 * abs(lesson.difficulty - target))
        prereq_ok = 1.0 if all(p in completed for p in lesson.prerequisites) else 0.05
        obj_bonus = 1.3 if profile.objective in lesson.objective_tags else 0.7
        return max(1e-4, diff_score * prereq_ok * obj_bonus)

    def _cost(self, order: List[int], profile: StudentProfile) -> Tuple[float, int]:
        completed = set(profile.mastered_ids)
        violations = 0
        jump_penalty = 0.0
        prev_diff = LEVEL_TARGET.get(profile.level, 2.0)

        for idx in order:
            lesson = self.lessons[idx]
            missing = [p for p in lesson.prerequisites if p not in completed]
            violations += len(missing)
            jump_penalty += max(0.0, lesson.difficulty - prev_diff - 1.5) * 0.5
            prev_diff = 0.6 * prev_diff + 0.4 * lesson.difficulty
            completed.add(lesson.id)

        return violations * 10.0 + jump_penalty, violations

    def optimize(self, profile: StudentProfile) -> ACOResult:
        target_indices = [
            i for i, l in enumerate(self.lessons) if l.id not in set(profile.mastered_ids)
        ]

        if not target_indices:
            return ACOResult(
                included_in_budget=[],
                deferred_lessons=[],
                total_hours=0.0,
                best_cost=0.0,
                convergence=[0.0] * self.n_iterations,
                prerequisite_violations=0,
                notes=["Bravo ! Vous maîtrisez déjà toutes les notions proposées."],
            )

        pheromones = [[1.0] * self.n for _ in range(self.n)]
        best_order = list(target_indices)
        best_cost, best_violations = self._cost(best_order, profile)
        convergence: List[float] = []

        for _ in range(self.n_iterations):
            solutions = []
            for _ in range(self.n_ants):
                remaining = list(target_indices)
                completed = set(profile.mastered_ids)
                path = []
                prev = 0

                while remaining:
                    eligible = [
                        i for i in remaining
                        if all(p in completed for p in self.lessons[i].prerequisites)
                    ]
                    candidates = eligible if eligible else remaining

                    weights = [
                        (pheromones[prev][c] ** self.alpha)
                        * (self._heuristic(self.lessons[c], profile, completed) ** self.beta)
                        for c in candidates
                    ]
                    total_w = sum(weights)
                    if total_w <= 0:
                        chosen = self.rng.choice(candidates)
                    else:
                        r = self.rng.uniform(0, total_w)
                        acc = 0.0
                        chosen = candidates[-1]
                        for c, w in zip(candidates, weights):
                            acc += w
                            if r <= acc:
                                chosen = c
                                break

                    path.append(chosen)
                    completed.add(self.lessons[chosen].id)
                    remaining.remove(chosen)
                    prev = chosen

                cost, violations = self._cost(path, profile)
                solutions.append((path, cost))
                if cost < best_cost:
                    best_cost, best_violations = cost, violations
                    best_order = list(path)

            for i in range(self.n):
                for j in range(self.n):
                    pheromones[i][j] = max(0.05, pheromones[i][j] * (1.0 - self.evaporation))

            solutions.sort(key=lambda x: x[1])
            for path, cost in solutions[: max(1, self.n_ants // 4)]:
                deposit = 1.0 / (1.0 + cost)
                prev = 0
                for idx in path:
                    pheromones[prev][idx] += deposit
                    prev = idx

            convergence.append(best_cost)

        ordered = [self.lessons[i] for i in best_order]
        included, deferred = [], []
        elapsed = 0.0

        for lesson in ordered:
            if elapsed + lesson.duration_hours <= profile.available_hours + 1e-9:
                included.append(lesson)
                elapsed += lesson.duration_hours
            else:
                deferred.append(lesson)

        notes = []
        if profile.mastered_ids:
            names = [l.title for l in self.lessons if l.id in set(profile.mastered_ids)]
            notes.append(f"Déjà maîtrisé(s) (exclus du parcours) : {', '.join(names)}.")
        if deferred:
            names = [l.title for l in deferred]
            notes.append(
                f"Temps disponible ({profile.available_hours:.1f} h) atteint : "
                f"{', '.join(names)} gardé(s) pour la suite."
            )

        return ACOResult(
            included_in_budget=included,
            deferred_lessons=deferred,
            total_hours=elapsed,
            best_cost=best_cost,
            convergence=convergence,
            prerequisite_violations=best_violations,
            notes=notes,
        )
