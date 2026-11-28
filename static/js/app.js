"use strict";

const API = {
    dashboard: "/api/dashboard/",
    planner: "/api/planner/estimate",
    stations: "/api/stations/",
    insights: "/api/insights/"
};

async function apiRequest(url, options = {}) {
    const response = await fetch(url, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {})
        }
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        const message = typeof data.detail === "string"
            ? data.detail
            : "Request failed. Please try again.";

        throw new Error(message);
    }

    return data;
}

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}

function showMessage(container, message, isError = false) {
    container.innerHTML = `
        <div class="insight-card ${isError ? "warning" : "good"}">
            <p>${escapeHTML(message)}</p>
        </div>
    `;
}

function renderInsights(container, insights) {
    if (!insights || insights.length === 0) {
        showMessage(container, "No insights available.");
        return;
    }

    container.innerHTML = insights.map(insight => `
        <article class="insight-card ${escapeHTML(insight.level)}">
            <h4>${escapeHTML(insight.title)}</h4>
            <p>${escapeHTML(insight.message)}</p>
            <p class="recommendation">
                ${escapeHTML(insight.recommendation)}
            </p>
        </article>
    `).join("");
}

// Dashboard
async function loadDashboard() {
    try {
        const data = await apiRequest(API.dashboard);

        document.getElementById("total-stations").textContent =
            data.summary.total_stations;

        document.getElementById("available-stations").textContent =
            data.summary.available_stations;

        document.getElementById("unavailable-stations").textContent =
            data.summary.unavailable_stations;

        const batteryFill = document.getElementById("battery-fill");
        const batteryPercentage = document.getElementById("battery-percentage");

        if (batteryFill && batteryPercentage) {
            // Width is driven by the .battery-fill rule in style.css
            // (kept out of inline styles so it isn't blocked by the
            // app's strict style-src CSP).
            batteryPercentage.textContent = "65%";
        }

        renderInsights(
            document.getElementById("dashboard-insights"),
            data.battery_insights
        );

        loadStations();
    } catch (error) {
        console.error("Dashboard error:", error);

        showMessage(
            document.getElementById("dashboard-insights"),
            "Unable to load dashboard. Check that the API is running.",
            true
        );
    }
}

// Charging planner
document.getElementById("planner-form").addEventListener("submit", async event => {
    event.preventDefault();

    const form = event.currentTarget;
    const resultContainer = document.getElementById("planner-result");
    const button = form.querySelector('button[type="submit"]');

    const payload = Object.fromEntries(new FormData(form));

    for (const key in payload) {
        payload[key] = Number(payload[key]);
    }

    resultContainer.classList.remove("hidden");
    showMessage(resultContainer, "Calculating charging estimate...");
    button.disabled = true;

    try {
        const data = await apiRequest(API.planner, {
            method: "POST",
            body: JSON.stringify(payload)
        });

        const duration = Number(data.estimated_duration_minutes);
        const hours = Math.floor(duration / 60);
        const minutes = Math.round(duration % 60);

        const durationText = hours > 0
            ? `${hours} hr ${minutes} min`
            : `${minutes} min`;

        resultContainer.innerHTML = `
            <h3>Charging Estimate</h3>
            <div class="result-grid">
                <div class="result-item">
                    <span>Energy Required</span>
                    <strong>${Number(data.energy_required_kwh).toFixed(2)} kWh</strong>
                </div>
                <div class="result-item">
                    <span>Estimated Duration</span>
                    <strong>${escapeHTML(durationText)}</strong>
                </div>
                <div class="result-item">
                    <span>Estimated Cost</span>
                    <strong>₹${Number(data.estimated_cost).toFixed(2)}</strong>
                </div>
            </div>
            <p class="muted">
                Estimated values only. Actual charging time and cost
                may vary based on vehicle, charger, temperature and tariffs.
            </p>
        `;
    } catch (error) {
        showMessage(resultContainer, error.message, true);
    } finally {
        button.disabled = false;
    }
});

// Charging stations
async function loadStations(location = "", connector = "") {
    const container = document.getElementById("stations-list");

    container.innerHTML = "<p class='muted'>Loading stations...</p>";

    const params = new URLSearchParams();

    if (location.trim()) {
        params.set("location", location.trim());
    }

    if (connector) {
        params.set("connector_type", connector);
    }

    const url = `${API.stations}?${params.toString()}`;

    try {
        const data = await apiRequest(url);

        if (!data.stations.length) {
            container.innerHTML = "<p>No matching stations found.</p>";
            return;
        }

        container.innerHTML = data.stations.map(station => `
            <article class="station-card">
                <h3>${escapeHTML(station.name)}</h3>
                <p>📍 ${escapeHTML(station.location)}</p>
                <p>🔌 ${escapeHTML(station.connector_type)}</p>
                <p>⚡ ${Number(station.power_kw).toFixed(1)} kW</p>
                <p>💰 ₹${Number(station.price_per_kwh).toFixed(2)} / kWh</p>
                <p>⭐ ${Number(station.rating).toFixed(1)}</p>
                <span class="station-status ${
                    station.available ? "available" : "unavailable"
                }">
                    ${station.available ? "Demo Available" : "Demo Unavailable"}
                </span>
            </article>
        `).join("");
    } catch (error) {
        console.error("Station loading error:", error);

        container.innerHTML = `
            <div class="insight-card warning">
                <p>Unable to load stations. Please try again.</p>
            </div>
        `;
    }
}

document.getElementById("station-search").addEventListener("click", () => {
    const location = document.getElementById("station-location").value;
    const connector = document.getElementById("station-connector").value;

    loadStations(location, connector);
});

document.getElementById("station-location").addEventListener("keydown", event => {
    if (event.key === "Enter") {
        event.preventDefault();
        document.getElementById("station-search").click();
    }
});

// Battery analysis
document.getElementById("insights-form").addEventListener("submit", async event => {
    event.preventDefault();

    const form = event.currentTarget;
    const container = document.getElementById("insights-result");
    const button = form.querySelector('button[type="submit"]');

    const payload = Object.fromEntries(new FormData(form));

    for (const key in payload) {
        payload[key] = Number(payload[key]);
    }

    showMessage(container, "Analyzing battery...");
    button.disabled = true;

    try {
        const data = await apiRequest(API.insights, {
            method: "POST",
            body: JSON.stringify(payload)
        });

        renderInsights(container, data.insights);
    } catch (error) {
        showMessage(container, error.message, true);
    } finally {
        button.disabled = false;
    }
});

// Navigation active state
document.querySelectorAll(".nav-link").forEach(link => {
    link.addEventListener("click", () => {
        document.querySelectorAll(".nav-link").forEach(item => {
            item.classList.remove("active");
        });

        link.classList.add("active");
    });
});

// Start application
document.addEventListener("DOMContentLoaded", loadDashboard);