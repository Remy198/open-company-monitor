# Demo Workflow

This demo is intentionally local-first and works only with demo data or user-provided documents. It does not scrape registers, build a shadow register, or bypass access restrictions.

## Step 1: Open The Demo

Start the backend and open:

```text
http://127.0.0.1:8010
```

## Step 2: Search For "Hanse"

Use the company search field and search for:

```text
Hanse
```

## Step 3: Select The Demo Company

Select the sample company from the local demo results. The company data panel will show synthetic sample metadata.

## Step 4: Add A Document

Use the text from:

```text
examples/sample_annual_report_excerpt.txt
```

You can paste the text into the input field, use the `Load sample document` button in the demo UI, or upload a local `.txt`, `.pdf`, `.html`, or `.json` file.

## Step 5: Review Indicators

Run the analysis and review extracted company and financial indicators such as fiscal year, equity, liabilities, revenue, and net income.

## Step 6: Review Risk Signals

Check the risk signal panel for warning language, losses, balance-sheet indicators, incomplete inputs, and the overall heuristic risk level.

## Step 7: Review Sources And Limitations

Review source references and limitations before using any output. The demo is a review aid, not legal, credit, investment, accounting, or audit advice.
