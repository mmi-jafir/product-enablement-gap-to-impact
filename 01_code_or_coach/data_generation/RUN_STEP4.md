# Step 4 guide: writing the conversations on your computer

This is the one step that runs on your own computer, because it needs your Anthropic API key. It takes about 20 minutes of your time, plus waiting.

**Cost:** the 10-ticket test costs about $0.15. The full run of 1,000 tickets costs roughly $5–8 through the Batch API (half price). Prices checked on 9 Dec 2026 for Claude Sonnet 5.5; the script prints the actual cost after each run.

---

## Part A: one-time setup (about 15 minutes)

**1. Install Python**
- Go to https://www.python.org/downloads/ and download the latest Python 3 for Windows.
- Run the installer. **Tick "Add python.exe to PATH"** at the bottom of the first screen, then click *Install Now*.

**2. Unzip the project**
- Unzip `product-enablement-gap-to-impact.zip` into your Documents folder, so you have a folder `Documents\product-enablement-gap-to-impact`.

**3. Open a command window in that folder**
- Open the folder in File Explorer.
- Click into the address bar at the top, type `cmd` and press Enter. A black window opens, already inside the folder.

**4. Install the packages the scripts need** (type this and press Enter):
```
py -m pip install -r requirements.txt
```

**5. Get an API key**
- Sign in to the Claude Console at https://platform.claude.com (if that doesn't open, use https://console.anthropic.com).
- Under *Billing*, add a small amount of credit; about $10 is plenty.
- Under *Limits*, set a monthly spend limit, for example $20. This caps any surprise.
- Under *API keys*, create a key and copy it. It starts with `sk-ant-`.

**6. Save the key in a `.env` file** (type each line and press Enter):
```
copy .env.example .env
notepad .env
```
- In Notepad, paste your key directly after `ANTHROPIC_API_KEY=` (no spaces), save and close.

> 🔒 Never paste the key into a chat, an email or a README. The `.env` file stays on your computer. When you upload the project to GitHub later, **don't include `.env`** (web uploads don't skip it automatically).

---

## Part B: the test run (about 2 minutes)

```
py 01_code_or_coach\data_generation\04_write_tickets.py --test
```

It writes 10 tickets that cover the hardest cases and saves them in a readable file:

`01_code_or_coach\data_generation\work\test_conversations.md`

**➡️ Upload that file in the chat.** I'll review the 10 conversations for realism and fix the prompts if needed before you spend money on the full run.

---

## Part C: the full run (after the review)

```
py 01_code_or_coach\data_generation\04_write_tickets.py
```

- It sends all tickets as one batch, then checks progress every minute. Batches usually finish within an hour; the limit is 24 hours.
- You can close the window at any time. Running the same command again picks up where it stopped.
- Answers that fail a check (wrong language, wrong message order, etc.) are retried automatically, up to three rounds.

When it says *All tickets are written*:

**➡️ Upload `01_code_or_coach\data_generation\work\conversations.jsonl` in the chat.**

---

## If something goes wrong

| Message | What to do |
|---|---|
| `'py' is not recognized` | Python isn't on PATH. Re-run the installer, choose *Modify*, and tick *Add Python to environment variables* |
| `No API key found` | Check that the file is called `.env` (not `.env.txt`) and the key follows `ANTHROPIC_API_KEY=` directly |
| `authentication_error` | The key was copied incompletely. Create a new one and paste it again |
| `credit balance is too low` | Add credit in the Console under *Billing* |
| Anything else | Copy the last lines of the black window into the chat (they never contain your key) |
