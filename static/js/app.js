let currentData = window.INITIAL_ACO_DATA;
let acoChart = null;
const doneLessons = new Set();

function updateProgress() {
    const total = currentData.included.length;
    if (total === 0) {
        document.getElementById("progressBar").style.width = "0%";
        document.getElementById("progressText").textContent = "0% complété";
        return;
    }
    const doneCount = currentData.included.filter(l => doneLessons.has(l.id)).length;
    const pct = Math.round((doneCount / total) * 100);
    document.getElementById("progressBar").style.width = pct + "%";
    document.getElementById("progressText").textContent = `${pct}% complété (${doneCount}/${total})`;
}

function renderPath(data) {
    currentData = data;
    document.getElementById("navUserName").textContent = data.profile.name;
    document.getElementById("kpiLevel").textContent = data.profile.level;
    document.getElementById("kpiHours").textContent = data.total_hours;
    document.getElementById("kpiBudget").textContent = data.profile.available_hours;
    document.getElementById("kpiCount").textContent = data.included.length;
    document.getElementById("kpiViolations").textContent =
        data.prerequisite_violations === 0 ? "100%" : `${data.prerequisite_violations} alerte(s)`;

    const container = document.getElementById("pathContainer");
    if (!data.included.length) {
        container.innerHTML = `<div class="alert alert-info mb-0">Aucune leçon ne tient dans ce budget horaire. Augmentez le temps disponible.</div>`;
    } else {
        container.innerHTML = data.included.map(l => {
            const isDone = doneLessons.has(l.id);
            const prereq = l.prerequisites.length ? l.prerequisites.join(", ") : "Aucun";
            return `
                <div class="step-card d-flex align-items-start gap-3 ${isDone ? 'done' : ''}" id="card_${l.id}">
                    <div class="step-badge">${l.order}</div>
                    <div class="flex-grow-1">
                        <div class="d-flex flex-wrap justify-content-between align-items-center gap-2">
                            <div class="form-check mb-0">
                                <input class="form-check-input lesson-done-cb" type="checkbox" data-id="${l.id}" id="done_${l.id}" ${isDone ? 'checked' : ''}>
                                <label class="form-check-label fw-bold" for="done_${l.id}">${l.title}</label>
                            </div>
                            <div class="d-flex gap-2">
                                <span class="badge bg-primary-subtle text-primary-emphasis">${l.duration_hours} h</span>
                                <span class="badge bg-secondary-subtle text-secondary-emphasis">Difficulté ${l.difficulty}/5</span>
                            </div>
                        </div>
                        <p class="small text-muted mb-1 mt-1">${l.summary}</p>
                        <div class="small text-muted"><i class="bi bi-diagram-3 me-1"></i>Prérequis : ${prereq}</div>
                    </div>
                </div>
            `;
        }).join("");

        container.querySelectorAll(".lesson-done-cb").forEach(cb => {
            cb.addEventListener("change", () => {
                const id = cb.dataset.id;
                const card = document.getElementById(`card_${id}`);
                if (cb.checked) {
                    doneLessons.add(id);
                    card.classList.add("done");
                } else {
                    doneLessons.delete(id);
                    card.classList.remove("done");
                }
                updateProgress();
            });
        });
    }

    const deferredBox = document.getElementById("deferredContainer");
    if (data.deferred.length) {
        const items = data.deferred.map(d => `${d.title} (${d.duration_hours} h)`).join(", ");
        deferredBox.innerHTML = `<div class="alert alert-light border small mb-0"><i class="bi bi-clock-history me-1 text-warning"></i><strong>Reporté(s) à la prochaine session :</strong> ${items}</div>`;
    } else {
        deferredBox.innerHTML = "";
    }

    updateProgress();
    renderChart(data.convergence);
}

function renderChart(values) {
    const ctx = document.getElementById("convergenceChart");
    if (!ctx) return;
    if (acoChart) acoChart.destroy();
    acoChart = new Chart(ctx, {
        type: "line",
        data: {
            labels: values.map((_, i) => `It ${i + 1}`),
            datasets: [{
                label: "Coût optimal ACO",
                data: values,
                borderColor: "#0d6efd",
                backgroundColor: "rgba(13, 110, 253, 0.12)",
                fill: true,
                tension: 0.3,
                pointRadius: 2
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: true } },
            scales: { y: { beginAtZero: true } }
        }
    });
}

document.getElementById("availableHours").addEventListener("input", (e) => {
    document.getElementById("hoursLabel").textContent = `${e.target.value} h`;
});

document.getElementById("profileForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const btn = document.getElementById("runAcoBtn");
    btn.disabled = true;
    btn.innerHTML = `<span class="spinner-border spinner-border-sm me-2"></span>Optimisation...`;

    const mastered = Array.from(document.querySelectorAll(".mastered-cb:checked")).map(cb => cb.value);
    const res = await fetch("/api/optimize", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            full_name: document.getElementById("fullName").value,
            level: document.getElementById("level").value,
            available_hours: parseFloat(document.getElementById("availableHours").value),
            objective: document.getElementById("objective").value,
            mastered_ids: mastered,
            save_profile: true
        })
    });
    const data = await res.json();
    btn.disabled = false;
    btn.innerHTML = `<i class="bi bi-magic me-1"></i>Optimiser avec ACO`;

    if (data.ok) {
        renderPath(data);
        new bootstrap.Toast(document.getElementById("saveToast")).show();
    }
});

document.getElementById("exportJsonBtn").addEventListener("click", () => {
    const blob = new Blob([JSON.stringify(currentData, null, 2)], {type: "application/json"});
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "mon_parcours_python_aco.json";
    a.click();
});

renderPath(currentData);
