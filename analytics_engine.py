
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class SalesAnalytics:
    """Main analytics engine for sales data"""
    
    def __init__(self, transactions_path='sales_transactions.csv',
                 customers_path='customers.csv',
                 products_path='products.csv'):
        
        # Load data
        self.transactions = pd.read_csv(transactions_path, parse_dates=['transaction_date'])
        self.customers = pd.read_csv(customers_path, parse_dates=['join_date'])
        self.products = pd.read_csv(products_path)
        
        # Merge data
        self.merged_data = self.transactions.merge(
            self.customers, on='customer_id', how='left'
        ).merge(
            self.products, left_on='product', right_on='product_name', how='left'
        )
        
        # Calculate additional metrics
        self.merged_data['profit'] = self.merged_data['total_amount'] - self.merged_data['shipping_cost']
        if 'cost_price' in self.merged_data.columns:
            self.merged_data['profit'] -= self.merged_data['cost_price'] * self.merged_data['quantity']
        
        self.merged_data['profit_margin'] = (self.merged_data['profit'] / self.merged_data['total_amount']) * 100
        
    def get_summary_metrics(self):
        """Calculate key performance indicators"""
        
        total_sales = self.transactions['total_amount'].sum()
        total_transactions = len(self.transactions)
        avg_transaction_value = self.transactions['total_amount'].mean()
        total_customers = self.transactions['customer_id'].nunique()
        
        # Time-based calculations
        current_date = self.transactions['transaction_date'].max()
        last_30_days = current_date - timedelta(days=30)
        recent_sales = self.transactions[
            self.transactions['transaction_date'] > last_30_days
        ]['total_amount'].sum()
        
        # Previous period for comparison
        prev_start = last_30_days - timedelta(days=30)
        previous_sales = self.transactions[
            (self.transactions['transaction_date'] > prev_start) &
            (self.transactions['transaction_date'] <= last_30_days)
        ]['total_amount'].sum()
        
        sales_growth = ((recent_sales - previous_sales) / previous_sales * 100 
                       if previous_sales > 0 else 0)
        
        metrics = {
            'total_sales': round(total_sales, 2),
            'total_transactions': total_transactions,
            'avg_transaction_value': round(avg_transaction_value, 2),
            'total_customers': total_customers,
            'recent_sales_30d': round(recent_sales, 2),
            'sales_growth_30d': round(sales_growth, 2),
            'total_profit': round(self.merged_data['profit'].sum(), 2),
            'avg_profit_margin': round(self.merged_data['profit_margin'].mean(), 2)
        }
        
        return metrics
    
    def get_sales_trend(self, frequency='M'):
        """Get sales trend over time"""
        
        sales_trend = self.transactions.set_index('transaction_date').resample(
            frequency
        ).agg({
            'total_amount': 'sum',
            'transaction_id': 'count',
            'profit': 'sum'
        }).reset_index()
        
        sales_trend.columns = ['period', 'sales', 'transactions', 'profit']
        
        return sales_trend
    
    def get_top_performers(self, by='product', n=10):
        """Get top performers by various dimensions"""
        
        if by == 'product':
            grouped = self.transactions.groupby('product').agg({
                'total_amount': 'sum',
                'quantity': 'sum',
                'transaction_id': 'count'
            }).sort_values('total_amount', ascending=False).head(n)
            
        elif by == 'category':
            grouped = self.transactions.groupby('product_category').agg({
                'total_amount': 'sum',
                'quantity': 'sum',
                'transaction_id': 'count'
            }).sort_values('total_amount', ascending=False)
            
        elif by == 'region':
            grouped = self.transactions.groupby('region').agg({
                'total_amount': 'sum',
                'transaction_id': 'count'
            }).sort_values('total_amount', ascending=False)
            
        elif by == 'sales_agent':
            grouped = self.transactions.groupby('sales_agent').agg({
                'total_amount': 'sum',
                'transaction_id': 'count',
                'profit': 'sum'
            }).sort_values('total_amount', ascending=False).head(n)
            
        return grouped.reset_index()
    
    def get_customer_analysis(self):
        """Analyze customer segments and behavior"""
        
        # Customer segmentation by value
        customer_value = self.transactions.groupby('customer_id').agg({
            'total_amount': 'sum',
            'transaction_id': 'count'
        }).reset_index()
        
        customer_value.columns = ['customer_id', 'total_spent', 'transaction_count']
        
        # Merge with customer data
        customer_analysis = customer_value.merge(
            self.customers, on='customer_id', how='left'
        )
        
        # RFM Analysis
        max_date = self.transactions['transaction_date'].max()
        
        rfm = self.transactions.groupby('customer_id').agg({
            'transaction_date': lambda x: (max_date - x.max()).days,  # Recency
            'transaction_id': 'count',  # Frequency
            'total_amount': 'sum'  # Monetary
        }).reset_index()
        
        rfm.columns = ['customer_id', 'recency', 'frequency', 'monetary']
        
        # Create RFM segments
        rfm['r_quartile'] = pd.qcut(rfm['recency'], 4, labels=['4', '3', '2', '1'])
        rfm['f_quartile'] = pd.qcut(rfm['frequency'].rank(method='first'), 4, labels=['1', '2', '3', '4'])
        rfm['m_quartile'] = pd.qcut(rfm['monetary'], 4, labels=['1', '2', '3', '4'])
        
        rfm['rfm_score'] = rfm['r_quartile'].astype(str) + rfm['f_quartile'].astype(str) + rfm['m_quartile'].astype(str)
        
        return customer_analysis, rfm
    
    def get_product_performance(self):
        """Analyze product performance"""
        
        product_perf = self.merged_data.groupby(['product_category', 'product']).agg({
            'total_amount': 'sum',
            'quantity': 'sum',
            'profit': 'sum',
            'transaction_id': 'count'
        }).reset_index()
        
        # Calculate metrics
        product_perf['avg_price'] = product_perf['total_amount'] / product_perf['quantity']
        product_perf['profit_margin'] = (product_perf['profit'] / product_perf['total_amount']) * 100
        
        return product_perf
    
    def get_geographic_analysis(self):
        """Analyze sales by geography"""
        
        geo_analysis = self.transactions.groupby(['region', 'country']).agg({
            'total_amount': 'sum',
            'transaction_id': 'count',
            'profit': 'sum'
        }).reset_index()
        
        return geo_analysis
    
    def get_time_analysis(self):
        """Analyze sales patterns by time"""
        
        # Sales by day of week
        sales_by_dow = self.transactions.groupby('day_of_week').agg({
            'total_amount': 'sum',
            'transaction_id': 'count'
        }).reset_index()
        
        # Sales by month
        sales_by_month = self.transactions.groupby(['year', 'month', 'month_name']).agg({
            'total_amount': 'sum',
            'transaction_id': 'count'
        }).reset_index()
        
        return sales_by_dow, sales_by_month
