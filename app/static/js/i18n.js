/* Internationalization: English + Arabic with RTL/LTR switching. */

window.I18N = (() => {
    "use strict";

    const translations = {
        en: {
            "brand": "TRL Bypass",
            "tagline": "Link Processing Console",
            "subtitle": "Process allowed links through modular providers. No ad / key / paywall bypass is performed.",
            "tabs.single": "Single",
            "tabs.bulk": "Bulk",
            "field.url": "URL",
            "field.urls": "URLs (one per line)",
            "field.api_key": "API Key (required for bulk)",
            "placeholder.url": "https://example.com/...",
            "placeholder.urls": "https://example.com/a\nhttps://example.com/b",
            "placeholder.api_key": "trl_...",
            "hint.bulk_key": "Bulk mode requires an API key with bulk permission. Contact the administrator to obtain one.",
            "button.bypass": "Bypass",
            "button.clear": "Clear",
            "button.copy": "Copy",
            "button.copied": "Copied",
            "button.failed": "Failed",
            "button.working": "Working…",
            "results.title": "Results",
            "results.empty": "No results yet.",
            "providers.title": "Supported Services",
            "providers.hint": "Providers marked implemented are live. Planned providers are not yet active.",
            "providers.loading": "Loading providers…",
            "providers.empty": "No providers registered.",
            "providers.failed": "Failed to load providers.",
            "api.title": "API Information",
            "api.method": "Method",
            "api.endpoint": "Endpoint",
            "api.description": "Description",
            "api.health": "Liveness probe",
            "api.single": "Process one URL (anonymous allowed)",
            "api.bulk": "Process up to 100 URLs (API key required)",
            "api.providers": "List providers and their status",
            "api.admin_create": "Create API key (admin token required)",
            "api.admin_list": "List API keys (admin token required)",
            "api.admin_delete": "Revoke API key (admin token required)",
            "footer.version": "TRL Bypass · v0.3.0",
            "footer.notice": "Allowed links only",
            "health.checking": "Checking API…",
            "health.offline": "API offline",
            "status.ok": "OK",
            "status.failed": "FAILED",
            "status.planned": "planned",
            "status.implemented": "implemented",
            "status.unavailable": "unavailable",
            "category.key_systems": "Key Systems",
            "category.ad_link": "Ad-Link",
            "category.paste_services": "Paste Services",
            "category.generic": "Generic",
            "message.enter_url": "Please enter a URL.",
            "message.enter_urls": "Please enter at least one URL.",
            "message.enter_key": "API key is required for bulk mode.",
            "message.network_error": "Network error",
            "lang.other": "العربية",
            "lang.code": "en",
            "lang.dir": "ltr"
        },
        ar: {
            "brand": "TRL Bypass",
            "tagline": "منصة معالجة الروابط",
            "subtitle": "معالجة الروابط المسموح بها عبر مزودات معيارية. لا يتم تجاوز الإعلانات أو المفاتيح أو الاشتراكات.",
            "tabs.single": "مفرد",
            "tabs.bulk": "متعدد",
            "field.url": "الرابط",
            "field.urls": "الروابط (رابط في كل سطر)",
            "field.api_key": "مفتاح API (مطلوب للوضع المتعدد)",
            "placeholder.url": "https://example.com/...",
            "placeholder.urls": "https://example.com/a\nhttps://example.com/b",
            "placeholder.api_key": "trl_...",
            "hint.bulk_key": "الوضع المتعدد يتطلب مفتاح API مع صلاحية الدفعات. تواصل مع المسؤول للحصول على مفتاح.",
            "button.bypass": "معالجة",
            "button.clear": "مسح",
            "button.copy": "نسخ",
            "button.copied": "تم النسخ",
            "button.failed": "فشل",
            "button.working": "جاري العمل…",
            "results.title": "النتائج",
            "results.empty": "لا توجد نتائج بعد.",
            "providers.title": "الخدمات المدعومة",
            "providers.hint": "المزودات المعلّمة مفعّلة تعمل. المزودات المخططة غير مفعّلة بعد.",
            "providers.loading": "جاري تحميل المزودات…",
            "providers.empty": "لا توجد مزودات مسجّلة.",
            "providers.failed": "فشل تحميل المزودات.",
            "api.title": "معلومات API",
            "api.method": "الطريقة",
            "api.endpoint": "المسار",
            "api.description": "الوصف",
            "api.health": "فحص الحالة",
            "api.single": "معالجة رابط واحد (مسموح بدون مفتاح)",
            "api.bulk": "معالجة حتى 100 رابط (مفتاح API مطلوب)",
            "api.providers": "قائمة المزودات وحالتها",
            "api.admin_create": "إنشاء مفتاح API (رمز المسؤول مطلوب)",
            "api.admin_list": "قائمة المفاتيح (رمز المسؤول مطلوب)",
            "api.admin_delete": "إلغاء مفتاح API (رمز المسؤول مطلوب)",
            "footer.version": "TRL Bypass · v0.3.0",
            "footer.notice": "روابط مسموح بها فقط",
            "health.checking": "جاري فحص API…",
            "health.offline": "API غير متصل",
            "status.ok": "ناجح",
            "status.failed": "فشل",
            "status.planned": "مخطط",
            "status.implemented": "مفعّل",
            "status.unavailable": "غير متاح",
            "category.key_systems": "أنظمة المفاتيح",
            "category.ad_link": "روابط الإعلانات",
            "category.paste_services": "خدمات اللصق",
            "category.generic": "عام",
            "message.enter_url": "الرجاء إدخال رابط.",
            "message.enter_urls": "الرجاء إدخال رابط واحد على الأقل.",
            "message.enter_key": "مفتاح API مطلوب للوضع المتعدد.",
            "message.network_error": "خطأ في الشبكة",
            "lang.other": "English",
            "lang.code": "ar",
            "lang.dir": "rtl"
        }
    };

    const STORAGE_KEY = "trl-lang";
    let currentLang = "en";

    function detect() {
        try {
            const saved = localStorage.getItem(STORAGE_KEY);
            if (saved && translations[saved]) return saved;
        } catch { /* ignore */ }
        return "en";
    }

    function t(key, lang) {
        const l = lang || currentLang;
        return translations[l]?.[key] ?? key;
    }

    function apply(lang) {
        if (!translations[lang]) lang = "en";
        currentLang = lang;

        const dir = translations[lang]["lang.dir"];
        const docEl = document.documentElement;
        docEl.setAttribute("lang", lang);
        docEl.setAttribute("dir", dir);

        document.querySelectorAll("[data-i18n]").forEach((el) => {
            const key = el.dataset.i18n;
            const val = translations[lang]?.[key];
            if (val !== undefined) el.textContent = val;
        });

        document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
            const key = el.dataset.i18nPlaceholder;
            const val = translations[lang]?.[key];
            if (val !== undefined) el.placeholder = val;
        });

        const langLabel = document.getElementById("langLabel");
        if (langLabel) langLabel.textContent = translations[lang]["lang.other"];

        try { localStorage.setItem(STORAGE_KEY, lang); } catch { /* ignore */ }

        window.dispatchEvent(new CustomEvent("trl:lang-changed", { detail: { lang } }));
    }

    function toggle() {
        apply(currentLang === "en" ? "ar" : "en");
    }

    function current() { return currentLang; }

    document.addEventListener("DOMContentLoaded", () => {
        apply(detect());
    });

    return { translations, t, apply, toggle, current };
})();
