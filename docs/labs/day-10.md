# Day 10 · Assistant with tools and citations

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 3 hours.

**Where this fits in the case.** You now have two kinds of evidence. The Gold tables from Days 4–7 hold the numbers: prices, demand and spikes. The search index from Day 9 holds the reasons, from the AER report. Today you build an assistant that uses both and shows where each fact came from. Then you test it on 10 questions and keep the scores in MLflow.

All steps were checked in Azure (free account) and Databricks Free Edition on 24 December 2026.

## Goal
Build an assistant that answers questions about the 2025 price spikes. It calls two tools: one searches the AER report, the other runs SQL on the Gold tables. Every fact in its answer cites a report page, like `[p.25]`, or a table, like `[table: gold_daily_nem]`. By the end of the day you have a **cited answer to the demo question** and an **MLflow run that scores 10 questions**.

## Skills this proves
- **RAG (retrieval-augmented generation)**: the model answers from passages your search returns, not from memory.
- **Agentic AI**: the model chooses which tool to call, reads the result, and calls again or answers.
- **LLMs**: you use Azure OpenAI chat with tool calling, a system prompt and temperature 0.
- **MLflow**: one run that stores the settings, the scores and every answer, so you can compare it with later runs.

## Builds on what you know
If you've built a REST API, you've written handlers that answer requests by calling other services. Here the model decides which handler to call. You give it a list of tools, each with a name, a description and one argument. It replies "call `run_sql` with this query". Your code runs the tool and hands back the result. The loop repeats until the model writes a final answer.

```
question ─▶ model ─▶ "call run_sql(...)"         ─▶ your code runs it ─┐
              ▲                                                         │
              └──────────────── tool result ◀──────────────────────────┘
            model ─▶ "call search_documents(...)" ─▶ ... ─▶ final answer with [p.N] and [table: x]
```

## Before you start
- Day 9 done: the `aer-chunks` index holds 115 documents, and the `azure-openai` and `azure-search` secret scopes work.
- The `gpt-4.1-mini` deployment from Day 8, step 3.
- Cost today: **a few cents at most**. One run of all 10 questions used about 19,000 tokens on `gpt-4.1-mini`, which costs well under a dollar per million tokens. Search stays on the Free tier. Check **Cost Management** tomorrow: Azure shows charges a day late.

## Steps

### 1. Get the code and upload it (20 min)

**1a.** From the course repository, copy:
- `src/energy_insight/assistant.py` into `src/energy_insight/`. It holds the two tool definitions, the SQL check, the system prompt and the assistant loop.
- `tests/test_assistant.py` into `tests/`. (Leave the course's `test_day10_solution.py` where it is: it checks the course's own copy of the notebooks.)
- `day10_tools.py`, `day10_assistant.py` and `day10_eval.py` from `docs/labs/solutions/day-10/` into `notebooks/`.

```bash
# Run the Day 10 tests on your computer first: no Azure needed, they use a fake model
python -m pytest -q tests/test_assistant.py
```

They should all pass.

**1b.** Read `assistant.py` before you run it. Three parts matter:
- **`TOOLS`** is what the model sees: two tool names, a one-line description of each, and one `query` argument.
- **`check_sql`** lets through only one `SELECT` (or `WITH`) query on the three Gold tables, and adds `LIMIT 50`. It refuses other tables, write commands, comments and comma joins, which can hide a second table. The model writes the SQL, so never run it unchecked. A text check like this can still be fooled, and your Databricks account can write tables. In a real deployment, the assistant would also use an account that can only read the three Gold tables.
- **`run_assistant`** is the loop in the diagram above. When the final answer is missing a citation, or tags a table it never queried, it asks the model once to fix the answer. A tool that fails sends the model a short error with any web address removed, so your service names don't end up in answers or logs.

**1c.** Upload to the same `lakehouse` folder as Days 8 and 9:

```bash
# Your Databricks user name, for the folder path
ME=$(databricks current-user me -o json | python3 -c "import sys,json; print(json.load(sys.stdin)['userName'])")
```

```bash
# Upload src/ and notebooks/ again: this adds assistant.py and the Day 10 notebooks
databricks workspace import-dir src "/Users/$ME/lakehouse/src" --overwrite
databricks workspace import-dir notebooks "/Users/$ME/lakehouse/notebooks" --overwrite
```

### 2. Try each tool on its own (15 min)

**Why.** If a tool is broken, the model gets an error and works around it, and the answer quietly gets worse. Check each tool by hand first.

1. In Databricks, open `lakehouse/notebooks/day10_assistant`.
2. Click **Run all**. Cell 2 installs the `openai` package. Cell 3 runs `%run ./day10_tools`, which reads your secrets and defines `search_documents`, `run_sql` and `ask`.
3. Cell 4 calls each tool once.

**Check it worked:** cell 4 first prints a `Source: [table: gold_daily_nem]` line and Victoria's row for 12 June 2025, with `max_price` of `17500.0`. Below that are five report passages, each starting with its page, such as `[p.25]`. The screenshot shows the end of the output: scroll up in the cell to see the SQL row.

![The end of cell 4's output: report passages, each tagged with its page number](img/day-10/10-01-two-tools.jpg)

`day10_tools` reloads `assistant.py` every time it runs. Python keeps a module it has already imported, so without the reload your edits to `src/` can seem to change nothing until the notebook's Python restarts.

### 3. Ask the demo question (20 min)

Cell 5 asks: *Why did Victoria's electricity price hit $17,500/MWh on 12 June 2025?*

**Check it worked:** the answer has two parts. **What the data shows** gives the $17,500 peak with `[table: gold_daily_nem]`. **Why** gives the causes from the report with `[p.25]`. Below the answer, each tool call is printed with its query. The last line lists the sources found, and the `assert` passes.

![The demo answer: the $17,500 peak cited to gold_daily_nem, and the reasons cited to page 25](img/day-10/10-02-demo-answer.jpg)

**What went wrong first, and how it was fixed.** The first runs failed the `assert`:
1. The answer cited `[p.25]` but no table, so the `assert` failed. It also gave $14,649 as the top price. That is the highest **30-minute average** in the report, not the **5-minute** peak of $17,500. **Fix:** the `run_sql` tool now starts its output with a `Source: [table: ...]` line. The schema note now explains that `max_price` is a 5-minute price.
2. The model still left the table out. A prompt is a request, not a rule. **Fix:** a check in code (`missing_sources`). If the answer lacks a tag, the loop asks once for a rewrite and names the exact tag, such as `[table: gold_daily_nem]`. A vague "please cite your sources" was ignored; the exact tag worked.

Your wording may differ from the screenshot: the model can phrase the answer a little differently each run.

### 4. Score 10 questions and log them in MLflow (30 min)

**Why.** One good answer proves little. A fixed set of questions, scored the same way every time, shows whether a change made things better or worse.

1. Open `lakehouse/notebooks/day10_eval` and click **Run all**. It takes about a minute.
2. The 10 questions mix four kinds:
   - **sql**: numbers only;
   - **docs**: reasons only;
   - **both**: a number and its reason;
   - **none**: a question the data can't answer (tomorrow's price).
3. Each answer gets three scores, and an answer that ends in an error fails all three:
   - `right_tool`: it called the tools the question needs (for **none**: it cites nothing);
   - `cited`: it has at least one `[p.N]` or `[table: x]`;
   - `grounded`: every table it cites was really queried, by a call that worked.

   Two counts help you find problems: `failed_calls` (tool calls that returned an error) and `unresolved` (answers still missing a citation after the one rewrite).

**Check it worked:** the last cell shows 10 rows and the metrics. Our run gave `cited_rate` 1.0, `grounded_rate` 1.0, `right_tool_rate` 0.9, `errors` 0 and `failed_calls` 0, using about 18,000 tokens.

![The 10 answers in workspace.grid.assistant_eval, with the metrics underneath](img/day-10/10-03-ten-answers.jpg)

Open the run in MLflow: in the left sidebar, click **Experiments** → `day10_assistant` → the newest run. The **Overview** shows the 7 metrics and 5 parameters. Every run you make stays in the list, so you can compare a run before and after a change. **Artifacts** holds `answers.json`, with every question, answer and score.

![The MLflow run: cited, grounded and right-tool rates, tokens, and the model settings](img/day-10/10-04-mlflow-run.jpg)

**Now read the answers yourself.** The scores check the format, not the facts. No score checks that page 25 really says what the answer claims: only reading does.
- **The first run scored `cited_rate` 1.0, but answer 3 was wrong.** It said Victoria had 85 half-hours above $5,000 in June. It had read `intervals_over_5000` from `gold_monthly_nem`, which counts **5-minute** readings. The right count is 15 half-hours, from `price_spikes`. **Fix:** the schema note in the system prompt now says which column counts what. After the fix, the answer reads 15, 15, 15, 9 and 7, which matches the report: NSW, Victoria and South Australia had the most.
- **Answer 7 tagged a number from report page 8 as `[table: price_spikes]`,** a table it had never queried. **Fix:** the `grounded` score, and the rewrite request in `run_assistant`.
- **The model's wording changes between runs, and so do its mistakes.** In our last run, answer 7 named four coal units on outage, citing pages 8 and 29. But it opened with "no daily average prices above $5,000 in June, so no direct price spikes are recorded". That's misleading: the spikes are half-hour prices, and a daily average hides them. It even went on: "Despite no recorded price spikes in the data". All three scores still passed.
- **Question 10 still misses.** The assistant says it has no forecast, which is right. But it runs a query first and quotes 30 June prices, so `right_tool` is false. We kept this failure on purpose, so the next change has something to improve.

### 5. Save to GitHub (15 min)

```bash
# Stage the code, the tests and the notebooks
git add src/energy_insight/assistant.py tests/test_assistant.py notebooks/day10_tools.py notebooks/day10_assistant.py notebooks/day10_eval.py
```

```bash
# Check the list: these five files only
git status --short
```

```bash
# Should print nothing: no endpoint or key in the code
git grep -n -e "openai.azure.com" -e "search.windows.net" -- notebooks src
```

```bash
# Save and send
git commit -m "Day 10: assistant with two tools, citations and an MLflow evaluation"
git push
```

**Check it worked:** `gh run list --branch main --limit 1` says `success`.

### 6. Finish the day (10 min)
1. Check each screenshot shows **no** email, subscription ID, key or workspace address. Black it out if it does. The MLflow page shows your email in the experiment path.
2. Write 3 to 5 sentences under **What I learned** below.

## Clean up and cost
**Keep or delete?** Left unused, your Azure resources cost almost nothing:

| Resource | Cost when not in use |
|---|---|
| Azure OpenAI (`gpt-4.1-mini`, embeddings) | **$0**. You pay per token, only when a notebook calls it. A full run of `day10_eval` costs a few cents at most. |
| AI Search, Free tier | **$0**, always |
| The resource group `rg-lakehouse` | **$0** |

So **keep it while you still want to test**, for example to re-run the demo for a presentation. Rebuilding it later means new keys, a new index and new checks. The last cell of `day10_assistant` repeats this table, so you have it in Databricks too.

Three things to watch:
1. **Keys.** They live only in Databricks secret scopes, never in Git. A leaked key is the one way someone else could spend your credit. Your Day 8 budget alert would warn you.
2. **Cost Management.** Azure shows charges about a day late. Check it the day after you run the notebooks.
3. **The Free search service.** Azure may remove one that sits unused for a long time. If yours is gone, create it again (Day 9, step 1) and run `day09_index` again.

**Delete it before your free credit ends**, about 30 days after you signed up for Azure. Delete it sooner if you've finished:
1. In the Azure portal, open **Resource groups** → `rg-lakehouse`. Check the list: it should hold only your Azure OpenAI resource and your search service. Move anything else you want to keep before you delete.
2. Click **Delete resource group**, type `rg-lakehouse` to confirm, then click **Delete**.
3. After a few minutes, refresh **Resource groups**: `rg-lakehouse` is gone. This removes Azure OpenAI, both deployments and the search service together.

Keep the Databricks tables (`doc_chunks`, `doc_vectors`, `search_compare` and `assistant_eval`) and the MLflow runs. They cost nothing and are the record of what you built. Days 11 and 12 build a separate Azure setup with Terraform.

## What I learned
*(Write this yourself: 3–5 sentences. Which fix made the biggest difference, and one answer the scores marked correct that you found wrong when you read it.)*

## Check your understanding
**The first evaluation run scored `cited_rate` 1.0, but answer 3 was wrong. How can an answer be cited and still wrong, and what caught it?**

`cited_rate` only checks that a tag like `[table: gold_monthly_nem]` is present. It doesn't check that the number under the tag answers the question. The model queried a real table and cited it honestly. But it read a column that counts 5-minute readings, when the question asked about half-hours. Only reading the answer and checking it against the data caught it: one SQL query on `price_spikes` gave 15, not 85. The fix was better information for the model, a schema note saying which column counts what, not a stricter citation rule. Automatic scores tell you where to look. They don't replace reading the answers.
