# Build this report in Power BI Desktop - step by step

This guide rebuilds the churn report from `customers.csv` in about fifteen minutes. It assumes you
have **Power BI Desktop** open on Windows and nothing else. Every step is a click, a menu path or a
box to paste into, in the order you do them.

Two things to know before you start:

- There is **no `.pbix` in this repository**. A Power BI report file can only be created inside Power
  BI Desktop, so this guide plus the CSV is the report.
- The picture `dashboard.png` in the repository root shows the layout and the numbers the finished
  report should show. It was drawn with Python, so use it as the target, not as a screenshot of
  Power BI.

---

## Step 1 - Start a blank report

1. Open **Power BI Desktop**.
2. On the splash screen click **Blank report** (or **Get data** and close the window that opens).
3. You should see an empty canvas with **Visualizations**, **Data** and **Filters** panes on the right.

## Step 2 - Load the data

1. On the **Home** ribbon click **Get data** > **Text/CSV**.
2. Choose `customers.csv` from this repository and click **Open**.
3. In the preview window check three things:
   - **File Origin**: 65001: Unicode (UTF-8)
   - **Delimiter**: Comma
   - **Data Type Detection**: Based on first 200 rows
4. The preview should show ten columns and 2,400 rows. Click **Load** (not "Transform Data").

If the preview shows one single column, the delimiter is wrong: set it to **Comma** and the columns
appear.

## Step 3 - Name the table

1. In the **Data** pane on the right, find the table called `customers`.
2. Double-click its name, type **Customers** (capital C) and press Enter.

Every DAX formula below uses the table name `Customers`, so this matters.

## Step 4 - Check the column types

In the **Data** pane, click each column and confirm the type shown in the ribbon's **Column tools**
tab. It should be:

| Column | Type |
| --- | --- |
| customer_id | Text |
| signup_date | Date |
| plan | Text |
| contract | Text |
| monthly_fee | Whole number |
| tenure_months | Whole number |
| support_tickets | Whole number |
| last_active_days | Whole number |
| churned | Whole number |
| churn_reason | Text |

If `signup_date` came in as Text, select the column, then **Column tools** > **Data type** > **Date**.

## Step 5 - Add the tenure band column

1. On the **Modeling** ribbon click **New column**.
2. A formula bar appears. Paste exactly this and press Enter:

```dax
Tenure Band =
SWITCH (
    TRUE (),
    Customers[tenure_months] <= 6, "1-6 months",
    Customers[tenure_months] <= 12, "7-12 months",
    Customers[tenure_months] <= 24, "13-24 months",
    "25+ months"
)
```

3. The new column appears in the Data pane. Select it, then **Column tools** > **Sort by column** >
   `Tenure Band` is not needed yet; the chart in Step 7 will use a manual order.

## Step 6 - Add the measures

For each measure below: **Modeling** ribbon > **New measure**, paste the DAX into the formula bar,
press Enter, then repeat. Use the name before the `=` as the measure name.

```dax
Customers = COUNTROWS ( Customers )
```

```dax
Churned Customers = CALCULATE ( [Customers], Customers[churned] = 1 )
```

```dax
Retained Customers = [Customers] - [Churned Customers]
```

```dax
Churn Rate = DIVIDE ( [Churned Customers], [Customers] )
```

```dax
MRR = SUMX ( Customers, Customers[monthly_fee] )
```

```dax
Revenue at Risk = CALCULATE ( [MRR], Customers[churned] = 1 )
```

```dax
Revenue at Risk % = DIVIDE ( [Revenue at Risk], [MRR] )
```

```dax
Average Tenure (months) = AVERAGE ( Customers[tenure_months] )
```

```dax
Retention at 6 months = DIVIDE ( CALCULATE ( [Customers], Customers[tenure_months] >= 6 ), [Customers] )
```

```dax
Retention at 12 months = DIVIDE ( CALCULATE ( [Customers], Customers[tenure_months] >= 12 ), [Customers] )
```

```dax
Retention at 24 months = DIVIDE ( CALCULATE ( [Customers], Customers[tenure_months] >= 24 ), [Customers] )
```

```dax
Churned by Reason = CALCULATE ( [Churned Customers], ALLEXCEPT ( Customers, Customers[churn_reason] ) )
```

## Step 7 - Build the four KPI cards

1. In **Visualizations**, click the **Card** icon (a box with `123`).
2. Drag `Churn Rate` from the Data pane into the **Fields** well. The card shows 28.8%.
3. With the card selected: **Format** pane (paintbrush icon) > **Callout value** > set **Display
   units** to None, **Value decimals** to 1. Under **Effects** > **Background**, set colour
   `#161B22`. Under **Callout value** > **Colour**, set `#F85149`.
4. Click an empty part of the canvas, then repeat for three more cards:

| Card | Field | Value colour |
| --- | --- | --- |
| Customers retained | `Retained Customers` | `#3FB950` |
| Revenue at risk | `Revenue at Risk` | `#D29922` |
| Average tenure | `Average Tenure (months)` | `#58A6FF` |

5. Select all four cards (click the first, then Shift-click the others) > **Format** > **Align** >
   **Distribute horizontally**, and place them across the top of the page.

## Step 8 - Build the three charts

**Chart 1 - churn by tenure band (clustered column)**

1. Click the canvas, then the **Clustered column chart** icon.
2. Drag `Tenure Band` into **X-axis** and `Churn Rate` into **Y-axis**.
3. Select the visual > **Format** > **Bars** > colour `#58A6FF`. **Title** > text:
   `Churn rate by tenure`.
4. To keep the bands in order: click the **...** on the visual > **Sort axis** > **Tenure Band** >
   **Sort ascending**.

**Chart 2 - retention curve (line chart)**

1. Click the canvas, then the **Line chart** icon.
2. Drag `tenure_months` into **X-axis**.
3. Drag `Retention at 6 months`, `Retention at 12 months` and `Retention at 24 months` into
   **Y-axis** (all three).
4. **Format** > **Lines** > colour `#3FB950`. **Title**: `Retention curve`.

Note: with a single tenure value per point, these three measures give three points, which is exactly
what the reference image shows. If you want a full curve, add a second table with months 1-24 and a
measure that filters `Customers[tenure_months] >= SELECTEDVALUE ( Months[Month] )`.

**Chart 3 - reasons (clustered bar)**

1. Click the canvas, then the **Clustered bar chart** icon.
2. Drag `churn_reason` into **Y-axis** and `Churned Customers` into **X-axis**.
3. In **Filters** pane, drag `churned` into "Filters on this visual" and set it to **is 1**.
4. **Format** > **Bars** > colour `#D29922`. **Title**: `Why customers leave`.
5. **...** > **Sort axis** > **Churned Customers** > **Sort descending**.

## Step 9 - Make it look like the reference image

1. Click an empty part of the canvas > **Format page** (paintbrush) > **Canvas background** > colour
   `#0D1117`, **Transparency** 0%.
2. For every visual: **Format** > **Effects** > **Background** `#161B22`, **Visual border** on,
   colour `#30363D`, rounded corners 8.
3. Fonts: **Format** > **Title** > colour `#E6EDF3`, text size 12. **Values** / **Axis labels** >
   colour `#8B949E`.
4. Add a **Text box** (**Insert** > **Text box**) at the top left with the title
   `Customer churn` in `#E6EDF3`, size 24, and a second line
   `Sample data · 2,400 invented subscription customers · currency: EGP per month` in `#8B949E`.

## Step 10 - Check the numbers

Compare your cards with these, which is what the data produces:

| Card | Should read |
| --- | --- |
| Churn Rate | 28.8% |
| Retained Customers | 1,708 |
| Revenue at Risk | 200,508 |
| Customers | 2,400 |
| Churned Customers | 692 |

If a card shows 100% or blank, the measure is probably being filtered by another visual on the page:
click an empty part of the canvas first, then check again.

## Step 11 - Save it

1. **File** > **Save as** > name it `customer-churn-dashboard.pbix` and save it where you keep your
   projects.
2. **File** > **Publish** only if you want it on the Power BI service; that needs a Power BI account
   and a workspace, and is not needed to have a working report file.

That is the finished report. If you change the CSV and refresh (**Home** > **Refresh**), every card
and chart recalculates.

---

## If something goes wrong

| Symptom | Fix |
| --- | --- |
| The CSV loads as one column | Delimiter is not Comma: redo **Get data** > **Text/CSV** and set it |
| `signup_date` shows as text | Select the column > **Column tools** > **Data type** > **Date** |
| "Cannot find table Customers" in a formula | The table was not renamed in Step 3 |
| A measure is not in the list | It was created while a visual was selected as a *column*, not a measure: recreate it with **New measure** |
| Charts show one flat bar | The field went into the wrong well: X-axis takes the category, Y-axis takes the measure |
