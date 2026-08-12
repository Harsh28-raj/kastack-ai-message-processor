# Local Message Classification, Task Extraction & Sensitive Data Detection Engine

Developed for **KaStack Labs AI Engineer Assignment**.

## 🚀 Overview
An end-to-end, privacy-first NLP pipeline designed to classify dataset messages, extract structured tasks/events, and detect/mask sensitive information (e.g., OTPs, passwords, financial records, government IDs).

### 🔑 Key Features
- **100% Local Execution**: Runs without external LLM API calls (no OpenAI/Anthropic raw data transmission).
- **Chronological Processing**: Messages sorted strictly by timestamp prior to inference.
- **Strict Anti-Hallucination**: Unclear deadlines, times, or persons are logged as `null` or `unresolved`.
- **Zero-Leak Privacy Masking**: Sensitive tokens masked (`******` / `[MASKED_CARD]`) in logs, UI, and outputs.

---

## 🛠️ How It Works

### 1. Message Classification
Uses a multi-tier local heuristic and regex pattern engine with confidence scoring across 6 mandatory categories:
- `action_required`: Imperative verbs, request keywords, task urgency.
- `meeting_event`: Scheduling terms, call platforms (Zoom, Teams, Meet), time slots.
- `personal_information`: Address/contact disclosure keywords.
- `general_information`: Status updates, announcements, regular text.
- `promotional`: Offers, coupons, marketing phrases.
- `sensitive_information`: Matches high-risk pattern detectors.

### 2. Task & Event Extraction
Extracts structured metadata (`title`, `description`, `deadline`, `time`, `person`, `priority`, `source_message_id`). Missing fields are explicitly set to `null` to avoid inventiveness.

### 3. Sensitive Information Masking & Risk Categorization
- **OTP / PIN**: Masked as `******` | Risk: **High** | Action: `do_not_store`
- **Passwords & Tokens**: Redacted | Risk: **Critical** | Action: `do_not_send_to_external_service`
- **Credit Card / Bank**: Masked as `[MASKED_CARD]` | Risk: **Critical** | Action: `do_not_store`
- **Government ID (PAN/Aadhaar/SSN)**: Masked | Risk: **Medium** | Action: `ask_for_confirmation`

---

## ⚙️ Project Setup & Execution

### Prerequisites
- Python 3.9 or higher

### Installation
```bash
git clone <your-repo-link>
cd kastack-ai-message-processor
pip install -r requirements.txt
```

### Run Processing Script
Place `dataset.csv` inside `data/` and run:

```bash
python process_dataset.py
```
Generated JSON outputs will be saved in `outputs/`.

### Run Streamlit Web Application
```bash
streamlit run app.py
```

### ⚠️ Assumptions & Limitations
- **Rule Precision**: Rule-based regex prioritizes high precision and deterministic performance over broad contextual inference.
- **Ambiguous Time Parsing**: Unformatted or relative time descriptions (e.g., "later this evening") are logged as `null` to maintain zero-hallucination compliance.
- **Data Security**: Raw input `dataset.csv` is excluded from the repository as mandated.

### 🤖 AI-Tool Usage Declaration
In accordance with submission requirements: AI development tools (Cursor / Claude Code) were used to assist in writing standard boilerplate code, Streamlit UI components, and documentation structuring. Core NLP architecture, classification logic, regex definitions, and privacy masking were designed and verified by the candidate.
