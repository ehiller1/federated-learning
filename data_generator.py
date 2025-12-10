import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import json
import os

np.random.seed(42)

class RetailDataGenerator:
    """Generate realistic retail sales data for federated learning"""
    
    def __init__(self):
        self.retailers = [
            {"name": "RetailChain_A", "region": "Northeast", "stores": 15, "seasonality_offset": 0},
            {"name": "RetailChain_B", "region": "Southeast", "stores": 12, "seasonality_offset": np.pi/4},
            {"name": "RetailChain_C", "region": "Midwest", "stores": 18, "seasonality_offset": np.pi/2},
            {"name": "RetailChain_D", "region": "West", "seasonality_offset": 3*np.pi/4, "stores": 10},
            {"name": "RetailChain_E", "region": "Southwest", "stores": 14, "seasonality_offset": np.pi},
        ]
        
        # Shared SKUs (60% overlap)
        self.shared_skus = [f"SKU_SHARED_{i:03d}" for i in range(30)]
        
        # Unique SKUs per retailer (40% unique)
        self.unique_skus = {
            retailer["name"]: [f"SKU_{retailer['name']}_{i:03d}" for i in range(20)]
            for retailer in self.retailers
        }
        
        # Generate 365 days of data
        self.start_date = datetime(2024, 1, 1)
        self.num_days = 365
        
    def generate_weather_index(self, day, region_offset):
        """Generate simulated weather index (0-100) with regional seasonality"""
        # Base seasonal pattern
        day_of_year = day % 365
        seasonal = 50 + 30 * np.sin(2 * np.pi * day_of_year / 365 + region_offset)
        
        # Add some randomness
        noise = np.random.normal(0, 10)
        weather = np.clip(seasonal + noise, 0, 100)
        return weather
    
    def is_holiday(self, date):
        """Check if date is a major holiday"""
        holidays = [
            (1, 1),   # New Year's Day
            (2, 14),  # Valentine's Day
            (7, 4),   # Independence Day
            (10, 31), # Halloween
            (11, 24), # Thanksgiving (approx)
            (12, 25), # Christmas
        ]
        return (date.month, date.day) in holidays
    
    def is_event_week(self, date):
        """Check if week has major shopping events"""
        # Black Friday (last week of November)
        # Back to school (mid-August)
        # Spring sale (mid-March)
        event_weeks = [
            (3, 15), (8, 15), (11, 24), (12, 20)
        ]
        for month, day in event_weeks:
            event_date = datetime(date.year, month, day)
            if abs((date - event_date).days) <= 3:
                return True
        return False
    
    def generate_base_demand(self, sku, day, weather, is_shared=True):
        """Generate base demand for an SKU"""
        # Base demand varies by SKU
        sku_hash = hash(sku) % 100
        base = 50 + sku_hash
        
        # Seasonal variation
        day_of_year = day % 365
        seasonal_factor = 1 + 0.3 * np.sin(2 * np.pi * day_of_year / 365)
        
        # Weather influence (some products sell better in certain weather)
        weather_factor = 1 + 0.2 * (weather - 50) / 50
        
        # Shared SKUs have more stable demand
        volatility = 0.15 if is_shared else 0.25
        noise = np.random.normal(1, volatility)
        
        demand = base * seasonal_factor * weather_factor * noise
        return max(0, demand)
    
    def generate_retailer_data(self, retailer_info, retailer_idx):
        """Generate complete dataset for one retailer"""
        data = []
        name = retailer_info["name"]
        stores = retailer_info["stores"]
        seasonality_offset = retailer_info["seasonality_offset"]
        
        # Combine shared and unique SKUs
        all_skus = self.shared_skus + self.unique_skus[name]
        
        # Supply shock simulation (affects only RetailChain_C on days 180-200)
        supply_shock_days = range(180, 201) if retailer_idx == 2 else []
        
        for day in range(self.num_days):
            date = self.start_date + timedelta(days=day)
            weather = self.generate_weather_index(day, seasonality_offset)
            is_holiday_today = self.is_holiday(date)
            is_event = self.is_event_week(date)
            
            # Generate data for each store and SKU
            for store_id in range(stores):
                # Randomly select subset of SKUs per store per day
                active_skus = np.random.choice(all_skus, size=min(30, len(all_skus)), replace=False)
                
                for sku in active_skus:
                    is_shared = sku in self.shared_skus
                    
                    # Base demand
                    demand = self.generate_base_demand(sku, day, weather, is_shared)
                    
                    # Price (with occasional promotions)
                    base_price = 10 + (hash(sku) % 50)
                    is_promo = np.random.random() < 0.15  # 15% promo rate
                    price = base_price * (0.8 if is_promo else 1.0)
                    
                    # Promo boost
                    if is_promo:
                        demand *= 1.4
                    
                    # Holiday boost
                    if is_holiday_today:
                        demand *= 1.5
                    
                    # Event week boost (larger)
                    if is_event:
                        demand *= 2.0
                    
                    # Supply shock impact
                    if day in supply_shock_days:
                        demand *= 0.6  # Reduced stock
                    
                    # Calculate next week demand (label)
                    next_week_demands = []
                    for future_day in range(day + 1, min(day + 8, self.num_days)):
                        future_date = self.start_date + timedelta(days=future_day)
                        future_weather = self.generate_weather_index(future_day, seasonality_offset)
                        future_demand = self.generate_base_demand(sku, future_day, future_weather, is_shared)
                        
                        # Apply future events
                        if self.is_holiday(future_date):
                            future_demand *= 1.5
                        if self.is_event_week(future_date):
                            future_demand *= 2.0
                        if future_day in supply_shock_days:
                            future_demand *= 0.6
                            
                        next_week_demands.append(future_demand)
                    
                    next_week_avg = np.mean(next_week_demands) if next_week_demands else demand
                    
                    data.append({
                        'date': date.strftime('%Y-%m-%d'),
                        'day_index': day,
                        'store_id': store_id,
                        'sku': sku,
                        'sales': int(demand),
                        'price': round(price, 2),
                        'is_promo': int(is_promo),
                        'weather_index': round(weather, 1),
                        'is_holiday': int(is_holiday_today),
                        'is_event_week': int(is_event),
                        'next_week_demand': int(next_week_avg),
                        'is_shared_sku': int(is_shared),
                    })
        
        return pd.DataFrame(data)
    
    def generate_all_data(self, output_dir='data'):
        """Generate data for all retailers and save to files"""
        os.makedirs(output_dir, exist_ok=True)
        
        stats = {
            'retailers': [],
            'total_records': 0,
            'shared_skus': len(self.shared_skus),
            'date_range': f"{self.start_date.strftime('%Y-%m-%d')} to {(self.start_date + timedelta(days=self.num_days-1)).strftime('%Y-%m-%d')}"
        }
        
        for idx, retailer in enumerate(self.retailers):
            print(f"Generating data for {retailer['name']}...")
            df = self.generate_retailer_data(retailer, idx)
            
            # Save to CSV
            filename = f"{output_dir}/{retailer['name']}.csv"
            df.to_csv(filename, index=False)
            
            stats['retailers'].append({
                'name': retailer['name'],
                'region': retailer['region'],
                'stores': retailer['stores'],
                'records': len(df),
                'unique_skus': len(df['sku'].unique()),
                'avg_daily_sales': round(df['sales'].mean(), 2),
                'promo_rate': round(df['is_promo'].mean() * 100, 2),
            })
            stats['total_records'] += len(df)
            
            print(f"  ✓ Generated {len(df):,} records for {retailer['name']}")
            print(f"  ✓ {len(df['sku'].unique())} unique SKUs")
            print(f"  ✓ Average daily sales: {df['sales'].mean():.2f}")
        
        # Save metadata
        with open(f"{output_dir}/metadata.json", 'w') as f:
            json.dump(stats, f, indent=2)
        
        print(f"\n✅ Data generation complete!")
        print(f"📊 Total records: {stats['total_records']:,}")
        print(f"📁 Files saved to: {output_dir}/")
        
        return stats

if __name__ == "__main__":
    generator = RetailDataGenerator()
    stats = generator.generate_all_data()
    
    # Print summary
    print("\n" + "="*60)
    print("RETAIL FEDERATED LEARNING DATA SUMMARY")
    print("="*60)
    for retailer in stats['retailers']:
        print(f"\n{retailer['name']} ({retailer['region']})")
        print(f"  Stores: {retailer['stores']}")
        print(f"  Records: {retailer['records']:,}")
        print(f"  Unique SKUs: {retailer['unique_skus']}")
        print(f"  Avg Daily Sales: {retailer['avg_daily_sales']}")
        print(f"  Promo Rate: {retailer['promo_rate']}%")
