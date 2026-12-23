(() => {
    "use strict";

    const state = { mode: "single" };

    const $ = (sel) => document.querySelector(sel);
    const t = (key) => (window.I18N ? window.I18N.t(key) : key);

    const healthDot      = $("#healthDot");
    const healthText     = $("#healthText");
    const singleField    = $("#singleField");
    const bulkField      = $("#bulkField");
    const singleUrl      = $("#singleUrl");
    const bulkUrls       = $("#bulkUrls");
    const bulkKey        = $("#bulkKey");
    const bypassBtn      = $("#bypassBtn");
    const clearBtn       = $("#clearBtn");
    const results        = $("#results");
    const resultsCount   = $("#resultsCount");
    const providersList  = $("#providersList");
    const langBtn        = $("#langBtn");

    async function checkHealth() {
        try {
            const res = await fetch("/api/health");
            if (!res.ok) throw new Error("bad status");
            const data = await res.json();
            healthDot.classList.remove("err");
            healthDot.classList.add("ok");
            healthText.textContent = `${data.app} · v${data.version} · DB ${data.database}`;
        } catch {
            healthDot.classList.remove("ok");
            healthDot.classList.add("err");
            healthText.textContent = t("health.offline");
        }
    }

    document.querySelectorAll(".tab").forEach((tab) => {
        tab.addEventListener("click", () => {
            document.querySelectorAll(".tab")
                .forEach((x) => x.classList.remove("active"));
            tab.classList.add("active");
            state.mode = tab.dataset.mode;
            singleField.classList.toggle("hidden", state.mode !== "single");
            bulkField.classList.toggle("hidden", state.mode !== "bulk");
        });
    });

    function escapeHtml(s) {
        return String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;",
        }[c]));
    }

    function buildResultElement(item) {
        const el = document.createElement("div");
        el.className = `result-item ${item.success ? "success" : "error"}`;

        const finalUrl = item.final_url || item.url || "";
        const finalHtml = item.success && finalUrl
            ? `<a href="${escapeHtml(finalUrl)}" target="_blank" rel="noopener noreferrer">${escapeHtml(finalUrl)}</a>`
            : escapeHtml(finalUrl || "—");

        const copyLabel = t("button.copy");
        const okLabel = t("status.ok");
        const failedLabel = t("status.failed");

        el.innerHTML = `
            <div class="result-url">${escapeHtml(item.url || "—")}</div>
            <div class="result-final">${finalHtml}</div>
            <div class="result-meta">
                <span class="tag ${item.success ? "ok" : "error"}">
                    ${item.success ? okLabel : failedLabel}
                </span>
                ${item.provider
                    ? `<span class="tag">${escapeHtml(item.provider)}</span>`
                    : ""}
                <span>${escapeHtml(item.message || "")}</span>
                ${finalUrl
                    ? `<button class="btn-copy" data-url="${escapeHtml(finalUrl)}">${copyLabel}</button>`
                    : ""}
            </div>
        `;

        const copyBtn = el.querySelector(".btn-copy");
        if (copyBtn) {
            copyBtn.addEventListener("click", async () => {
                const url = copyBtn.dataset.url;
                try {
                    await navigator.clipboard.writeText(url);
                    copyBtn.textContent = t("button.copied");
                    setTimeout(() => (copyBtn.textContent = t("button.copy")), 1200);
                } catch {
                    copyBtn.textContent = t("button.failed");
                    setTimeout(() => (copyBtn.textContent = t("button.copy")), 1200);
                }
            });
        }
        return el;
    }

    function appendResults(items) {
        const placeholder = results.querySelector(".empty");
        if (placeholder) results.innerHTML = "";
        items.forEach((item) => results.prepend(buildResultElement(item)));
        resultsCount.textContent =
            String(results.querySelectorAll(".result-item").length);
    }

    function setLoading(on) {
        bypassBtn.disabled = on;
        bypassBtn.querySelector(".btn-label").textContent =
            on ? t("button.working") : t("button.bypass");
    }

    async function submit() {
        let payload, endpoint;
        const headers = { "Content-Type": "application/json" };

        if (state.mode === "single") {
            const url = singleUrl.value.trim();
            if (!url) {
                appendResults([{
                    success: false, url: "—", provider: null,
                    message: t("message.enter_url"),
                }]);
                return;
            }
            payload = { url };
            endpoint = "/api/bypass/single";
        } else {
            const urls = bulkUrls.value
                .split("\n")
                .map((s) => s.trim())
                .filter(Boolean);
            if (!urls.length) {
                appendResults([{
                    success: false, url: "—", provider: null,
                    message: t("message.enter_urls"),
                }]);
                return;
            }
            const key = bulkKey.value.trim();
            if (!key) {
                appendResults([{
                    success: false, url: "—", provider: null,
                    message: t("message.enter_key"),
                }]);
                return;
            }
            payload = { urls };
            endpoint = "/api/bypass/bulk";
            headers["Authorization"] = `Bearer ${key}`;
        }

        setLoading(true);
        try {
            const res = await fetch(endpoint, {
                method: "POST",
                headers,
                body: JSON.stringify(payload),
            });

            if (!res.ok) {
                let detail = `HTTP ${res.status}`;
                try {
                    const err = await res.json();
                    if (err && err.detail) detail = String(err.detail);
                } catch { /* ignore */ }
                appendResults([{
                    success: false, url: "—", provider: null, message: detail,
                }]);
                return;
            }

            const data = await res.json();
            if (state.mode === "single") {
                appendResults([data]);
            } else {
                appendResults(data);
            }
        } catch (err) {
            appendResults([{
                success: false, url: "—", provider: null,
                message: t("message.network_error"),
            }]);
        } finally {
            setLoading(false);
        }
    }

    function categoryLabel(cat) {
        return t(`category.${cat}`) || cat;
    }
    function statusLabel(st) {
        return t(`status.${st}`) || st;
    }

    async function loadProviders() {
        try {
            const res = await fetch("/api/providers");
            if (!res.ok) throw new Error("bad status");
            const providers = await res.json();

            if (!providers.length) {
                providersList.innerHTML =
                    `<div class="empty">${escapeHtml(t("providers.empty"))}</div>`;
                return;
            }

            providersList.innerHTML = providers.map((p) => {
                const statusClass =
                    p.status === "implemented" ? "ok"
                    : p.status === "planned" ? "planned"
                    : "error";
                return `
                    <div class="provider-row">
                        <span class="provider-name">${escapeHtml(p.name)}</span>
                        <span class="provider-cat">${escapeHtml(categoryLabel(p.category))}</span>
                        <span>
                            <span class="tag ${statusClass}">${escapeHtml(statusLabel(p.status))}</span>
                        </span>
                        <span class="provider-desc">${escapeHtml(p.description)}</span>
                    </div>
                `;
            }).join("");
        } catch {
            providersList.innerHTML =
                `<div class="empty">${escapeHtml(t("providers.failed"))}</div>`;
        }
    }

    if (langBtn && window.I18N) {
        langBtn.addEventListener("click", () => {
            window.I18N.toggle();
            loadProviders();
            checkHealth();
        });
        window.addEventListener("trl:lang-changed", () => {
            document.querySelectorAll(".btn-copy").forEach((btn) => {
                btn.textContent = t("button.copy");
            });
        });
    }

    bypassBtn.addEventListener("click", submit);
    clearBtn.addEventListener("click", () => {
        singleUrl.value = "";
        bulkUrls.value = "";
        bulkKey.value = "";
        results.innerHTML =
            `<div class="empty">${escapeHtml(t("results.empty"))}</div>`;
        resultsCount.textContent = "0";
    });

    function bootstrap() {
        checkHealth();
        loadProviders();
        setInterval(checkHealth, 30000);
    }

    if (window.I18N) {
        setTimeout(bootstrap, 0);
    } else {
        bootstrap();
    }
})();
