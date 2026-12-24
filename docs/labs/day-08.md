# Day 8 · Azure account, Azure OpenAI and document chunks

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 4 hours.

**Where this fits in the case** — Your tables say *when* Victoria's price jumped. The regulator's reports say *why*. Days 8 to 10 build an assistant that answers questions from those reports. Today you get a report into your lakehouse as small pieces of text (chunks), and turn each piece into a vector: a list of numbers that lets a computer find text by meaning, not by exact words.

All steps were checked in Azure (free account) and Databricks Free Edition on 23 and 24 December 2026.

## Goal
Open an Azure account with a budget alert, deploy two models in Azure OpenAI, store the key safely in Databricks, then turn the AER report on price spikes into a `doc_chunks` table and a `doc_vectors` table. By the end of the day you have **115 chunks and 115 vectors** for one report.

## Skills this proves
- **Azure** — a subscription, a budget, a resource group and an Azure OpenAI resource, all set up by you.
- **Azure OpenAI** — deploying an embedding model and a chat model, and calling one from Databricks.
- **Unstructured data** — PDF to text to chunks, stored as a Delta table, with tested code.
- **Embeddings** — a vector for every chunk, checked for count and size.
- **Secrets** — the API key lives in a Databricks secret scope, never in code or Git.

## Builds on what you know
- A **resource group** is a folder for cloud things. Delete the folder and everything in it goes.
- A **secret scope** works like a password manager for notebooks: the notebook asks for `key` by name and never shows it.
- **Chunking** is what you do when you take notes from a long report: a few paragraphs per card, so each card makes sense on its own.

## Before you start
- Days 1 to 7 done, and the Databricks CLI working (Day 6).
- A card and a phone for the Azure sign-up. See the box below.
- Cost today: **about $0**. Turning 115 chunks into vectors uses about 20,000 tokens, which costs less than one cent of your free credit.

> **Do I have to give a card? Will I be charged?**
> Azure asks for a card to check you're a real person. It may hold US$1 for a few days and then release it. The free account gives you **US$200 credit for 30 days** and has **spending protection**: you are not charged unless you choose **Upgrade** to pay-as-you-go yourself. When the credit or the 30 days run out, Azure turns your services off instead of charging you. A budget alert (step 2) only *emails* you; it doesn't stop spending. That's why you still delete things you no longer need.

## Steps

### 1. Open an Azure free account (45 min)

**Why.** Azure OpenAI runs only inside an Azure subscription.

1. Open `https://azure.microsoft.com/free` and click **Try Azure for free**.

   ![The Azure account page with the Pay as you go and Try Azure for free buttons](img/day-08/08-01-azure-free-page.jpg)

   Further down the page, the two account types are side by side. Pick **Azure free account**: US$200 credit and spending protection.

   ![Pay as you go next to the Azure free account with US$200 credit, spending protection and Try Azure for free](img/day-08/08-02-compare-accounts.jpg)

2. Sign in with a Microsoft account, or create one. Use a personal email, not a work or university one: those often can't create subscriptions.
3. Fill in your profile, then verify your phone with the code Azure sends.

   ![The profile step; name and email blacked out](img/day-08/08-03-profile-step.jpg)

   ![Phone verification complete; phone, email and code blacked out](img/day-08/08-04-verification-complete.jpg)

4. Tick the customer agreement, add your card and address, and finish. When Azure asks you to protect your account, set up multi-factor sign-in: Azure requires it for the portal.

   ![The agreement step](img/day-08/08-05-agreement.jpg)

   ![The protect-your-account step for multi-factor sign-in](img/day-08/08-07-protect-account.jpg)

**Check it worked:** `https://portal.azure.com` opens on the portal home page, and a message tells you how much credit you have left.

![The Azure portal home page](img/day-08/08-08-portal-home.jpg)

### 2. Set a budget alert (20 min)

**Why.** If you leave something running, an email tells you before the bill does.

1. In the portal search bar, type **Budgets** and open it. Click **+ Add**.

   ![Budgets, still empty, with the Add button](img/day-08/08-09-budgets-empty.jpg)

2. Name it `lakehouse-monthly`, keep **Reset period** at **Monthly**, and set **Amount** to `150`, in your billing currency. Click **Next**.

   ![Create budget: monthly reset, dates and amount 150](img/day-08/08-10-budget-amount.jpg)

3. Add three alert conditions, all **Actual cost**: `33`, `67` and `100` per cent. Azure shows the amounts: 49.5, 100.5 and 150.

   ![Three alert conditions: actual cost at 33, 67 and 100 per cent](img/day-08/08-11-budget-alerts.jpg)

4. Under **Alert recipients (email)**, type your email. Click **Create**.

**Check it worked:** `lakehouse-monthly` is in the Budgets list.

![The budget lakehouse-monthly in the list; account ID blacked out](img/day-08/08-13-budget-created.jpg)

### 3. Create Azure OpenAI and deploy two models (45 min)

**Why.** The embedding model turns text into vectors today. The chat model writes answers on Days 9 and 10.

**3a. Create the resource.** In the portal search bar, type **Azure OpenAI** and click **+ Create**. Fill in:
- **Resource group:** **Create new** → `rg-lakehouse`
- **Region:** **(Asia Pacific) Australia East**, or the region closest to you
- **Name:** `aoai-lakehouse-` and four digits of your own. It must be unique across Azure.
- **Pricing tier:** **Standard S0**

![Create Azure OpenAI: new resource group rg-lakehouse, Australia East, the name and Standard S0](img/day-08/08-14-create-openai.jpg)

Click **Next** until **Review + submit**, leaving the network setting at **All networks**, then click **Create**.

![Review + submit for the new Azure OpenAI resource](img/day-08/08-15-review-openai.jpg)

When it says **Your deployment is complete**, click **Go to resource**.

![The overview of the new resource, with Go to Foundry portal at the top; subscription ID blacked out](img/day-08/08-17-openai-overview.jpg)

**3b. Deploy the embedding model.** Click **Go to Foundry portal**. If a side panel opens, choose **Foundry Classic**. In the left menu, click **Deployments** → **+ Deploy model** → **Deploy base model**. Search `embedding`, pick **text-embedding-3-large** and click **Confirm**.

![Select a model: search embedding, text-embedding-3-large chosen](img/day-08/08-18-select-embedding-model.jpg)

Keep the deployment name `text-embedding-3-large` and the type **Standard**. Click **Deploy**.

![Deploy text-embedding-3-large: Standard, 120K tokens per minute, Australia East](img/day-08/08-19-deploy-embedding.jpg)

Not every model is in every region. In Australia East, `text-embedding-3-small` isn't offered, so we use `3-large` and ask it for shorter vectors (1536 numbers) in step 6.

**3c. Deploy the chat model.** **+ Deploy model** → **Deploy base model** again, search `gpt-4.1-mini`, **Confirm**. Keep the name `gpt-4.1-mini` and the type **Global Standard**. Click **Deploy**.

![Deploy gpt-4.1-mini: Global Standard, version 2025-04-14, 100K tokens per minute](img/day-08/08-21-deploy-chat.jpg)

**Check it worked:** **Deployments** lists both models.

![Model deployments: gpt-4.1-mini and text-embedding-3-large](img/day-08/08-22-two-deployments.jpg)

### 4. Put the endpoint and key into Databricks (20 min)

**Why.** Anyone with the key can spend your credit, and a key in a notebook ends up on GitHub. In a secret scope it stays in Databricks, and a notebook shows `[REDACTED]` if you print it.

In the Azure portal, open your resource → **Resource Management** → **Keys and Endpoint**. You need **KEY 1** and the **Endpoint**.

![Keys and Endpoint: KEY 1, KEY 2, the region and the endpoint; keys and endpoint blacked out](img/day-08/08-23-keys-and-endpoint.jpg)

```bash
# Make a secret scope called azure-openai
databricks secrets create-scope azure-openai
```

```bash
# Save the endpoint: copy it from the Endpoint box, in place of <your-resource-name>
printf 'https://<your-resource-name>.openai.azure.com/' | databricks secrets put-secret azure-openai endpoint
```

For the key, the order matters, so the key never shows on screen:
1. **Type** this command in Terminal, but **don't press Enter yet**:

   ```bash
   pbpaste | databricks secrets put-secret azure-openai key
   ```

2. In the portal, click the **copy icon** next to **KEY 1**.
3. Back in Terminal, press **Enter**.

`pbpaste` hands what you copied straight to Databricks. On Windows PowerShell, use `Get-Clipboard` instead of `pbpaste` (not tested for this course).

**Check it worked:**

```bash
# Both names are listed (the values are never shown)
databricks secrets list-secrets azure-openai
```

```bash
# Print the key's length, not the key
databricks secrets get-secret azure-openai key -o json | python3 -c "import sys,json,base64; print(len(base64.b64decode(json.load(sys.stdin)['value']).strip()))"
```

You should see `endpoint` and `key`, then `84`; older resources have 32-character keys. Any other number, such as `58`, means something else was on your clipboard, often the command itself: repeat steps 1 to 3. Then copy any other text, so the key isn't left on your clipboard.

### 5. Turn the AER report into chunks (45 min)

**Why.** A model reads only so much text at once, and search works better on small pieces. Each chunk keeps its file name and page, so later answers can say where they came from.

**5a. Get the report.** Download the AER's report on prices above $5,000/MWh for April to June 2025 (a PDF of about 1.2 MB, 52 pages):

`https://www.aer.gov.au/system/files/2025-08/AER%20-%20Electricity%20prices%20above%20%245%2C000%20MWh%20-%20April%20to%20June%202025_0.pdf`

Rename it `aer-prices-above-5000-apr-jun-2025.pdf`.

**5b. Put it in a docs folder in your volume.** In Databricks: **Catalog** → `workspace` → `grid` → `raw`. Click **Create directory**, type `docs` and click **Create**.

![Create directory in volume: docs under /Volumes/workspace/grid/raw](img/day-08/08-24-create-docs-folder.jpg)

Click **Upload to this volume**, drop the PDF in, check the destination says `raw / docs`, and click **Upload**.

![Upload files to a volume, with the destination raw / docs](img/day-08/08-25-upload-dialog.jpg)

**Check it worked:** `docs` shows the PDF, 1.15 MB.

![The docs folder with aer-prices-above-5000-apr-jun-2025.pdf](img/day-08/08-26-pdf-in-volume.jpg)

**5c. Get the code into your repository.** From the course repository, copy:
- `src/energy_insight/chunking.py` into `src/energy_insight/` in your work repository. It's the tested code that does the splitting.
- `tests/test_chunking.py` into `tests/`. Its 10 tests show what the chunking promises.
- `day08_chunks.py` and `day08_embed.py` from `docs/labs/solutions/day-08/` into `notebooks/`.

```bash
# Run the chunking tests on your computer first
python -m pytest -q tests/test_chunking.py
```

You should see `10 passed`.

**5d. Upload code and notebooks to Databricks.** The notebook imports `chunking.py` from `../src`, so `src/` must sit next to `notebooks/` in your workspace too.

```bash
# Your Databricks user name, for the folder path
ME=$(databricks current-user me -o json | python3 -c "import sys,json; print(json.load(sys.stdin)['userName'])")
```

```bash
# Upload src/ and notebooks/ into a lakehouse folder in your workspace
databricks workspace import-dir src "/Users/$ME/lakehouse/src" --overwrite
databricks workspace import-dir notebooks "/Users/$ME/lakehouse/notebooks" --overwrite
```

**5e. Run it.** In Databricks: **Workspace** → **Home** → `lakehouse` → `notebooks` → `day08_chunks`. Click **Connect** → **Serverless**, then **Run all**. The notebook installs `pypdf`, reads every PDF in `docs`, and writes `workspace.grid.doc_chunks`.

**Check it worked:** the last cell shows one row for the report.

![The check: 115 chunks, 52 pages, longest 1200 characters, ids_unique true](img/day-08/08-27-chunks-result.jpg)

`115` chunks from `52` pages, the longest `1200` characters (the limit), and `ids_unique` is `true`.

### 6. Turn the chunks into vectors (30 min)

**Why.** Day 9 searches these vectors: a question becomes a vector too, and the closest chunks are the best evidence.

Open `day08_embed` in the same folder and click **Run all**. It reads the endpoint and key from the secret scope, sends the chunks to `text-embedding-3-large` 16 at a time with `dimensions=1536`, and writes `workspace.grid.doc_vectors`.

**Check it worked:**

![The check: 115 vectors, shortest and longest 1536, 115 chunks](img/day-08/08-28-vectors-result.jpg)

`vectors` and `chunks` are both `115`, and every vector is `1536` numbers long.

If it stops with `401` or `Access denied`, the key in the scope is wrong: repeat step 4. If it says `DeploymentNotFound`, the `MODEL` name in the notebook doesn't match your deployment name from step 3b.

### 7. Save to GitHub (20 min)

```bash
# Stage the code, the tests and the notebooks
git add src/energy_insight/chunking.py tests/test_chunking.py notebooks/day08_chunks.py notebooks/day08_embed.py
```

```bash
# Check the list: these four files only
git status --short
```

```bash
# Should print nothing: no endpoint or key in the code
git grep -n "openai.azure.com" -- notebooks src
```

```bash
# Save and send
git commit -m "Day 8: AER report into chunks and vectors"
git push
```

**Check it worked:** `gh run list --branch main --limit 1` says `success`.

### 8. Finish the day (10 min)
1. Check each screenshot shows **no** email, subscription or account ID, key, phone or workspace address. Black it out if it does.
2. Write 3 to 5 sentences under **What I learned** below.

## Clean up and cost
- **Keep `rg-lakehouse` until Day 10.** Days 9 and 10 use the same models. A deployed model costs nothing while nobody calls it: you pay per token. Today's 115 vectors cost less than one cent.
- **If you stop the course here,** delete it: portal → **Resource groups** → `rg-lakehouse` → **Delete resource group**, then type the name to confirm. This removes the resource and both deployments.
- Check **Cost Management** → **Cost analysis** once a week. Your budget alert emails you at 33 %, 67 % and 100 %.

## What I learned
*(Write this yourself: 3–5 sentences. What surprised you about the Azure set-up, what went wrong, and how you fixed it.)*

## Check your understanding
**`chunk_text` packs whole paragraphs and adds overlap only when it must cut inside a long paragraph. Why not just cut every 1,200 characters?**

A blind cut can split a sentence, or separate a number from what it measures: "the price reached" in one chunk and "$17,500/MWh in Victoria" in the next. Neither half answers a question on its own. Cutting between paragraphs keeps each idea whole. When a single paragraph is too long to fit, the next chunk repeats its last few words, so the context carries over. Overlap everywhere would waste storage and tokens, so `chunk_text` uses it only where a cut breaks an idea, and caps it at a quarter of the chunk size.
