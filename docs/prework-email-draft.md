# DRAFT: pre-work email for students (Koundinya to review and send through the organisers)

**Subject:** Before 9 Dec, 14:00: 10-minute setup for the "AI Coding Agents" sessions

Hi everyone,

On 9 and 10 December (4 sessions) you will build, test, debug and release a small app with an **AI coding agent** as your teammate. Most of each session is hands-on in **Jupyter notebooks on Google Colab**, so you only need a browser and a Google account. Please do the setup below **before 9 Dec, 14:00**. It takes about 10 minutes.

**1. Get a free AI key (5 minutes, no payment)**
- Go to https://aistudio.google.com/apikey, sign in with your Google account, and click **Create API key**. Copy it somewhere private.
- Backup option: a free Groq key from https://console.groq.com/keys.
- Never share your key or post it anywhere. It is like a password.

**2. Smoke test (5 minutes)**
- Open this notebook in Colab: [LINK TO Lab1_Spec_Driven_Development.ipynb: to be filled in by Koundinya]
- Click the 🔑 key icon in the left sidebar, add a secret named `GEMINI_API_KEY` with your key as the value, and switch on **Notebook access**.
- Run the first two code cells (click each one, press Shift + Enter). You should see **Project ready** and then **Connected to Google AI Studio** in green.

If both lines appear, you are ready. If anything fails, reply to this email with a screenshot before 8 Dec, 20:00, or come 15 minutes early on 9 Dec.

**Optional:** if you'd rather work offline on your own laptop, install Python 3.10+, Git and Jupyter (`pip install notebook pytest`). You can also run a fully open-source model locally with Ollama (https://ollama.com, then `ollama pull qwen2.5-coder:7b`; needs about 8 GB of RAM).

See you on the 9th!
Koundinya

---
### Notes for Koundinya (not for students)
- **Before you send:** put the four notebooks (`labs/notebooks/*.ipynb`) in a Google Drive folder shared as "anyone with the link can view", and paste the Lab 1 link above. Students open them in Colab and save a copy (File → Save a copy in Drive).
- **Must-do before the session:** run Lab 2 once end to end with your own Gemini key. The notebooks were tested with a scripted model and a local mock server, not with a real key.
- Free-tier limits are per key, so 42 students with their own keys is fine. Pairs halve the usage. Groq's free tier gets stricter on 14 Dec 2026, after the school.
- The VS Code + Copilot setup from the earlier draft is no longer needed. Students who already have it can still use it alongside the notebooks.
