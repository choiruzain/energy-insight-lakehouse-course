# Day 9 · Azure AI Search index and retrieval

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 3 hours.

**Where this fits in the case** — Yesterday the AER report became 115 chunks, each with a vector. Today they go into a search engine, and you test how well it finds the right page for five questions about the price spikes. On Day 10 the assistant answers from whatever this search returns, so a bad search means a bad answer.

All steps were checked in Azure (free account) and Databricks Free Edition on 24 December 2026.

## Goal
Create a free Azure AI Search service, load the 115 chunks and vectors into an index, and compare keyword, vector and hybrid search on five questions. By the end of the day you have an **index with 115 documents** and a **`search_compare` table** that shows which pages each method found.

## Skills this proves
- **Azure AI Search** — a search service, an index with text and vector fields, and loading documents into it.
- **Vector search** — finding text by meaning, using the vectors from Day 8.
- **Retrieval for RAG** — judging search results before an AI model ever sees them.
- **REST APIs** — creating the index and searching it with plain HTTP calls from a notebook.

## Builds on what you know
- **Keyword search** is what a search box usually does: it matches the words in your question.
- **Vector search** turns your question into a vector, as Day 8 did for each chunk, and returns the chunks whose vectors are closest: similar meaning, even with different words.
- **Hybrid search** runs both and merges the two lists.

## Before you start
- Day 8 done: `workspace.grid.doc_chunks` and `workspace.grid.doc_vectors` both have 115 rows, and the `azure-openai` secret scope works.
- Cost today: **$0**. The Free tier of Azure AI Search costs nothing. The five questions turn into vectors for a tiny fraction of a cent.

## Steps

### 1. Create a free Azure AI Search service (20 min)

**Why.** The search service stores the index and answers queries. You can have one Free service per subscription.

1. In the Azure portal search bar, type **AI Search** and click **+ Create**.
2. Fill in:
   - **Resource group:** `rg-lakehouse` (from Day 8)
   - **Service name:** `srch-lakehouse-` and the same four digits as Day 8. It must be unique across Azure.
   - **Location:** **(Asia Pacific) Australia East**, the same region as your Azure OpenAI resource
3. **Pricing tier** starts at **Standard**, which costs about $330 a month. Click **Change Pricing Tier**.

   ![Create a search service: rg-lakehouse, the service name, Australia East and the Free tier](img/day-09/09-01-create-search.jpg)

4. Click the **Free** row, then **Select**. Free gives 3 indexes and 50 MB of storage. Your 115 vectors need under 1 MB.

   ![Select Pricing Tier: Free at $0.00, with Basic and Standard below](img/day-09/09-02-pricing-free.jpg)

5. Click **Review + create**. Check that **Pricing tier** says **Free** and **Estimated cost per month** says **$0.00**, then click **Create**.

   ![Review + create: Free tier, estimated cost per month $0.00](img/day-09/09-03-review-free.jpg)

**Check it worked:** after about a minute, **Go to resource** opens the overview. **Status** is **Running**, **Pricing tier** is **Free**, and **Url** is your search endpoint.

![The search service overview: Running, Free, Australia East; subscription ID and URL blacked out](img/day-09/09-04-search-overview.jpg)

### 2. Put the search endpoint and key into Databricks (15 min)

**Why.** Same reason as Day 8: the key never goes in code or Git.

```bash
# Make a secret scope called azure-search
databricks secrets create-scope azure-search
```

```bash
# Save the endpoint: replace <your-service-name> with your service's name, e.g. srch-lakehouse-1234
printf 'https://<your-service-name>.search.windows.net' | databricks secrets put-secret azure-search endpoint
```

For the key, use the same order as Day 8, step 4:
1. **Type** this command in Terminal, but **don't press Enter yet**:

   ```bash
   pbpaste | databricks secrets put-secret azure-search key
   ```

2. In the portal, open your search service → **Security + networking** → **Keys**. In the **Primary admin key** box, click the **copy icon**, not the eye.

   ![Keys: Primary and Secondary admin keys and a query key; keys blacked out](img/day-09/09-05-search-keys.jpg)

3. Back in Terminal, press **Enter**.

Use the **admin** key: the notebook creates the index, and a query key can only search.

**Check it worked:**

```bash
# Print the key's length, not the key
databricks secrets get-secret azure-search key -o json | python3 -c "import sys,json,base64; print(len(base64.b64decode(json.load(sys.stdin)['value']).strip()))"
```

You should see `52`. Then copy any other text, so the key isn't left on your clipboard.

### 3. Get the code and upload it (20 min)

**3a.** From the course repository, copy:
- `src/energy_insight/search.py` into `src/energy_insight/`. It builds the index definition, the documents and the three kinds of search request.
- `tests/test_search.py` into `tests/`. (The course's `test_day09_solution.py` checks the course's own copy of the notebooks; leave it there.)
- `day09_index.py` and `day09_search.py` from `docs/labs/solutions/day-09/` into `notebooks/`.

```bash
# Run the Day 9 tests on your computer first
python -m pytest -q tests/test_search.py
```

They should all pass.

**3b.** Upload to the same `lakehouse` folder as Day 8, step 5d:

```bash
# Your Databricks user name, for the folder path
ME=$(databricks current-user me -o json | python3 -c "import sys,json; print(json.load(sys.stdin)['userName'])")
```

```bash
# Upload src/ and notebooks/ again: this adds search.py and the Day 9 notebooks
databricks workspace import-dir src "/Users/$ME/lakehouse/src" --overwrite
databricks workspace import-dir notebooks "/Users/$ME/lakehouse/notebooks" --overwrite
```

### 4. Create the index and load the chunks (20 min)

**Why.** An index is like a table with a fixed set of columns: `chunk_id`, `source`, `page`, the searchable `text`, and the `embedding` with 1536 numbers.

In Databricks, open **Workspace** → **Home** → `lakehouse` → `notebooks` → `day09_index`. Click **Connect** → **Serverless**, then **Run all**. The notebook:
1. joins `doc_chunks` and `doc_vectors`, and stops if any chunk has no vector;
2. creates the index `aer-chunks`, or updates it if it already exists;
3. uploads the 115 documents in batches of 100, and stops if Azure rejects any of them;
4. counts the documents in the index.

**Check it worked:** the last cell prints `Chunks: 115 Indexed: 115`.

![The last cell of day09_index: Chunks 115, Indexed 115](img/day-09/09-06-index-loaded.jpg)

Running it again is safe: each chunk keeps the same document key, so it's replaced, not added twice.

### 5. Compare keyword, vector and hybrid search (45 min)

**Why.** You'll pick one method for the assistant on Day 10. Pick it from evidence, not from what sounds modern.

Open `day09_search` and click **Run all**. For each of five questions, it makes one question vector, runs all three searches for the top 3 chunks, and saves them to `workspace.grid.search_compare`. The last cell lists the pages each method found, best match first.

![search_compare: for each question and mode, the pages of the top three chunks](img/day-09/09-07-search-compare.jpg)

To read the chunks themselves, run this in the **SQL Editor**, or in a new notebook cell that starts with `%sql`:

```sql
-- What each method found for one question
SELECT mode, rank, page, preview
FROM workspace.grid.search_compare
WHERE question LIKE 'How did rebidding%'
ORDER BY mode, rank
```

Our run found:

| Question | Keyword | Vector | Hybrid |
|---|---|---|---|
| How did rebidding contribute? | pages 4, 6, 11: general summary pages | **10, 23, 36**: the rebidding section and the rebid appendix | same as vector |
| Which regions had the most high-price intervals? | 7, 5, 5 | 1, 11, 11: the title page first | 11, 1, 11 |
| Why above $5,000 in Victoria in June? | 11, 11, 1 | 28, 11, 22: the June event pages | **11, 28, 22**: impact page first, then the June events |
| What role did gas prices play? | 11, 6, 2 | 3, 7, 5: the contents page first | 5, 3, 7 |
| What does the AER have to report? | 4, 2, 4 | 2, 4, 2 | 4, 2, 2 |

What this shows:
- **Vector search finds meaning.** The rebidding question uses the word "contribute". Keyword search matched pages that share that word; vector search found the section titled *Rebidding contributed to the high prices*.
- **Hybrid kept the good pages in our run.** It kept vector search's pages for rebidding, and for Victoria it put the impact page (11) first, which both methods found.
- **Some chunks are noise.** The contents page (page 3) and the copyright page (page 2) come up for several questions, because they mention every topic or the AER by name. Day 10 shows the page number with every answer, so a reader can spot this.
- **The scores aren't comparable.** In our run, keyword scores were around 10, vector scores around 0.7 and hybrid scores around 0.03 (see the `score` column in `search_compare`). Compare the pages, not the numbers.

Your scores may differ slightly, but the pattern should be the same.

### 6. Save to GitHub (15 min)

```bash
# Stage the code, the tests and the notebooks
git add src/energy_insight/search.py tests/test_search.py notebooks/day09_index.py notebooks/day09_search.py
```

```bash
# Check the list: these four files only
git status --short
```

```bash
# Should print nothing: no endpoint or key in the code
git grep -n "search.windows.net" -- notebooks src
```

```bash
# Save and send
git commit -m "Day 9: Azure AI Search index and search comparison"
git push
```

**Check it worked:** `gh run list --branch main --limit 1` says `success`.

### 7. Finish the day (10 min)
1. Check each screenshot shows **no** email, subscription ID, key or workspace address. Black it out if it does.
2. Write 3 to 5 sentences under **What I learned** below: which search method you'd choose for Day 10, and why.

## Clean up and cost
- **Keep the search service until Day 10.** The Free tier costs $0, and Day 10 searches this index.
- **If you stop the course here,** delete the whole resource group as Day 8 shows: portal → **Resource groups** → `rg-lakehouse` → **Delete resource group**. That removes Azure OpenAI and the search service together.

## What I learned
*(Write this yourself: 3–5 sentences. Which method found the right pages most often in your run, and one result that surprised you.)*

## Check your understanding
**For the rebidding question, keyword search returned page 4 first, a general page about the AER's obligations. Why, and why didn't vector search?**

Keyword search scores a chunk by the words it shares with the question. Page 4 is the report's introduction. It mentions rebidding behaviour in passing, so it shares several words with the question, even though it doesn't explain how rebidding raised prices. Vector search compares meaning: the question's vector sits closest to the chunk that actually explains how rebidding raised prices, page 10, even where the exact words differ. That's why the assistant on Day 10 uses hybrid search: vector search for meaning, with keyword search still lifting pages that contain exact terms like "$5,000" or "Victoria".
