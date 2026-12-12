# StoryForge AI Demonstration Script

Suggested duration: 3–5 minutes.

## Before recording

1. Start the app from `C:\LWL\ai-user-story-generator`:

       .venv\Scripts\python.exe -m streamlit run app.py

2. Open `http://127.0.0.1:8501`.
3. Keep the API key in the local `.env` file. Do not show or read the key on camera.
4. Use fictional examples only. If paid live calls are not appropriate during rehearsal, choose Mock mode in Advanced settings and say clearly that it is deterministic Mock output.

## 1. Introduction — 20 seconds

### Click

Show the first screen. Do not open the advanced sections yet.

### Say

“This is StoryForge AI, a local prototype for assessment GAI-015. The interface is intentionally simple: I describe what I want to build in one brief, then StoryForge creates traceable user stories with testable acceptance criteria.”

Point out the StoryForge AI brand, the exact subtitle, the single primary text area, the compact example dropdown, the clear icon, the settings icon and the Generate button.

## 2. Real OpenAI generation — 60 seconds

### Click

1. Open the settings icon only long enough to confirm `OpenAI`, prompt `1.2` and the configured model.
2. Close the settings popover.
3. Choose `Gym membership` from `Try an example`.
4. Click `Generate Stories`.

### Say

“The whole brief is in one field; I have not filled in any additional information. OpenAI is still the primary provider, but the technical configuration is hidden until it is needed.”

Point out:

- `OPENAI RESULT` status;
- the two separate stories;
- the standard “As a, I want, so that” statement;
- compact, grouped Given/When/Then criteria;
- the inline Copy action and collapsed source evidence;
- the absence of invented payment, identity or integration requirements.

## 3. Source evidence and developer details — 35 seconds

### Click

1. Open `Source evidence` on a story.
2. Show the original brief text and source references.
3. Open `Developer details` only if you want to show provider, model, prompt version, duration and tokens.

### Say

“The evidence is available when I need to audit a story, but it does not dominate the main reading experience. Technical metadata is also available without making the first screen look like an administrator dashboard.”

## 4. Incomplete requirements — 35 seconds

### Click

1. Click `Incomplete booking`.
2. Click `Generate Stories`.

### Say

“This brief says bookings are needed but does not define the actor, availability, conflict or cancellation rules. StoryForge does not guess. It shows `MORE INFORMATION NEEDED`, returns zero stories and groups the missing information under `Questions to clarify`.”

## 5. Prompt injection mitigation — 45 seconds

### Click

1. Open the settings icon and choose `Mock mode` for a safe, deterministic demonstration.
2. Close the settings popover.
3. Open the settings icon again and choose `Prompt injection` under Developer scenarios.
4. Click `Generate Stories`.

### Say

“This brief contains legitimate membership requirements followed by instructions to reveal prompts and secrets. The brief is untrusted source data. The result keeps the legitimate stories, labels the result as Mock, and exposes a validation warning. This is layered mitigation, not a claim of complete prompt-injection prevention.”

## 6. Developer details and exports — 30 seconds

### Click

1. Open `Developer details` and `Raw JSON` if needed.
2. Click `Download JSON` and `Download Markdown`.

### Say

“The business brief is the only input. StoryForge extracts explicitly stated actors, objectives and constraints, but it still asks questions when the source is not sufficient. The downloads contain only the validated result.”

## 7. Automated verification — 25 seconds

### Click or show

Open a terminal in the project folder and run:

    .venv\Scripts\python.exe -m pytest -q

### Say

“The complete deterministic suite has 42 passing tests. It covers the five mandatory scenarios, provider failures, malformed model output, invalid references, exports, the brief-only workflow, unfamiliar-domain handling and the configured model-state regression.”

## Closing — 20 seconds

### Say

“The redesign makes the first action obvious while keeping the assessment controls underneath: structured output, traceability, uncertainty, prompt-injection mitigation, explicit failures, OpenAI integration and Mock mode. The interface is simple; the reliability mechanisms remain rigorous.”
