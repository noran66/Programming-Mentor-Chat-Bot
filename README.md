# CodeBuddy – Explainable Coding Assistant

## 1. Project Overview

CodeBuddy is a web-based programming mentor designed to help students develop independent problem-solving skills.

The system provides an interactive environment where students can read programming problems, write and test their code, receive progressive hints, and understand the reasoning behind the assistant's feedback.

Instead of immediately providing complete solutions, CodeBuddy guides students step by step toward solving problems independently.

## 2. Main Features

- **Interactive Workspace:** Displays programming problems, a code editor, and execution results.
- **Progressive Hints:** Provides hints one at a time, following a four-level hint ladder.
- **Problem Bank:** 30 problems from Easy to Hard (loops, strings, hash maps, stacks, sorting, sliding window, dynamic programming, two pointers). Choose one or press "Next problem".
- **Code Execution:** Runs Python code against predefined test cases (hard problems include large inputs, so brute-force code times out).
- **Code Review:** Identifies potential issues in submitted code and provides evidence.
- **Problem Analysis:** Explains problem statements, constraints, and edge cases.
- **Complexity Estimation:** Provides estimated time and space complexity based on code patterns.
- **Progress Tracking:** Tracks attempts, test results, and hints used during the current session.
- **Accessibility Settings:** Supports keyboard navigation, dark mode, high contrast, and adjustable text size.

## 3. HAI Principle – Explainability

Explainability is the main Human-AI Interaction principle implemented in CodeBuddy.

Every assistant response provides:

- **Message:** The actual hint, explanation, or feedback.
- **Reason:** Why the assistant provided this response.
- **Evidence:** The information used to generate the response, such as code lines, test results, or problem constraints.
- **Confidence:** A confidence label indicating the reliability of the response:
  - Confirmed
  - Possible issue
  - Not sure

Users can select "Why this?" to understand the reasoning and evidence behind each response.

The system also provides progressive hints and requires user confirmation before revealing the complete solution.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend logic and code execution |
| FastAPI | Backend API |
| HTML | Frontend structure |
| CSS | Interface styling and accessibility themes |
| JavaScript | Frontend interactions and API communication |
| Pydantic | API request validation |
| Subprocess | Python code execution |

## 5. Models and External Services

CodeBuddy is a **hybrid** system:

| Done by the AI model (`llm.py`) | Always done by fixed rules (`app.py`) |
|---|---|
| Writing hints (level 1-4), reviews, problem analysis, concept and simpler explanations | Running your code against the tests (real execution, 3-second limit) |
| Pointing to the likely cause after a failed test | Hint ladder level, the "are you sure?" gate before the full solution |
| Answering free-text questions (English, Arabic, Egyptian Arabic) | Safety filter, progress tracking, confidence caps |

Every AI answer is checked before it is shown: replies that contain code or copy lines of the reference solution are dropped, and a review without a test run can never be labelled "Confirmed". If the AI is off, the key is missing or the provider fails, CodeBuddy automatically falls back to the original rule-based answers, so the app always works.

The AI is reached through any OpenAI-compatible endpoint. Default: **AgentRouter** (`https://agentrouter.org/v1`).

**Setup**

1. Create a key at https://agentrouter.org/console/token
2. Copy `.env.example` to `.env` and put your key and model name in it (or set the environment variables `AGENTROUTER_API_KEY`, `LLM_MODEL`, `LLM_BASE_URL`).
3. Start the app. Open `http://127.0.0.1:8000/api/status` to check `llm_enabled` and `last_error`. Each chat message shows **(AI)** or **(rules)**.

**Known issue with AgentRouter:** it only accepts requests from some approved clients and may answer `401 unauthorized client detected` to normal API calls (you will then see this in `last_error` and the app keeps working in rule mode). Ask AgentRouter support (their Discord / email) how to use your key from your own app, or set `LLM_BASE_URL` and `LLM_API_KEY` to another OpenAI-compatible provider. Do not hard-code your key in the source.

## 6. Installation

### Prerequisites

- Python installed on your system.
- Git installed on your system.

### Clone the Repository

```bash
git clone https://github.com/noran66/Programming-Mentor-Chat-Bot.git
cd Programming-Mentor-Chat-Bot
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

## 7. How to Run

Start the FastAPI application using:

```bash
uvicorn app:app --reload
```

Open your browser and navigate to:

```text
http://127.0.0.1:8000
```

The application will display the CodeBuddy landing page.

## 8. System Limitations

- The problem bank has 30 problems (10 Easy, 11 Medium, 9 Hard) defined in `problems.py`; adding a problem means adding one `Q(...)` entry.
- Actual code execution and test-case evaluation are supported for Python only. C++ and Java are available for code review but cannot be executed.
- Complexity analysis provides estimates based on code patterns and does not measure actual execution performance.
- User sessions and progress data are stored in memory and are not permanently saved.
- AI answers need an API key and internet; they can still be wrong, which is why every answer shows its reason, evidence and confidence. Without a key the app uses rule-based answers.
- The code execution feature has a 3-second execution time limit.

## 9. Project Structure

```text
Programming-Mentor-Chat-Bot/
│
├── app.py
│   └── Main FastAPI backend used by the application.
│
├── main.py
│   └── Separate Anthropic API integration prototype.
│
├── static/
│   └── index.html
│       └── Frontend interface and JavaScript logic.
│
├── problems.py
│   └── Problem bank: statements, tests, 4-level hints, reference solutions, common-bug detectors.
│
├── llm.py
│   └── AI client (OpenAI-compatible, AgentRouter by default) and the mentor system prompt.
│
├── test_llm.py
│   └── Tests of the AI layer with a fake server (no key needed).
│
├── test_bank.py
│   └── Sanity checks for every problem (python test_bank.py).
│
├── make_script.py
│   └── Rebuilds the demonstration script from backend responses.
│
├── requirements.txt
│   └── Project dependencies.
│
└── README.md
    └── Project documentation.
```

## 10. Data and Privacy

The current prototype uses synthetic programming data and does not require users to provide personal information.

When AI mode is on, your code, test results and chat messages are sent to the AI provider to write the answer; do not enter personal data. Session information, including attempts, hints, and feedback, is maintained in memory during the running application and is not permanently stored.
