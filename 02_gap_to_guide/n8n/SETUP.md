# Setting up the workflow in n8n Cloud

About 30 minutes. Do these steps in order. If anything looks different from this guide, or a node shows an error, copy the error message into the chat.

**Before you start:** the repo must be on GitHub, with all files from Module 1 and Module 2 uploaded (the workflow reads them from there).

## 1. Create the Anthropic API key (5 minutes)

1. Go to **console.anthropic.com** and sign in.
2. Set a **monthly spending limit** first (under billing or limits), for example $10. Your plan says to do this before any automated run.
3. Open **API keys** and create a new key. Name it `n8n gap to guide`.
4. Copy the key and keep the browser tab open. You can't see it again later.

## 2. Create the GitHub token (5 minutes)

The token lets n8n read and write **only this one repo**.

1. On **github.com**, click your profile picture, then **Settings**.
2. At the bottom of the left menu: **Developer settings**, then **Personal access tokens**, then **Fine-grained tokens**.
3. Click **Generate new token**.
   - Name: `n8n gap to guide`
   - Expiration: 90 days
   - Repository access: **Only select repositories**, then choose `product-enablement-gap-to-impact`
   - Permissions: under **Repository permissions**, set **Contents** to **Read and write**. Leave everything else as it is.
4. Click **Generate token** and copy it.

## 3. Import the workflow (2 minutes)

1. In n8n Cloud (your **personal** account), create a new workflow.
2. Open the menu (the three dots, top right) and choose **Import from File**.
3. Select [`02_gap_to_guide/n8n/gap_to_guide_agent.json`](gap_to_guide_agent.json).

You now see the workflow with coloured notes explaining each part.

## 4. Connect the two keys (10 minutes)

**Anthropic:**
1. Open the node **Claude Sonnet** (below the Writing agent).
2. Under **Credential**, choose **Create new credential**, paste the Anthropic key, and save it with the name `Anthropic`.
3. Open each of the five nodes whose name starts with **Claude:** (plan, claim check, revise, German, German check). Under **Credential for Anthropic**, select `Anthropic`.

**GitHub:**
1. Open the node **List folders**.
2. Under **Credential for GitHub API**, choose **Create new credential**. Paste the token as the **Access Token**, enter your GitHub user name as **User**, and leave **GitHub Server** as `https://api.github.com`. Save it with the name `GitHub (this repo only)`.
3. In the nodes **Read files**, **Get current version** and **Save to GitHub**, select the same credential.

When every node is set, no node shows a red warning triangle.

## 5. Edit the Settings node (1 minute)

Open **Settings** and replace `YOUR_GITHUB_USERNAME` with your GitHub user name. Leave everything else for the first test:
- `test_mode: true`: results go to `02_gap_to_guide/test_runs/` only.
- `force_brief: 'EB-3'`: runs EB-3 again, so you can compare with the chat result.

## 6. First test run (10 minutes)

1. Click **Execute workflow**. Nodes turn green one after another. The agent step takes a minute or two.
2. The run stops at **Approval form** and waits. That is expected.
3. Open the node **Prepare approval form**, look at its output, and click the **approval_link**. The form opens.
4. Read the summary at the top. Answer the open question by replacing the `[NEEDS INPUT: ...]` marker in **both** texts. Choose **Approve**, enter roughly how many minutes the review took, and submit.
5. Back in n8n, the remaining nodes run. On GitHub you'll find a new folder in `02_gap_to_guide/test_runs/` with the final texts, the run log and the decision row.

Tell me in the chat how it went, and paste any error message.

## 7. Switch to real use (after a good test)

In **Settings**, set `test_mode: false` and `force_brief: ''`. Then **activate** the workflow (the toggle at the top). From then on it runs on the 1st of every third month at 8:00. It picks up any brief in `02_gap_to_guide/briefs/` with `status: ready` that isn't in the decision log yet.

**Optional:** to get the approval link by email, connect Gmail in the node **Email me the approval link**, enter your address, and turn the node on (it is off by default).

## What a run costs

One brief uses roughly 150,000 to 250,000 tokens. Most of that is the claim checks, which read all sources so they can verify every claim. Check the exact cost in the Anthropic console after the first run; the spending limit from step 1 protects you either way.
