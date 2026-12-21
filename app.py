import os
from flask import Flask, jsonify, redirect, render_template, request, session, url_for

from backend.aco_optimizer import ACOPathOptimizer
from backend.auth import authenticate_user, register_user, update_user_profile
from backend.lessons import get_python_catalog
from backend.models import StudentProfile

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "aco-python-path-secret-key-2026")

CATALOG = get_python_catalog()
TITLE_BY_ID = {l.id: l.title for l in CATALOG}


def _current_profile_from_session() -> StudentProfile:
    user = session["user"]
    saved = user.get("profile", {})
    return StudentProfile(
        name=user.get("full_name", "Étudiant"),
        level=saved.get("level", "Débutant"),
        available_hours=float(saved.get("available_hours", 5.0)),
        objective=saved.get("objective", "Apprendre les bases"),
        mastered_ids=list(saved.get("mastered_ids", [])),
    )


def _serialize_result(profile: StudentProfile, result):
    return {
        "profile": {
            "name": profile.name,
            "level": profile.level,
            "available_hours": profile.available_hours,
            "objective": profile.objective,
            "mastered_ids": profile.mastered_ids,
        },
        "total_hours": round(result.total_hours, 2),
        "best_cost": round(result.best_cost, 3),
        "prerequisite_violations": result.prerequisite_violations,
        "convergence": [round(x, 3) for x in result.convergence],
        "notes": result.notes,
        "included": [
            {
                "order": idx + 1,
                "id": l.id,
                "title": l.title,
                "difficulty": l.difficulty,
                "duration_hours": l.duration_hours,
                "summary": l.summary,
                "prerequisites": [TITLE_BY_ID[p] for p in l.prerequisites if p in TITLE_BY_ID],
            }
            for idx, l in enumerate(result.included_in_budget)
        ],
        "deferred": [
            {
                "id": l.id,
                "title": l.title,
                "difficulty": l.difficulty,
                "duration_hours": l.duration_hours,
                "summary": l.summary,
            }
            for l in result.deferred_lessons
        ],
    }


@app.route("/")
def index():
    if "user" not in session:
        return redirect(url_for("auth_page"))
    return redirect(url_for("dashboard"))


@app.route("/auth")
def auth_page():
    if "user" in session:
        return redirect(url_for("dashboard"))
    return render_template("auth.html")


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("auth_page"))
    profile = _current_profile_from_session()
    result = ACOPathOptimizer(CATALOG).optimize(profile)
    data = _serialize_result(profile, result)
    catalog_list = [
        {
            "id": l.id,
            "title": l.title,
            "difficulty": l.difficulty,
            "duration_hours": l.duration_hours,
            "summary": l.summary,
            "prerequisites": [TITLE_BY_ID[p] for p in l.prerequisites if p in TITLE_BY_ID],
        }
        for l in CATALOG
    ]
    return render_template(
        "dashboard.html",
        user=session["user"],
        data=data,
        catalog=catalog_list,
    )


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("auth_page"))


# ---------------------- API REST ----------------------
@app.route("/api/login", methods=["POST"])
def api_login():
    payload = request.get_json(silent=True) or {}
    ok, user_data, msg = authenticate_user(payload.get("email", ""), payload.get("password", ""))
    if not ok:
        return jsonify({"ok": False, "message": msg}), 401
    session["user"] = user_data
    return jsonify({"ok": True, "message": msg, "redirect": url_for("dashboard")})


@app.route("/api/register", methods=["POST"])
def api_register():
    payload = request.get_json(silent=True) or {}
    ok, msg = register_user(
        payload.get("email", ""),
        payload.get("full_name", ""),
        payload.get("password", ""),
    )
    status = 200 if ok else 400
    return jsonify({"ok": ok, "message": msg}), status


@app.route("/api/optimize", methods=["POST"])
def api_optimize():
    if "user" not in session:
        return jsonify({"ok": False, "message": "Non authentifié."}), 401

    payload = request.get_json(silent=True) or {}
    user = session["user"]
    full_name = (payload.get("full_name") or user["full_name"]).strip() or user["full_name"]
    level = payload.get("level", "Débutant")
    available_hours = float(payload.get("available_hours", 5.0))
    objective = payload.get("objective", "Apprendre les bases")
    mastered_ids = payload.get("mastered_ids", [])

    if payload.get("save_profile", True):
        new_profile = {
            "level": level,
            "available_hours": available_hours,
            "objective": objective,
            "mastered_ids": mastered_ids,
        }
        update_user_profile(user["email"], full_name, new_profile)
        session["user"]["full_name"] = full_name
        session["user"]["profile"] = new_profile
        session.modified = True

    profile = StudentProfile(
        name=full_name,
        level=level,
        available_hours=available_hours,
        objective=objective,
        mastered_ids=mastered_ids,
    )
    result = ACOPathOptimizer(CATALOG).optimize(profile)
    return jsonify({"ok": True, **_serialize_result(profile, result)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)
