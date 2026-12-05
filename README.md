# CodeBuddy – Explainable Coding Assistant

## 1. Project Overview

CodeBuddy is a web-based programming mentor designed to help students develop independent problem-solving skills.

The system provides an interactive environment where students can read programming problems, write and test their code, receive progressive hints, and understand the reasoning behind the assistant's feedback.

Instead of immediately providing complete solutions, CodeBuddy guides students step by step toward solving problems independently.

## 2. Main Features

- **Interactive Workspace:** Displays programming problems, a code editor, and execution results.
- **Progressive Hints:** Provides hints one at a time, following a four-level hint ladder.
- **Code Execution:** Runs Python code against predefined test cases and displays the results.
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

The current running prototype uses predefined backend logic, a team-written problem bank, and a hint ladder.

It does not call an external LLM API in the current application build.

**API Key:** No API key is required to run the current prototype.

Note: `main.py` contains a separate Anthropic API integration prototype. It is not connected to the current frontend workflow.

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

- The current problem bank contains only one programming problem: Maximum of a List.
- Actual code execution and test-case evaluation are supported for Python only. C++ and Java are available for code review but cannot be executed.
- Complexity analysis provides estimates based on code patterns and does not measure actual execution performance.
- User sessions and progress data are stored in memory and are not permanently saved.
- The current application uses predefined backend responses rather than a live LLM-powered coaching system.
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

Session information, including attempts, hints, and feedback, is maintained in memory during the running application and is not permanently stored.
