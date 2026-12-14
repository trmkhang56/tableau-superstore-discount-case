# Are Deep Discounts Eating Superstore's Profit?

**Tableau · What-If Modeling · Profitability Analysis · Data Storytelling**

A profitability analysis of **10,194 Superstore order lines from 2023 to 2026**. It finds where discounts lose money and tests what a company-wide discount cap would do to sales and profit.

**[View the interactive Tableau Story](https://public.tableau.com/app/profile/khang.tran2668/viz/SuperstoreDiscountCase/SuperstoreDiscountStory)**

![Tableau Story overview](images/00_story_overview.png)

## Project Overview

Superstore sells office supplies, furniture and technology in the United States and Canada. Sales grew 51% from 2023 to 2026, but the company keeps only 12.6 cents of profit on each dollar of sales. Sales managers can discount any order line by up to 80%, and nobody has checked whether those orders make money.

The analysis answers three questions:

1. **Do deep discounts lose money, and where do the losses come from?**
2. **What would happen to sales and profit if discounts were capped?**
3. **How sure can we be if some customers leave when discounts get smaller?**

## Key Findings

| Finding | What it means for decision makers |
|---|---|
| **Every discount level above 20% loses money.** Those 1,415 lines lost **$136K** over four years | 20% is the natural line for a discount cap |
| **Binders, Tables and Machines cause 73%** of the deep-discount loss | Pricing review should start with these three sub-categories |
| **Central discounts above 20% on 27.7% of its lines**, versus 3.6% in the West | The problem is a regional practice, not a company-wide one |
| **The yearly loss grew 70%**, from $28.2K (2023) to $47.8K (2026) | The cost of doing nothing rises as sales grow |
| **A 20% cap lifts profit from $292K to about $448K (+53%)** while sales fall 5.1% | The cap trades a small amount of sales for much higher profit |
| **Even if every deep-discount buyer left, profit would be $428K** | The result holds no matter how many of those buyers leave |

**Recommendation:** pilot a 20% cap in the Central region for three months, measure how many buyers stay, then roll it out company-wide with an approval step for exceptions.

# Analysis 1: Where Do Discounts Lose Money?

![Profit by discount level](images/01_profit_by_discount.png)

### Step 1: Group discounts into bands
The `Discount` field has 12 values from 0% to 80%. A calculated field groups them into six bands so the pattern is easy to see:

```tableau
IF [Discount] = 0 THEN "0%"
ELSEIF [Discount] <= 0.10 THEN "1-10%"
ELSEIF [Discount] <= 0.20 THEN "11-20%"
ELSEIF [Discount] <= 0.30 THEN "21-30%"
ELSEIF [Discount] <= 0.50 THEN "31-50%"
ELSE "51-80%"
END
```

### Step 2: Compare profit by band
Lines with no discount earn a 29.6% margin. Lines at 11-20% off still earn 11.5%. Every band above 20% loses money, and lines at 51-80% off lose more than the whole sale (-118.7% margin).

### Step 3: Find the products and regions behind the loss
Filtering to lines above 20% off shows that Binders (-$38.6K), Tables (-$30.8K) and Machines (-$29.6K) cause most of the loss. By region, Central gives deep discounts eight times as often as the West and has the lowest margin (7.9%).

![Deep-discount loss by sub-category](images/02_diagnosis.png)

### Why This Matters
The loss is not spread evenly. It sits in a few products and one region, so a targeted policy can fix most of it.

# Analysis 2: What If Discounts Were Capped?

![What-if dashboard](images/03_what_if_dashboard.png)

### Step 1: Rebuild each order line's price and cost
```tableau
// List Price: the price before the discount
IF [Discount] < 1 THEN [Sales] / (1 - [Discount]) END

// Cost
[Sales] - [Profit]
```

### Step 2: Apply the cap and the buyer-loss assumption
Two parameters control the model: **Discount Cap** and **Volume Lost per Point** (the share of buyers who leave for each discount point removed).

```tableau
// New Discount
MIN([Discount], [Discount Cap])

// Volume Kept
MAX(0, 1 - [Volume Lost per Point] * ([Discount] - [New Discount]) * 100)

// New Profit
[List Price] * (1 - [New Discount]) * [Volume Kept] - [Cost] * [Volume Kept]
```

### Step 3: Check the model
With the cap set to 80% (no cap), the model returns today's exact totals ($2,326,534 sales, $292,297 profit). This confirms the formulas before any scenario is read. All results were also rebuilt in Python (`discount_cap_model_check.py`) and match to the dollar.

### Step 4: Test the key assumption
New profit in $K (today: $292K):

| Discount cap | 1% lost per point | 2% | 3% | 5% |
|---|---|---|---|---|
| 10% | 593 | 521 | 482 | 432 |
| 15% | 539 | 491 | 469 | 445 |
| 20% | 478 | 448 | 439 | 431 |
| 25% | 455 | 435 | 430 | 427 |
| 30% | 428 | 417 | 414 | 414 |

Profit beats today's level in every case. The buyer-loss rate changes how big the gain is, not whether there is one.

### Why This Matters
The company does not need to guess customer behavior perfectly to act. A pilot can measure the real buyer-loss rate, and the dashboard sliders show the result for any rate.

## Dataset

**Source:** Sample - Superstore, the sample data set included with Tableau (Orders sheet). 10,194 order lines, 21 columns, January 2023 to December 2026.

| Field | Use in this project |
|---|---|
| `Order Date` | Yearly trends |
| `Region`, `State/Province` | Regional comparison |
| `Category`, `Sub-Category` | Product comparison |
| `Sales`, `Profit` | Margin, list price and cost |
| `Discount` | Discount bands and the cap model |

**Data checks:** no missing values, no discounts at 100%, and no negative costs. Two pairs of rows are identical except for Row ID ($761 in total); they were kept. The Returns sheet was not joined, because joining repeats rows and inflates totals.

## Tools and Skills

- **Tableau:** Story, dashboards, parameters, row-level and aggregate calculated fields
- **What-if modeling:** price and cost rebuilt from discount data; scenario and sensitivity testing
- **Python (pandas):** independent check of every Tableau number
- **Business analysis:** turning a margin problem into a pricing policy with a pilot plan

## Limitations

- Superstore is sample data, so this is a case study, not a forecast for a real company.
- The buyer-loss rate is an assumption. The model assumes lost buyers buy nothing else, which may understate or overstate the effect if they also stop buying other items.
- Profit in the data does not subtract returned orders.
- Cost per item is held constant under the cap.

## Author

Khang Tran · M.S. Finance and MBA, Portland State University
