# Personal Recommendations for the Top 15%: E-commerce Customer Segmentation

A customer segmentation and recommendation proposal for an online retailer, based on 1.86 million purchase lines from about 4,900 customers over five years (2018–2022). The project groups customers by recency, frequency and spend, shows that personal "buy it again" lists beat the site-wide best-seller list for the best customers, and proposes a low-risk rollout. Scaled to 1 million customers, it is worth **+$243M in sales a year**.

📄 **Proposal deck (for the CMO and Webmaster):** [Recommendation_Proposal_CMO_Webmaster.pdf](presentation/Recommendation_Proposal_CMO_Webmaster.pdf)

## Key Findings

| Finding | Number |
|---|---|
| Share of sales from VIP customers (9% of customers) | **49%** |
| Next purchases found in the best-seller list vs. in a best customer's own history | **21% vs. 29%** (about 40% better) |
| VIPs still VIP or Loyal two years later | **411 of 451 (91%)** |
| Extra sales from personal lists for the top 15%, per 1M customers | **+$243M a year (+9% of total sales)** |
| Share of all possible gain captured by the top 15% alone | **~80%** ($243M of $287–316M) |

- **Sales are concentrated.** The top 15% of customers shop 106 days a year (others: 29) and spend $8.1K a year each (others: $1.7K).
- **Personal lists work best for the best customers.** A VIP buys from 206 product categories, a Light customer from 25. More history makes their own list a much better predictor than the best-seller list. For light customers, the two lists perform about the same.
- **Start with the top 15%.** It captures most of the gain, changes the site for only 15% of customers, and targets the most predictable group. The other 85% (+$44–73M) can be tested later.

## Slides

![Our answer up front](docs/images/answer.png)

![Customer segments](docs/images/segments.png)

<details>
<summary>More slides: business value and how it runs on the site</summary>

![Business value at 1 million customers](docs/images/value.png)

![How it runs on the website](docs/images/webmaster.png)

</details>

## Method

1. **Data preparation.** Loaded the transaction file and computed revenue per line. Profiled data quality (11,633 exact duplicate rows, 0.6% of the total) and kept 2018–2022, because 2023–24 is too sparse.
2. **Rule-based RFM segmentation.** A rule cascade puts each customer in exactly one of seven groups: New, Lapsed, At-Risk, Light, Regular, Loyal and VIP. It is based on tenure, days since last purchase and trailing 12-month spend. I compared it with k-means (k = 3–7) and kept the rules: they are easier for marketing to explain and act on, and they line up with the k-means clusters.
3. **Out-of-time validation.** Customers were segmented on 2018–2020 data and checked against what they did in 2021–2022: how stable each group was (transition matrix) and how much each group went on to spend.
4. **Recommendation back-test.** For each group, I measured how many 2021–22 purchases were in the customer's own top-20 categories from 2018–20, compared with the site-wide top 20.
5. **Business case.** Applied the case's assumed lift (+20% for the top 15%, +3–5% for others) to each group's 2021–22 spend, scaled to 1 million customers.
6. **Rollout design.** A nightly batch job writes one list per customer, and the page reads it with a single cached lookup. The rollout uses a feature flag for the top 15%, falls back to the best-seller list on errors, and runs a 90-day A/B test with a 10% control group and stop rules.

## Repository Structure

```
code/
  01_load.py                  # Load the raw transaction CSV and compute revenue
  02_segment.py               # Customer features, RFM rules, k-means comparison, stability and back-test
  03_charts.py                # Charts for the segmentation deck
  04_pptx.py                  # Part 1 deck (segmentation, for the CTO)
  05_part2_numbers_charts.py  # Top-15% numbers and value-at-1M charts
  06_part2_pptx.py            # Part 2 deck (recommendation proposal, for the CMO and Webmaster)
charts/                       # All charts used in the decks
output/                       # Aggregated results (segment profiles, transitions, back-test, headline numbers)
presentation/                 # Final proposal deck (PDF)
```

## My Role

Course project for ADSP 31016 at the University of Chicago. I built everything in this repository: the data pipeline, the segmentation and back-test analysis, the charts, and the proposal deck.

## Data

The course dataset (raw transaction file) is licensed for class use only, so it is not included. Customer-level intermediate files are also excluded. Only aggregated results are published in `output/`.

Rerunning the pipeline on the raw data reproduces every file in `output/` exactly. To rerun, place the raw CSV anywhere and run from the repository root:

```bash
pip install pandas numpy scikit-learn matplotlib python-pptx python-docx
python code/01_load.py <raw_transactions.csv> output/tx.pkl
python code/02_segment.py
python code/03_charts.py
python code/05_part2_numbers_charts.py
```

## Tech Stack

Python (pandas, NumPy, scikit-learn, Matplotlib, python-pptx), PowerPoint
