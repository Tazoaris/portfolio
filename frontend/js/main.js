"use strict";

(() => {
    const HEALTH_ENDPOINT = "/api/health";
    const HEALTH_INTERVAL = 30000;
    const REQUEST_TIMEOUT = 5000;

    const yearElement = document.getElementById("current-year");
    const statusElement = document.getElementById("system-status");

    let healthCheckRunning = false;

    if (yearElement) {
        yearElement.textContent = new Date().getFullYear();
    }

    function updateStatus(state, message) {
        if (!statusElement) {
            return;
        }

        statusElement.dataset.state = state;
        statusElement.textContent = message;
    }

    async function checkHealth() {
        if (!statusElement || healthCheckRunning) {
            return;
        }

        healthCheckRunning = true;

        try {
            const response = await fetch(HEALTH_ENDPOINT, {
                method: "GET",
                credentials: "same-origin",
                cache: "no-store",
                signal: AbortSignal.timeout(REQUEST_TIMEOUT)
            });

            if (!response.ok) {
                throw new Error("Health check failed");
            }

            const data = await response.json();

            if (data.status !== "healthy") {
                throw new Error("Unexpected health status");
            }

            updateStatus("healthy", "Backend operational");

        } catch {
            updateStatus("offline", "Backend unavailable");

        } finally {
            healthCheckRunning = false;
        }
    }

    if (statusElement) {
        checkHealth();

        window.setInterval(() => {
            if (!document.hidden) {
                checkHealth();
            }
        }, HEALTH_INTERVAL);

        document.addEventListener("visibilitychange", () => {
            if (!document.hidden) {
                checkHealth();
            }
        });
    }
})();
