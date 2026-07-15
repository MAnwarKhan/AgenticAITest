# Simple Agentic AI Assistant

This is a very small, browser-based Agentic AI demonstration built with
Python and Streamlit.

## What it demonstrates

The application follows a basic agent loop:

1. Receive the user's goal.
2. Decide which tool is appropriate.
3. Run the selected tool.
4. Explain the decision.
5. Return the result.
6. Keep a short activity history during the user's session.

Included tools:

- Calculator
- Action-plan generator
- Text summarizer
- Date/time tool
- Help tool

## Important limitation

This first version does **not** use a Large Language Model or a paid API.
Its routing logic is rule-based so students can run it free of charge and
understand the agent architecture. Later, the routing component can be
replaced with an LLM.

## Files

- `app.py` — Streamlit application
- `requirements.txt` — Python dependency list

## Browser-only deployment

### 1. Create a GitHub repository

Create a new repository, such as:

`simple-agentic-ai-app`

### 2. Upload the files

Using GitHub in your browser, upload:

- `app.py`
- `requirements.txt`

### 3. Deploy on Streamlit Community Cloud

1. Sign in to Streamlit Community Cloud.
2. Connect your GitHub account.
3. Select the repository.
4. Select `app.py` as the entrypoint.
5. Click **Deploy**.

The app will receive a public `streamlit.app` web address.

## Suggested tests

Enter these requests one at a time:

- `Calculate 1250 * 18`
- `Create a plan to organize an AI webinar`
- `What time is it?`
- `Summarize: Agentic AI systems can examine a goal, decide what action to take, select an appropriate tool, evaluate the result, and continue until the task is completed. This differs from a basic chatbot that only produces a response.`

## Learning extension

After students understand this version, they can add:

- A translation tool
- A budget-planning tool
- A meeting-agenda tool
- An LLM-based decision maker
- External APIs
- Multiple cooperating agents
