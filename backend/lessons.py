from typing import List
from backend.models import Lesson


def get_python_catalog() -> List[Lesson]:
    """Les 6 notions Python calibrées pour l'exemple pédagogique (5h = 5 premières notions)."""
    return [
        Lesson(
            id="intro",
            title="Introduction à Python",
            difficulty=1,
            duration_hours=0.75,
            prerequisites=[],
            objective_tags=["Apprendre les bases", "Maîtriser la logique", "Préparer la POO"],
            summary="Découverte de Python, installation et premiers affichages.",
        ),
        Lesson(
            id="vars_cond",
            title="Variables et conditions",
            difficulty=2,
            duration_hours=1.0,
            prerequisites=["intro"],
            objective_tags=["Apprendre les bases", "Maîtriser la logique", "Préparer la POO"],
            summary="Stocker des données et prendre des décisions avec if / elif / else.",
        ),
        Lesson(
            id="loops",
            title="Boucles",
            difficulty=2,
            duration_hours=1.0,
            prerequisites=["vars_cond"],
            objective_tags=["Apprendre les bases", "Maîtriser la logique", "Préparer la POO"],
            summary="Répéter des actions automatiquement avec for et while.",
        ),
        Lesson(
            id="functions",
            title="Fonctions",
            difficulty=3,
            duration_hours=1.25,
            prerequisites=["loops"],
            objective_tags=["Apprendre les bases", "Maîtriser la logique", "Préparer la POO"],
            summary="Organiser et réutiliser son code grâce aux fonctions.",
        ),
        Lesson(
            id="lists",
            title="Listes",
            difficulty=3,
            duration_hours=1.0,
            prerequisites=["functions"],
            objective_tags=["Apprendre les bases", "Maîtriser la logique", "Préparer la POO"],
            summary="Stocker et manipuler plusieurs valeurs dans une seule variable.",
        ),
        Lesson(
            id="oop",
            title="Programmation orientée objet",
            difficulty=5,
            duration_hours=2.0,
            prerequisites=["lists"],
            objective_tags=["Préparer la POO"],
            summary="Créer des classes et des objets pour structurer des projets complets.",
        ),
    ]
