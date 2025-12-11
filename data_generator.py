
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

class SalesDataGenerator:
    """Generate realistic sales data for the dashboard"""
    
    def __init__(self, seed=42):
        np.random.seed(seed)
        random.seed(seed)
        
        # Define constants
        self.products = {
            'Electronics': ['Laptop', 'Smartphone', 'Tablet', 'Headphones', 'Smartwatch', 
                          'Monitor', 'Keyboard', 'Mouse', 'Speaker', 'Camera'],
            'Fashion': ['T-Shirt', 'Jeans', 'Jacket', 'Shoes', 'Dress', 'Hat', 'Bag', 'Watch'],
            'Home': ['Sofa', 'Lamp', 'Chair', 'Table', 'Bed', 'Pillow', 'Rug', 'Cookware'],
            'Books': ['Novel', 'Textbook', 'Cookbook', 'Magazine', 'Journal']
        }
        
        self.regions = ['North America', 'Europe', 'Asia Pacific', 'Latin America', 'Middle East']
        self.countries = {
            'North America': ['USA', 'Canada', 'Mexico'],
            'Europe': ['UK', 'Germany', 'France', 'Italy', 'Spain'],
            'Asia Pacific': ['China', 'Japan', 'India', 'Australia', 'South Korea'],
            'Latin America': ['Brazil', 'Argentina', 'Chile'],
            'Middle East': ['UAE', 'Saudi Arabia', 'Qatar']
        }
        
        self.customers = [f'CUST{str(i).zfill(5)}' for i in range(1, 501)]
        self.sales_agents = [f'SA{str(i).zfill(3)}' for i in range(1, 21)]
        
    def generate_transactions(self, n_transactions=10000, start_date='2023-01-01', end_date='2024-01-01'):
        """Generate sales transactions"""
        
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        date_range = (end - start).days
        
        transactions = []
        
        for _ in range(n_transactions):
            # Random date within range
            random_days = random.randint(0, date_range)
            transaction_date = start + timedelta(days=random_days)
            
            # Select random product category and product
            category = random.choice(list(self.products.keys()))
            product = random.choice(self.products[category])
            
            # Generate realistic prices based on product
            base_prices = {
                'Laptop': 800, 'Smartphone': 600, 'Tablet': 400, 'Headphones': 150,
                'Smartwatch': 250, 'Monitor': 300, 'Keyboard': 80, 'Mouse': 40,
                'Speaker': 120, 'Camera': 500, 'T-Shirt': 25, 'Jeans': 60,
                'Jacket': 120, 'Shoes': 90, 'Dress': 80, 'Hat': 30, 'Bag': 70,
                'Watch': 150, 'Sofa': 800, 'Lamp': 60, 'Chair': 120, 'Table': 200,
                'Bed': 500, 'Pillow': 40, 'Rug': 150, 'Cookware': 180, 'Novel': 15,
                'Textbook': 80, 'Cookbook': 25, 'Magazine': 8, 'Journal': 12
            }
            
            unit_price = base_prices.get(product, 100) * np.random.uniform(0.8, 1.2)
            quantity = random.randint(1, 5)
            
            # Apply discounts randomly
            discount = 0
            if random.random() > 0.7:  # 30% chance of discount
                discount = random.choice([5, 10, 15, 20])
            
            # Calculate final amount
            subtotal = unit_price * quantity
            discount_amount = subtotal * (discount / 100)
            total_amount = subtotal - discount_amount
            
            # Select region and country
            region = random.choice(self.regions)
            country = random.choice(self.countries[region])
            
            transaction = {
                'transaction_id': f'TXN{str(_+1).zfill(6)}',
                'transaction_date': transaction_date,
                'customer_id': random.choice(self.customers),
                'product_category': category,
                'product': product,
                'unit_price': round(unit_price, 2),
                'quantity': quantity,
                'discount_percent': discount,
                'discount_amount': round(discount_amount, 2),
                'total_amount': round(total_amount, 2),
                'region': region,
                'country': country,
                'sales_agent': random.choice(self.sales_agents),
                'payment_method': random.choice(['Credit Card', 'PayPal', 'Bank Transfer', 'Cash']),
                'shipping_cost': round(random.uniform(5, 50), 2),
                'order_status': random.choices(
                    ['Delivered', 'Processing', 'Shipped', 'Cancelled'],
                    weights=[0.7, 0.1, 0.15, 0.05]
                )[0]
            }
            
            transactions.append(transaction)
        
        df = pd.DataFrame(transactions)
        df['transaction_date'] = pd.to_datetime(df['transaction_date'])
        df['month'] = df['transaction_date'].dt.month
        df['year'] = df['transaction_date'].dt.year
        df['quarter'] = df['transaction_date'].dt.quarter
        df['day_of_week'] = df['transaction_date'].dt.day_name()
        df['month_name'] = df['transaction_date'].dt.strftime('%B')
        
        return df
    
    def generate_customers(self):
        """Generate customer demographic data"""
        customers = []
        
        for cust_id in self.customers:
            customer = {
                'customer_id': cust_id,
                'customer_name': f'Customer {cust_id[-3:]}',
                'join_date': datetime(2022, 1, 1) + timedelta(days=random.randint(0, 730)),
                'customer_segment': random.choices(
                    ['Premium', 'Regular', 'New'],
                    weights=[0.2, 0.6, 0.2]
                )[0],
                'region': random.choice(self.regions),
                'country': random.choice(list(self.countries.values())[0]),
                'lifetime_value': round(random.uniform(500, 10000), 2)
            }
            customers.append(customer)
        
        return pd.DataFrame(customers)
    
    def generate_products(self):
        """Generate product information"""
        products = []
        
        for category, items in self.products.items():
            for product in items:
                products.append({
                    'product_id': f'PROD{str(len(products)+1).zfill(4)}',
                    'product_name': product,
                    'category': category,
                    'cost_price': round(random.uniform(20, 400), 2),
                    'stock_quantity': random.randint(10, 500),
                    'supplier': f'Supplier {random.randint(1, 10)}'
                })
        
        return pd.DataFrame(products)

# Generate and save sample data
if __name__ == "__main__":
    generator = SalesDataGenerator()
    
    # Generate datasets
    print("Generating sales data...")
    transactions_df = generator.generate_transactions(5000)
    customers_df = generator.generate_customers()
    products_df = generator.generate_products()
    
    # Save to CSV
    transactions_df.to_csv('sales_transactions.csv', index=False)
    customers_df.to_csv('customers.csv', index=False)
    products_df.to_csv('products.csv', index=False)
    
    print(f"Generated {len(transactions_df)} transactions")
    print(f"Generated {len(customers_df)} customers")
    print(f"Generated {len(products_df)} products")
    print("Data saved to CSV files!")
