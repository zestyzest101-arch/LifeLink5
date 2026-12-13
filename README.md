# LifeLink — Generative AI update

LifeLink is a Streamlit community-welfare prototype. This version replaces the old keyword/rule-matching assistant with a **real pretrained instruction-following language model** accessed through Hugging Face Inference Providers.

## What the AI is (and is not)

- It generates new responses with a pretrained open language model and uses recent chat turns for follow-up context.
- It receives a LifeLink-specific system prompt and read-only context from the database.
- It only describes NGOs as verified when their database record says `Verified`.
- It includes suggested questions in the AI page.
- It is **not a model trained from scratch** and does not run locally inside Streamlit. Model inference is provided by Hugging Face and its inference partners.
- Provider availability, free allowances, rate limits and prices can change. Do not assume unlimited free use or enable paid billing just to test. Ask a parent/guardian before entering payment details.

## Deploy on Streamlit Community Cloud

This ZIP is arranged for a repository-root deployment. Set Streamlit Community Cloud's Main file path to `app.py`.

1. Upload/commit the contents of this ZIP into the root of your GitHub repository, preserving the `database/`, `services/`, `tests/`, and `.streamlit/` folders. Do not delete your existing database or saved user data.
2. In Streamlit Community Cloud, open the app's **Settings → Secrets**.
3. Add a Hugging Face user access token with permission to call Inference Providers:

```toml
HF_TOKEN = "hf_your_token_here"
LIFELINK_AI_MODEL = "Qwen/Qwen2.5-7B-Instruct"
```

4. Save and let Streamlit restart. Keep the token in Streamlit Secrets only. Never commit it to GitHub or paste it into chat/screenshots.
5. Open **LifeLink AI** and try one of the suggested questions.

Create/manage a Hugging Face token at https://huggingface.co/settings/tokens. Follow Hugging Face's current instructions and check model/provider availability before use. The default model can be changed with `LIFELINK_AI_MODEL` if it is unavailable.

## Suggested questions included

- What is LifeLink and how can it help me?
- I need food assistance. What should I do?
- How can I find books or free tutoring?
- What healthcare support does LifeLink provide?
- How do I become a volunteer?
- Show me verified NGOs in Chennai.
- How do I submit and track an assistance request?
- What information should I include in a request?
- Can you explain LifeLink in Tamil?
- How can an NGO join LifeLink?
- What should I do if I need urgent medical help?
- How do I report incorrect information?

## Local setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

Set `HF_TOKEN` as an environment variable or use Streamlit Secrets. Do not put credentials in source code.

## Important prototype limitations

- SQLite is suitable for a prototype; hosted ephemeral storage may not persist reliably across restarts/redeployments. Use a managed database before real community deployment.
- The current app does not include GPS or live maps.
- The AI does not submit assistance requests for users; it only explains the app and reads limited directory/event context.
- Do not enter real sensitive personal, identity, password or medical information in this prototype.
- Healthcare guidance is informational only, not diagnosis or emergency response.


## Existing database safety
This ZIP intentionally does not contain `lifelink.db`, so it cannot overwrite an existing database. Before replacing files, make a private backup of any existing database. Do not commit a database containing personal information to a public GitHub repository. The app creates a fresh local database if none exists; hosted local storage may not be persistent.
