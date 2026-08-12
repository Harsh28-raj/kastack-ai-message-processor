# KaStack AI Message Processing System

## Live Demo

- **App:** [https://kastack-message-ai-harsh.streamlit.app/](https://kastack-message-ai-harsh.streamlit.app/)
- **Loom Video:** [_Placeholder — paste your Loom recording link here_]

---

## Overview

An end-to-end, privacy-first message processing pipeline that classifies 900+ messages into 6 categories, extracts structured tasks and events, and detects & masks sensitive information — all running **100% locally** without any external LLM API calls.

The processing flow is:
1. **Load & Sort** — Messages are loaded from `dataset.csv` and sorted chronologically by timestamp.
2. **Classify** — Each message is classified into one of 6 categories using rule-based pattern matching.
3. **Extract** — Messages classified as `action_required` or `meeting_event` have structured task/event metadata extracted.
4. **Detect & Mask** — Sensitive data (OTPs, passwords, card numbers) is detected and masked before being written to any output.

---

## Approach

### 1. Message Classification

The classifier uses a **multi-tier rule-based regex pattern engine** implemented in `nlp_engine.py` (`LocalNLPEngine.classify_message`). It evaluates messages against ordered pattern dictionaries for each category, with the following priority hierarchy:

1. **`sensitive_information`** (checked first) — Triggered when `detect_and_mask_sensitivity()` finds OTP/PIN keywords, financial terms (card/account/bank/cvv/credit/debit), or credential keywords (password/passcode/secret/token). Confidence: **0.98**.
2. **`meeting_event`** — Matches scheduling keywords (meeting, zoom, teams, calendar, conference) and time indicators (today at, tomorrow at, AM/PM). Confidence: **0.89**.
3. **`action_required`** — Matches imperative/request verbs (please, submit, review, complete, verify, fix) and urgency markers (due by, deadline, ASAP). Confidence: **0.91**.
4. **`promotional`** — Matches marketing language (discount, sale, free, offer, coupon, buy now, click here, unsubscribe). Confidence: **0.88**.
5. **`personal_information`** — Matches personal disclosure keywords (my address, my phone, personal email, home address, date of birth). Confidence: **0.85**.
6. **`general_information`** (fallback) — If no patterns match. Confidence: **0.75**.

**Confidence scores** are static values assigned per category tier, reflecting the estimated precision of each pattern group. **Reason strings** are pre-defined human-readable explanations for each category match.

### 2. Task & Event Extraction

Implemented in `LocalNLPEngine.extract_task_or_event()`. Only messages classified as `action_required` (→ type `task`) or `meeting_event` (→ type `event`) are processed.

Extraction logic:
- **Title:** First 50 characters of the message text (truncated with `...` if longer).
- **Description:** Full message text.
- **Deadline:** Regex extraction of `YYYY-MM-DD` format dates (pattern: `20\d{2}-\d{2}-\d{2}`). If no match → `null`.
- **Time:** Regex extraction of time patterns like `10:00 AM`, `3 PM` (pattern: `\d{1,2}(?::\d{2})?\s*(?:AM|PM)`). If no match → `null`.
- **Person:** Uses the `Sender` field from the CSV row. If empty → `null`.
- **Priority:** Default `medium`. Upgraded to `high` if message contains urgency keywords (urgent, ASAP, high priority, critical, immediately).

**Strict anti-hallucination policy:** Missing dates, times, and deadlines are stored as `null` — never guessed or inferred from ambiguous text.

### 3. Sensitive Information Detection & Masking

Implemented in `LocalNLPEngine.detect_and_mask_sensitivity()`. Three categories are detected:

| Category | Detection Trigger | Masking Applied | Risk | Recommended Action |
|---|---|---|---|---|
| **OTP / PIN** | Keywords: `otp`, `one time password`, `pin`, `verification code` | All 4-8 digit numbers (incl. hyphenated like `482193-50`) → `******` | High | `do_not_store` |
| **Financial Details** | Keywords: `card`, `account`, `bank`, `cvv`, `credit`, `debit` | Space/hyphen-separated card numbers → `[MASKED_CARD]`; CVV values → `cvv: ***` | Critical | `do_not_store` |
| **Credentials / Tokens** | Keywords: `password`, `passcode`, `secret`, `api_key`, `token` | Value after keyword → `[REDACTED]` | Critical | `do_not_send_to_external_service` |

Detection uses a priority-based `if/elif` chain, meaning a message is only classified under one sensitivity type (the first match wins).

---

## Project Structure

```
kastack-ai-message-processor/
├── app.py                            # Streamlit dashboard (premium SaaS UI)
├── nlp_engine.py                     # Core local NLP classifier, extractor & masker
├── process_dataset.py                # CLI script to process CSV → JSON outputs
├── requirements.txt                  # Python dependencies
├── .gitignore                        # Excludes dataset.csv from repo
├── README.md                         # This file
├── data/
│   ├── dataset.csv                   # ⛔ Raw dataset (NOT in repo, .gitignored)
│   └── mandatory_ids.json            # List of 15 mandatory message IDs
└── outputs/
    ├── classification_results.json   # All 900 messages classified
    ├── tasks_and_events.json         # Extracted tasks & events
    └── sensitive_information.json    # Detected sensitive records with masked text
```

---

## How to Run Locally

### Prerequisites
- Python 3.9+

### Installation
```bash
git clone https://github.com/Harsh28-raj/kastack-ai-message-processor.git
cd kastack-ai-message-processor
pip install -r requirements.txt
```

### Process the Dataset (Optional — outputs are pre-generated)
Place `dataset.csv` inside `data/` and run:
```bash
python process_dataset.py
```

### Launch the Dashboard
```bash
streamlit run app.py
```

---

## Output Files

All outputs are in the `outputs/` directory as JSON arrays:

| File | Description | Schema per entry |
|---|---|---|
| `classification_results.json` | Classification result for every message | `{ message_id, category, confidence, reason }` |
| `tasks_and_events.json` | Extracted tasks and events | `{ item_id, type, title, description, deadline, time, person, priority, source_message_id }` |
| `sensitive_information.json` | Detected sensitive entries with masked text | `{ message_id, sensitivity_type, risk, masked_text, recommended_action }` |

---

## Assumptions & Limitations

- **Regex-based classification** relies on keyword matching with a fixed priority order. A message containing both meeting keywords and action verbs is classified by whichever tier is checked first (meeting_event before action_required), not multi-labeled.
- **Confidence scores are static** per category, not dynamically computed from feature weights. They represent the estimated reliability of each pattern group, not per-message confidence.
- **Date extraction only catches `YYYY-MM-DD`** formatted dates. Relative time references like "next Tuesday" or "later this week" are stored as `null` to comply with the no-hallucination policy.
- **Financial masking** targets the common `4111 1111 1111 1111` space-separated pattern and continuous digit runs. Unusual card formats may not be caught.
- **Single sensitivity type per message** — the `if/elif` chain means only the first matching sensitivity category is reported. A message with both an OTP and a card number would only flag the OTP.
- **`spacy` and `scikit-learn`** are listed in `requirements.txt` for potential future use but are not actively invoked in the current rule-based pipeline.

---

## AI Tool Usage Declaration

AI-assisted development tools were used during this project in the following areas:

- **Antigravity (AI IDE Agent):** Used for scaffolding initial project structure, generating boilerplate Streamlit UI code, writing custom CSS for the dark SaaS dashboard theme, iterating on regex patterns for OTP/card masking fixes, and assembling this README documentation.
- **Core NLP Architecture:** The classification priority hierarchy, regex pattern definitions, sensitivity detection logic, and task extraction rules were designed and verified by the candidate. AI tools assisted with code generation and debugging, but the classification design decisions (category ordering, confidence tiers, masking strategies) were candidate-directed.
- **UI/Frontend:** The premium dark-themed Streamlit dashboard (glassmorphism cards, custom CSS, Plotly charts, HTML badge components) was generated with AI assistance and manually reviewed for correctness.

---

## Tech Stack

| Library | Purpose |
|---|---|
| `streamlit` | Interactive web dashboard |
| `pandas` | CSV loading, DataFrame manipulation |
| `plotly` | Interactive charts (donut/pie chart for category distribution) |
| `re` (stdlib) | Regex-based pattern matching for classification, extraction & masking |
| `json` (stdlib) | JSON serialization of output files |
| `scikit-learn` | Listed for potential ML model use (not actively used in current pipeline) |
| `spacy` | Listed for potential NER use (not actively used in current pipeline) |
| `dateparser` | Listed for potential date parsing (not actively used in current pipeline) |
