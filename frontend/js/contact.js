"use strict";

(() => {
    const CONTACT_ENDPOINT = "/api/contact";
    const REQUEST_TIMEOUT = 10000;

    const form = document.getElementById("contact-form");
    const submitButton = document.getElementById("contact-submit");
    const messageElement = document.getElementById("form-message");

    if (!form || !submitButton || !messageElement) {
        return;
    }

    const fields = {
        name: document.getElementById("name"),
        email: document.getElementById("email"),
        subject: document.getElementById("subject"),
        message: document.getElementById("message")
    };

    if (Object.values(fields).some(field => !field)) {
        return;
    }

    const limits = {
        name: [2, 80],
        email: [1, 254],
        subject: [3, 120],
        message: [10, 2000]
    };

    const defaultButtonText = submitButton.textContent.trim();

    let submitting = false;

    function showMessage(state, message) {
        messageElement.dataset.state = state;
        messageElement.textContent = message;
    }

    function clearErrors() {
        Object.values(fields).forEach(field => {
            field.removeAttribute("aria-invalid");
        });
    }

    function markInvalid(fieldName) {
        if (Object.hasOwn(fields, fieldName)) {
            fields[fieldName].setAttribute(
                "aria-invalid",
                "true"
            );
        }
    }

    function collectData() {
        return {
            name: fields.name.value.trim(),
            email: fields.email.value.trim(),
            subject: fields.subject.value.trim(),
            message: fields.message.value.trim()
        };
    }

    function validateData(data) {
        clearErrors();

        let firstInvalidField = null;

        for (const [fieldName, value] of Object.entries(data)) {
            const [minimum, maximum] = limits[fieldName];
            const length = Array.from(value).length;

            if (length < minimum || length > maximum) {
                markInvalid(fieldName);

                if (!firstInvalidField) {
                    firstInvalidField = fields[fieldName];
                }
            }
        }

        if (!fields.email.validity.valid) {
            markInvalid("email");

            if (!firstInvalidField) {
                firstInvalidField = fields.email;
            }
        }

        if (firstInvalidField) {
            showMessage(
                "error",
                "Please check the highlighted fields."
            );

            firstInvalidField.focus();

            return false;
        }

        return true;
    }

    function setSubmitting(state) {
        submitting = state;
        submitButton.disabled = state;

        submitButton.textContent = state
            ? "Validating…"
            : defaultButtonText;

        form.setAttribute("aria-busy", String(state));
    }

    async function handleSubmit(event) {
        event.preventDefault();

        if (submitting) {
            return;
        }

        const data = collectData();

        if (!validateData(data)) {
            return;
        }

        setSubmitting(true);

        showMessage(
            "loading",
            "Validating your submission…"
        );

        try {
            const response = await fetch(CONTACT_ENDPOINT, {
                method: "POST",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                    "Accept": "application/json"
                },
                body: JSON.stringify(data),
                signal: AbortSignal.timeout(REQUEST_TIMEOUT)
            });

            if (response.status === 422) {
                showMessage(
                    "error",
                    "The server rejected the submission. Please check your input."
                );

                return;
            }

            if (response.status === 429) {
                showMessage(
                    "error",
                    "Too many requests. Please try again later."
                );

                return;
            }

            if (response.status === 413) {
                showMessage(
                    "error",
                    "The submission is too large."
                );

                return;
            }

            if (response.status === 503) {
                showMessage(
                    "error",
                    "The contact service is temporarily unavailable."
                );

                return;
            }

            if (!response.ok) {
                throw new Error("Contact request failed");
            }

            const result = await response.json();

            if (result.status === "stored") {
                form.reset();

                showMessage(
                    "success",
                    "Your message has been received. Thank you for reaching out."
                );

            } else if (result.status === "validated") {
                showMessage(
                    "success",
                    "Validation successful. Your message has not been stored."
                );

            } else {
                throw new Error("Unexpected server response");
            }

        } catch {
            showMessage(
                "error",
                "Submission could not be confirmed. Your message may have been received."
            );

        } finally {
            setSubmitting(false);
        }
    }

    Object.values(fields).forEach(field => {
        field.addEventListener("input", () => {
            field.removeAttribute("aria-invalid");

            if (!submitting) {
                messageElement.textContent = "";
                delete messageElement.dataset.state;
            }
        });
    });

    form.addEventListener("submit", handleSubmit);

    submitButton.disabled = false;
})();
