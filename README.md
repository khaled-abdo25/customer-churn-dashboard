# Customer churn dashboard

![Customer churn](dashboard.png)

**The question:** how many customers are we losing, when do we lose them, and what is it costing?

A one-page view of churn for an invented subscription business: the churn rate, the revenue at risk,
which tenure band churns hardest, the retention curve and the reasons customers give when they leave.

## Headline numbers (sample data)

| Measure | Value |
| --- | --- |
| Customers | 2,400 |
| Churned | 692 |
| Churn rate | 28.8% |
| Customers retained | 1,708 (71.2%) |
| Revenue at risk | EGP 200,508 per month (25.7% of monthly recurring revenue) |
| Worst tenure band | 1-6 months, 36.6% churn |
| Retention | 83% at month 3, 60% at month 6, 33% at month 12, 9% at month 24 |
| Top reason | Price, 26% of churned customers |

The shape matters more than the headline: churn falls with tenure (36.6% in the first six months,
11.0% after two years), which points at onboarding and the first renewal rather than at the product
overall. Price and "switched to a competitor" together account for 45% of departures, so the
follow-up question is pricing and the annual-contract offer, not features.

## What is in this repository

| File | What it is |
| --- | --- |
| `dashboard.png` | The dashboard, 1600x900, dark theme |
| `dashboard.py` | Python that reads the data and renders the image (pandas + matplotlib) |
| `generate_data.py` | The script that produced the sample dataset, seeded so it is reproducible |
| `customers.csv` | The dataset, 2,400 customers |
| `churn_measures.dax` | Every DAX measure for the Power BI version, ready to paste |
| `powerbi_build_steps.md` | Step-by-step instructions to rebuild this report in Power BI Desktop |

## The data

`customers.csv` - one row per customer, 2,400 rows:

`customer_id`, `signup_date`, `plan`, `contract`, `monthly_fee`, `tenure_months`, `support_tickets`,
`last_active_days`, `churned`, `churn_reason`

**All of it is invented.** Customers, plans and amounts are synthetic sample data. No real person or
company appears in the file.

## Run it

```bash
pip install pandas matplotlib
python generate_data.py     # writes customers.csv
python dashboard.py         # writes dashboard.png
```

## Power BI version: what is and is not here

There is **no `.pbix` file in this repository**. A Power BI report can only be authored in Power BI
Desktop, so what is shipped is everything needed to build it there in about fifteen minutes:

- `customers.csv` - the table to load.
- `churn_measures.dax` - every measure and the `Tenure Band` calculated column, with exact table and
  column names.
- `powerbi_build_steps.md` - eleven numbered steps from **Get data** to **Save as .pbix**: the exact
  DAX to paste, which field goes in which well for each of the four cards and three charts, the
  colours, and a troubleshooting table for the usual mistakes.

`dashboard.png` is **not** a Power BI screenshot. It was drawn with Python so the numbers could be
verified; it is the layout and the figures the Power BI report should show, not a picture of Power BI.
The finished Power BI report should read 28.8% churn, 1,708 retained, EGP 200,508 revenue at risk.
