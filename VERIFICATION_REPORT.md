# Phase 1: Repository Verification Report
**Date:** 2026-06-11
**Objective:** Perform a rigorous, deep-dive verification of the current repository state, examining Routes, Views, Models, Templates, Gemini integration, and Database mechanisms. 

---

## 1. Routes (URLs)
*   **Verification Conducted:** Mapped every path in `core/urls.py` against `core/views.py`. Verified namespace alignment.
*   **Status:** **Working**
*   **Notes:** All URLs map properly to their corresponding views. Protected routes appropriately use the `@login_required` decorator. No dead or duplicate routes exist.

## 2. Views
*   **Verification Conducted:** Inspected query logic, context passing, form validation, and session management in `views.py`.
*   **Status:** **Working**
*   **Notes:** 
    *   Querysets appropriately use `order_by` and `filter`.
    *   `submit_challenge` correctly bridges the user submission to the AI calibration function.
    *   `submit_thesis` correctly intercepts `request.FILES.get('report_file')`.
    *   Authentication views (signup, login, logout) leverage Django's stable built-in forms successfully.

## 3. Templates
*   **Verification Conducted:** Checked HTML structure, context variable rendering, and form encoding.
*   **Status:** **Working**
*   **Notes:** 
    *   `thesis_submit.html` properly sets `enctype="multipart/form-data"` (a common failure point for file uploads).
    *   `base.html` context-aware navigation (`request.resolver_match.url_name`) works correctly.
    *   The CSRF token `{% csrf_token %}` is present in all POST forms.

## 4. Models (Django ORM & Logic)
*   **Verification Conducted:** Inspected the `save()` overrides across all models.
*   **Status:** **Broken / Severely Flawed**
*   **Notes:** 
    *   **CRITICAL BUG in `NewsArticle.save()`:** When saving a new `NewsArticle`, the synchronous `generate_news_impact()` function is executed **twice** (once before `super().save()` for `cause_effect`, and once after for `affected_stocks`). This doubles the external API delay, virtually guaranteeing a timeout on Vercel.
    *   Other models (`Stock`, `Challenge`, `DictionaryTerm`) fire synchronous HTTP requests to Gemini during the DB transaction. While technically executing, this is an anti-pattern that blocks the main thread and will break under production concurrency.

## 5. Gemini Integration (`ai_helpers.py`)
*   **Verification Conducted:** Reviewed prompt structure and JSON parsing logic.
*   **Status:** **Partially Working**
*   **Notes:** 
    *   The `generate_json_from_gemini` function attempts to clean Markdown (````json ... ````) via string stripping and then uses `json.loads()`.
    *   *Flaw:* It does not utilize strict JSON Schema enforcement (`response_mime_type="application/json"`), making it susceptible to JSON parsing errors (`ValueError`) if the LLM hallucinates conversational filler around the JSON block. It does have hardcoded fallbacks, which prevent the app from crashing, but silently fail the AI feature.

## 6. Database Models (Storage/Media Handling)
*   **Verification Conducted:** Checked `settings.py` storage configuration and `urls.py` media routing.
*   **Status:** **Broken (Local Environment)**
*   **Notes:** 
    *   `ThesisReport` stores files via `FileField(upload_to='reports/')`.
    *   If `CLOUDINARY_URL` is set, it uses Cloudinary (Working). 
    *   **BUG:** If running locally (no Cloudinary URL), it falls back to local `media/` directories. However, `yc_platform/urls.py` **lacks** the `static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)` routing. Therefore, any PDF uploaded in a local development environment will return a **404 Not Found** when the student clicks "Download PDF Report" in the dashboard.

---

### Verification Summary
Do not assume this codebase is production-ready. While the UI and Views are robust, the **Model save hooks** and **Local Media Routing** are fundamentally broken and must be addressed immediately before proceeding with Phase 2 implementations.
