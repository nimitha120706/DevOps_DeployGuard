
 // Complaint submission
const complaintForm = document.getElementById("complaintForm");
const complaintMessage = document.getElementById("complaintMessage");

complaintForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    try {
        const response = await fetch("/complaint", {
            method: "POST",
            body: new FormData(complaintForm)
        });

        const data = await response.json();

        complaintMessage.textContent = data.message;
        complaintMessage.style.color =
            response.ok ? "green" : "red";

        if (response.ok) {
            complaintForm.reset();
        }
    } catch (error) {
        complaintMessage.textContent =
            "CivicTrack is unavailable. Please try again later.";
        complaintMessage.style.color = "red";
    }
});


// DeployGuard recovery demonstration
const failureButton = document.getElementById("failureButton");
const healthStatus = document.getElementById("healthStatus");
const recoveryMessage = document.getElementById("recoveryMessage");

if (failureButton && healthStatus && recoveryMessage) {

    let failureTriggered =
        sessionStorage.getItem("deployguard-demo-used") === "true";

    let outageDetected = false;
    let failureTime = null;
    let recoverySeconds = null;
    let recoveryCompleted = false;
    let checking = false;
    let triggering = false;
    let requestError = false;

    // Update application status
    function updateStatus(status, message, details) {
        healthStatus.className = "status " + status;
        healthStatus.textContent = message;
        recoveryMessage.textContent = details;
    }

    // Monitor the real application health endpoint
    async function checkHealth() {

        if (checking || triggering) return;
        checking = true;

        try {
            const response = await fetch("/health", {
                cache: "no-store",
                signal: AbortSignal.timeout(3000)
            });

            if (!response.ok) {
                throw new Error("Health check failed");
            }

            const data = await response.json();

            if (data.status !== "healthy") {
                throw new Error("Application is unhealthy");
            }

            // Record recovery time only once
            if (outageDetected) {

                if (failureTime !== null && !recoveryCompleted) {
                    recoverySeconds = Math.round(
                        (Date.now() - failureTime) / 1000
                    );
                }

                recoveryCompleted = true;
                outageDetected = false;
            }

            // Preserve the completed recovery result
            if (recoveryCompleted) {

                updateStatus(
                    "online",
                    "CivicTrack is online.",
                    recoverySeconds !== null
                        ? `Application availability restored in approximately ${recoverySeconds} seconds.`
                        : "Application availability restored."
                );

            } else if (requestError) {

                updateStatus(
                    "online",
                    "CivicTrack is online.",
                    "Failure request could not be confirmed. No outage detected yet."
                );

            } else {

                updateStatus(
                    "online",
                    "CivicTrack is online.",
                    failureTriggered
                        ? "Demo already used in this tab."
                        : "Application health check is successful."
                );
            }

            failureButton.disabled = failureTriggered;

        } catch (error) {

            outageDetected = true;

            updateStatus(
                "offline",
                "CivicTrack is unavailable.",
                "The health check is failing. Kubernetes should restart the application automatically."
            );

            failureButton.disabled = true;

        } finally {
            checking = false;
        }
    }


    // Trigger a controlled application failure
    failureButton.addEventListener("click", async () => {

        if (failureTriggered || checking || triggering) return;

        failureTriggered = true;
        triggering = true;
        failureButton.disabled = true;

        sessionStorage.setItem(
            "deployguard-demo-used",
            "true"
        );

        outageDetected = false;
        recoveryCompleted = false;
        recoverySeconds = null;
        requestError = false;
        failureTime = Date.now();

        updateStatus(
            "checking",
            "Triggering application failure...",
            "Waiting for the application health check."
        );

        try {
            const response = await fetch("/simulate-failure", {
                method: "POST",
                signal: AbortSignal.timeout(3000)
            });

            if (!response.ok) {
                throw new Error("Failure request unsuccessful");
            }

        } catch (error) {

            requestError = true;
            console.log("Failure request error:", error);

        } finally {
            triggering = false;
        }

        await checkHealth();
    });


    // Initial health check
    checkHealth();

    // Monitor application health every two seconds
    setInterval(checkHealth, 2000);
}
