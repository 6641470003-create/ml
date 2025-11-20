"""Generate synthetic sales dataset for Price Optimization project.

Output CSV: data/synthetic_sales.csv
Columns:
- date (YYYY-MM-DD)
- sku (string)
- category (string)
- price (float)
- units_sold (int)
- revenue (float)
- cost (float)
- promo (0/1)
- competitor_price (float)
- stock (int)
- holiday (0/1)

Run:
    python src/generate_synthetic.py --n_skus 10 --days 365 --out data/synthetic_sales.csv
"""
import argparse
import numpy as np
import pandas as pd
from datetime import datetime, timedelta


def generate(n_skus=10, days=365, start_date='2024-01-01', seed=42):
    np.random.seed(seed)
    start = datetime.fromisoformat(start_date)
    rows = []
    categories = ['A','B','C']
    for sku_id in range(1, n_skus+1):
        sku = f'SKU{sku_id:03d}'
        category = np.random.choice(categories)
        base_price = round(np.random.uniform(10,200),2)
        cost = round(base_price * np.random.uniform(0.4,0.8),2)
        season_phase = np.random.uniform(0,2*np.pi)
        for d in range(days):
            date = (start + timedelta(days=d)).date()
            # weekly seasonality (higher on weekends)
            weekday = date.weekday()
            week_season = 1.0 + 0.1 * (1 if weekday>=5 else 0)
            # monthly/seasonal effect
            month = date.month
            month_season = 1.0 + 0.2 * np.sin(2*np.pi*(d/30.0) + season_phase)
            # random promotions
            promo = 1 if np.random.rand() < 0.05 else 0
            promo_effect = 0.6 if promo else 1.0
            # competitor price (around base price)
            competitor_price = round(base_price * np.random.uniform(0.85,1.15),2)
            # current price: sometimes discounted or increased
            price_noise = np.random.normal(0, base_price*0.02)
            price = round(base_price * (1 - 0.05*promo) + price_noise,2)
            # demand model (synthetic): baseline demand decreases with price
            price_elasticity = -1.5 + np.random.normal(0,0.2)
            # baseline quantity depends on category
            cat_factor = {'A':1.0,'B':0.7,'C':0.4}[category]
            baseline_qty = 50 * cat_factor
            demand = baseline_qty * week_season * month_season * promo_effect * (price/ (base_price+1))**price_elasticity
            # add noise and ensure non-negative
            units_sold = max(0, int(np.round(demand + np.random.normal(0,5))))
            revenue = round(units_sold * price,2)
            stock = max(0, int(200 + np.random.randint(-20,20)))
            rows.append({
                'date': date.isoformat(),
                'sku': sku,
                'category': category,
                'price': price,
                'units_sold': units_sold,
                'revenue': revenue,
                'cost': cost,
                'promo': promo,
                'competitor_price': competitor_price,
                'stock': stock,
                'holiday': 1 if month in (1,12) and np.random.rand()<0.3 else 0
            })
    df = pd.DataFrame(rows)
    return df


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--n_skus', type=int, default=10)
    parser.add_argument('--days', type=int, default=365)
    parser.add_argument('--start_date', type=str, default='2024-01-01')
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--out', type=str, default='data/synthetic_sales.csv')
    args = parser.parse_args()
    df = generate(n_skus=args.n_skus, days=args.days, start_date=args.start_date, seed=args.seed)
    # ensure data folder exists
    import os
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    df.to_csv(args.out, index=False)
    print(f'Synthetic dataset saved to {args.out} (rows={len(df)})')
