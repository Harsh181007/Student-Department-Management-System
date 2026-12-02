(function (window) {
  "use strict";

  const rawBase = document.body?.dataset?.apiBase || "http://127.0.0.1:8000/api";
  const API_BASE = rawBase.replace(/\/+$/, "");

  function showAlert(message, type = "info") {
    const banner = document.getElementById("alert-banner");
    if (!banner) return;
    banner.textContent = message;
    banner.className = "alert";
    if (type === "success") banner.classList.add("alert--success");
    else if (type === "error") banner.classList.add("alert--error");
    else if (type === "warning") banner.classList.add("alert--warning");
    banner.classList.remove("hidden");
    banner.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function clearAlert() {
    const banner = document.getElementById("alert-banner");
    if (!banner) return;
    banner.textContent = "";
    banner.className = "alert hidden";
  }

  function clearFieldErrors(formElement) {
    if (!formElement) return;
    formElement.querySelectorAll(".field-error").forEach((el) => {
      el.textContent = "";
    });
  }

  function applyFieldErrors(formElement, errorPayload) {
    clearFieldErrors(formElement);
    if (!formElement || !errorPayload || typeof errorPayload !== "object") {
      return;
    }

    const messages = [];
    Object.entries(errorPayload).forEach(([field, errVal]) => {
      const text = Array.isArray(errVal) ? errVal.join(" ") : String(errVal);
      const target = formElement.querySelector(`[data-error-for="${field}"]`);
      if (target) {
        target.textContent = text;
      } else {
        messages.push(
          field === "detail" || field === "non_field_errors"
            ? text
            : `${field}: ${text}`
        );
      }
    });

    if (messages.length > 0) {
      showAlert(messages.join(" | "), "error");
    }
  }

  async function apiRequest(path, options = {}) {
    const normalizedPath = path.startsWith("/") ? path : `/${path}`;
    const url = `${API_BASE}${normalizedPath}`;
    const headers = Object.assign(
      { Accept: "application/json" },
      options.body !== undefined ? { "Content-Type": "application/json" } : {},
      options.headers || {}
    );

    let response;
    try {
      response = await fetch(url, {
        method: options.method || "GET",
        headers,
        body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
      });
    } catch (_) {
      const err = new Error(
        "Unable to reach the backend API server at http://127.0.0.1:8000. Make sure the backend server is running."
      );
      err.status = 0;
      err.data = null;
      throw err;
    }

    let data = null;
    if (response.status !== 204) {
      const contentType = response.headers.get("content-type") || "";
      const rawText = await response.text();
      if (rawText) {
        if (contentType.includes("application/json")) {
          try {
            data = JSON.parse(rawText);
          } catch (_) {
            data = { detail: "Invalid JSON response received from server." };
          }
        } else {
          data = { detail: rawText };
        }
      }
    }

    if (!response.ok) {
      const defaultMsg =
        response.status === 404
          ? "Requested record was not found."
          : `Request failed with status ${response.status}.`;
      const detailText =
        data && typeof data === "object" && data.detail ? data.detail : defaultMsg;
      const err = new Error(detailText);
      err.status = response.status;
      err.data = data;
      throw err;
    }

    return data;
  }

  function renderStatusBadge(statusValue) {
    const span = document.createElement("span");
    const normalized = String(statusValue || "").toLowerCase();
    span.className = "badge";
    if (normalized === "active") {
      span.classList.add("badge--active");
      span.textContent = "Active";
    } else if (normalized === "graduated") {
      span.classList.add("badge--graduated");
      span.textContent = "Graduated";
    } else {
      span.classList.add("badge--inactive");
      span.textContent = statusValue || "Inactive";
    }
    return span;
  }

  function renderBooleanActiveBadge(isActive) {
    return renderStatusBadge(isActive ? "Active" : "Inactive");
  }

  window.PortalApi = {
    API_BASE,
    apiRequest,
    showAlert,
    clearAlert,
    clearFieldErrors,
    applyFieldErrors,
    renderStatusBadge,
    renderBooleanActiveBadge,
  };
})(window);
