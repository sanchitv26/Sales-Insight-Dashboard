
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

class SalesVisualizations:
    """Create visualizations for sales data"""
    
    def __init__(self, analytics_engine):
        self.analytics = analytics_engine
        self.color_sequence = px.colors.qualitative.Set3
    
    def create_summary_cards(self, metrics):
        """Create summary metric cards"""
        
        fig = make_subplots(
            rows=2, cols=4,
            subplot_titles=('Total Sales', 'Total Transactions', 'Avg Transaction Value', 'Total Customers',
                          'Recent Sales (30d)', 'Sales Growth (30d)', 'Total Profit', 'Avg Profit Margin'),
            specs=[[{'type': 'indicator'}, {'type': 'indicator'}, {'type': 'indicator'}, {'type': 'indicator'}],
                  [{'type': 'indicator'}, {'type': 'indicator'}, {'type': 'indicator'}, {'type': 'indicator'}]]
        )
        
        # Card 1: Total Sales
        fig.add_trace(
            go.Indicator(
                mode="number",
                value=metrics['total_sales'],
                number={'prefix': "$", 'valueformat': ",.0f"},
                title={"text": "Total Sales"}
            ),
            row=1, col=1
        )
        
        # Card 2: Total Transactions
        fig.add_trace(
            go.Indicator(
                mode="number",
                value=metrics['total_transactions'],
                number={'valueformat': ",.0f"},
                title={"text": "Total Transactions"}
            ),
            row=1, col=2
        )
        
        # Card 3: Avg Transaction Value
        fig.add_trace(
            go.Indicator(
                mode="number",
                value=metrics['avg_transaction_value'],
                number={'prefix': "$", 'valueformat': ",.0f"},
                title={"text": "Avg Transaction Value"}
            ),
            row=1, col=3
        )
        
        # Card 4: Total Customers
        fig.add_trace(
            go.Indicator(
                mode="number",
                value=metrics['total_customers'],
                number={'valueformat': ",.0f"},
                title={"text": "Total Customers"}
            ),
            row=1, col=4
        )
        
        # Card 5: Recent Sales
        fig.add_trace(
            go.Indicator(
                mode="number",
                value=metrics['recent_sales_30d'],
                number={'prefix': "$", 'valueformat': ",.0f"},
                title={"text": "Recent Sales (30d)"}
            ),
            row=2, col=1
        )
        
        # Card 6: Sales Growth
        fig.add_trace(
            go.Indicator(
                mode="number+delta",
                value=metrics['sales_growth_30d'],
                number={'suffix': "%", 'valueformat': ".1f"},
                delta={'reference': 0},
                title={"text": "Sales Growth (30d)"}
            ),
            row=2, col=2
        )
        
        # Card 7: Total Profit
        fig.add_trace(
            go.Indicator(
                mode="number",
                value=metrics['total_profit'],
                number={'prefix': "$", 'valueformat': ",.0f"},
                title={"text": "Total Profit"}
            ),
            row=2, col=3
        )
        
        # Card 8: Avg Profit Margin
        fig.add_trace(
            go.Indicator(
                mode="number",
                value=metrics['avg_profit_margin'],
                number={'suffix': "%", 'valueformat': ".1f"},
                title={"text": "Avg Profit Margin"}
            ),
            row=2, col=4
        )
        
        fig.update_layout(
            height=400,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
    
    def create_sales_trend_chart(self, frequency='M'):
        """Create sales trend over time"""
        
        trend_data = self.analytics.get_sales_trend(frequency)
        
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Sales Trend Over Time', 'Transactions Trend'),
            vertical_spacing=0.15
        )
        
        # Sales trend
        fig.add_trace(
            go.Scatter(
                x=trend_data['period'],
                y=trend_data['sales'],
                mode='lines+markers',
                name='Sales',
                line=dict(color=self.color_sequence[0], width=3),
                fill='tozeroy',
                fillcolor='rgba(91, 187, 71, 0.1)'
            ),
            row=1, col=1
        )
        
        # Transactions trend
        fig.add_trace(
            go.Bar(
                x=trend_data['period'],
                y=trend_data['transactions'],
                name='Transactions',
                marker_color=self.color_sequence[1]
            ),
            row=2, col=1
        )
        
        fig.update_xaxes(title_text="Date", row=2, col=1)
        fig.update_yaxes(title_text="Sales ($)", row=1, col=1)
        fig.update_yaxes(title_text="Number of Transactions", row=2, col=1)
        
        fig.update_layout(
            height=600,
            showlegend=True,
            template='plotly_white'
        )
        
        return fig
    
    def create_top_performers_chart(self, by='product', n=10):
        """Create chart for top performers"""
        
        data = self.analytics.get_top_performers(by, n)
        
        if by == 'product':
            title = f'Top {n} Products by Sales'
            x_col = 'product'
        elif by == 'category':
            title = 'Sales by Product Category'
            x_col = 'product_category'
        elif by == 'region':
            title = 'Sales by Region'
            x_col = 'region'
        elif by == 'sales_agent':
            title = f'Top {n} Sales Agents'
            x_col = 'sales_agent'
        
        fig = px.bar(
            data,
            x='total_amount',
            y=x_col,
            orientation='h',
            title=title,
            color='total_amount',
            color_continuous_scale='Viridis',
            text='total_amount'
        )
        
        fig.update_traces(
            texttemplate='$%{text:,.0f}',
            textposition='outside'
        )
        
        fig.update_layout(
            xaxis_title="Sales ($)",
            yaxis_title="",
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    def create_geographic_map(self):
        """Create geographic sales map"""
        
        geo_data = self.analytics.get_geographic_analysis()
        
        # Create bubble map
        fig = px.scatter_geo(
            geo_data,
            locations="country",
            locationmode='country names',
            size="total_amount",
            color="region",
            hover_name="country",
            hover_data={
                "total_amount": ':.0f',
                "transaction_id": True,
                "region": True
            },
            projection="natural earth",
            title="Sales by Geography",
            size_max=50
        )
        
        fig.update_layout(
            height=500,
            template='plotly_white'
        )
        
        return fig
    
    def create_product_performance_chart(self):
        """Create product performance visualization"""
        
        product_data = self.analytics.get_product_performance()
        
        # Create bubble chart: Sales vs Profit Margin
        fig = px.scatter(
            product_data,
            x="total_amount",
            y="profit_margin",
            size="quantity",
            color="product_category",
            hover_name="product",
            hover_data={
                "total_amount": ':.0f',
                "profit_margin": ':.1f',
                "quantity": ':.0f'
            },
            title="Product Performance: Sales vs Profit Margin",
            size_max=60
        )
        
        fig.update_layout(
            xaxis_title="Total Sales ($)",
            yaxis_title="Profit Margin (%)",
            height=500,
            template='plotly_white'
        )
        
        return fig
    
    def create_customer_segmentation_chart(self):
        """Create customer segmentation visualization"""
        
        _, rfm_data = self.analytics.get_customer_analysis()
        
        # Create RFM segmentation visualization
        fig = px.treemap(
            rfm_data,
            path=[px.Constant("All Customers"), 'r_quartile', 'f_quartile', 'm_quartile'],
            values='monetary',
            color='recency',
            color_continuous_scale='RdBu',
            hover_data=['frequency', 'monetary'],
            title="Customer Segmentation (RFM Analysis)"
        )
        
        fig.update_layout(
            height=500,
            template='plotly_white'
        )
        
        return fig
    
    def create_time_analysis_charts(self):
        """Create time-based analysis charts"""
        
        sales_by_dow, sales_by_month = self.analytics.get_time_analysis()
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('Sales by Day of Week', 'Monthly Sales Trend'),
            specs=[[{'type': 'bar'}, {'type': 'line'}]]
        )
        
        # Day of week sales
        fig.add_trace(
            go.Bar(
                x=sales_by_dow['day_of_week'],
                y=sales_by_dow['total_amount'],
                marker_color=self.color_sequence[2],
                name='Sales by Day'
            ),
            row=1, col=1
        )
        
        # Monthly sales
        sales_by_month['period'] = sales_by_month['month_name'] + ' ' + sales_by_month['year'].astype(str)
        fig.add_trace(
            go.Scatter(
                x=sales_by_month['period'],
                y=sales_by_month['total_amount'],
                mode='lines+markers',
                line=dict(color=self.color_sequence[0], width=3),
                name='Monthly Sales'
            ),
            row=1, col=2
        )
        
        fig.update_xaxes(title_text="Day of Week", row=1, col=1)
        fig.update_xaxes(title_text="Month", row=1, col=2)
        fig.update_yaxes(title_text="Sales ($)", row=1, col=1)
        fig.update_yaxes(title_text="Sales ($)", row=1, col=2)
        
        fig.update_layout(
            height=400,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
