# Supply chain delivery and profit analysis

I wanted a project that looks like real work for a data or BI role, so I took a public dataset of a sports and outdoors distributor's orders and tried to answer one question: why are so many deliveries late, and where are we losing money?

I'm still learning Python. I used Claude to help write the cleaning and modelling scripts, and I built the Power BI report myself and worked through the results.

![Overview page](dashboard/overview.png)

![Delivery performance page](dashboard/delivery.png)

The Power BI file is in `dashboard/` and includes a copy of the data.

## What I found

- First Class shipping is late every time. It promises 1 day and takes 2 (26,513 order lines, all late).
- Second Class is late 79.8% of the time, Same Day 47.9%, and Standard Class 39.8%. So the faster options are the ones that fail, which looks like a problem with the promises, not the trucks.
- Same Day has a noon cut-off. Orders placed before 12:00 were never late (4,628 lines). Orders from 12:00 on were always late (4,223 lines). This is up to September 2017.
- Region makes no difference. The late rate is between 56.8% and 57.7% in all five markets.
- About 18.7% of order lines lose money, and it's about the same in every department. Discounts don't explain it: 18.4% of undiscounted lines lose money, against 19.0% for lines with 20% or more off.
- Overall: 36.78M in sales, 3.97M in profit, a 10.8% margin, and 57.3% of delivered lines arrive late.

If I were advising the company, I'd start by fixing the First Class promise and making the Same Day cut-off clear at checkout. The loss-making lines need a closer look, since discounts and location don't explain them.

## The late-delivery model

I trained a gradient boosting model (scikit-learn) to predict whether an order line will be late. It only uses information that is known when the order is placed. Things like actual shipping days or delivery status would give the answer away, so I left them out. I trained on orders before April 2017 and tested on April to September 2017.

| Model | Accuracy | ROC-AUC |
|---|---|---|
| Always guess "late" | 0.570 | 0.500 |
| Shipping mode only | 0.696 | 0.743 |
| All order-time features | 0.724 | 0.775 |

Shipping mode does almost all the work. The only other feature that matters is the hour of the order, which comes from the Same Day cut-off. Market, region, department, price and discount add close to nothing. So I wouldn't oversell this model: lateness in this data follows a few rules.

## About the data

The dataset is DataCo Smart Supply Chain (it's on Kaggle and Mendeley Data). It isn't in this repo because it's too big, so download `DataCoSupplyChainDataset.csv` and put it in `data/`. It has 180,519 order lines from 65,752 orders, January 2015 to January 2018.

Some things I decided or noticed:

- I removed the personal data (emails, names, passwords, addresses) and a few empty or duplicated columns.
- Cancelled shipments are left out of all lateness numbers, because they can't be on time or late.
- The product categories don't match the products (a "Perfect Rip Deck" is filed under Cleats, for example), so I used departments instead.
- From October 2017 each order has only one item, where before it was about three. Sales look like they collapse after that, but I think it's a quirk of the data, so my monthly chart stops at September 2017.
- These results are about this dataset only, not supply chains in general.

## How it's put together

The data is split into a star schema: one fact table of order lines and four dimension tables (customer, product, location, date). The SQL uses joins, CTEs and window functions, and it runs on both DuckDB and PostgreSQL.

```
notebooks/01_clean_and_model.py   cleans the raw file and builds the tables
sql/01_schema.sql                 PostgreSQL table definitions
sql/02_analysis.sql               six queries, one per business question
scripts/02_load_to_supabase.py    loads the tables into Supabase
scripts/03_run_analysis.py        runs the SQL locally and saves results to reports/
scripts/04_train_model.py         trains and tests the model
dashboard/                        Power BI file and screenshots
```

To run it:

```
pip install pandas duckdb psycopg2-binary scikit-learn
python notebooks/01_clean_and_model.py
python scripts/03_run_analysis.py
python scripts/04_train_model.py
```

Tools: Python, SQL, PostgreSQL, DuckDB, Supabase, Power BI, Git.

## Still to do

I've created the tables in Supabase but haven't loaded the data yet, so everything currently runs locally. Connecting Power BI to Supabase is the next step, and after that I want to add a third dashboard page on the loss-making lines.

Sinazo - [GitHub](https://github.com/Sinazo-Mighty)
