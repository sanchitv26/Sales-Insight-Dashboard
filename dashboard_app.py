import dash
from dash import dcc, html, Input, Output, State
import dash_bootstrap_components as dbc
import pandas as pd
import os

# Import the analytics engine and visualizations
try:
    from analytics_engine import SalesAnalytics
    from visualizations import SalesVisualizations
except ImportError:
    # Create minimal versions if modules don't exist
    print("Analytics modules not found. Creating placeholder functions...")
    
    class SalesAnalytics:
        def __init__(self, transactions_path='sales_transactions.csv',
                     customers_path='customers.csv',
                     products_path='products.csv'):
            self.transactions = pd.read_csv(transactions_path, parse_dates=['transaction_date'])
            self.customers = pd.read_csv(customers_path, parse_dates=['join_date'])
            self.products = pd.read_csv(products_path)
    
    class SalesVisualizations:
        def __init__(self, analytics_engine):
            self.analytics = analytics_engine
        
        def create_summary_cards(self, metrics):
            import plotly.graph_objects as go
            from plotly.subplots import make_subplots
            
            fig = make_subplots(
                rows=2, cols=4,
                subplot_titles=('Total Sales', 'Total Transactions', 'Avg Transaction Value', 'Total Customers',
                              'Recent Sales (30d)', 'Sales Growth (30d)', 'Total Profit', 'Avg Profit Margin'),
                specs=[[{'type': 'indicator'}, {'type': 'indicator'}, {'type': 'indicator'}, {'type': 'indicator'}],
                      [{'type': 'indicator'}, {'type': 'indicator'}, {'type': 'indicator'}, {'type': 'indicator'}]]
            )
            
            fig.add_trace(go.Indicator(mode="number", value=100000, title={"text": "Total Sales"}), row=1, col=1)
            fig.add_trace(go.Indicator(mode="number", value=5000, title={"text": "Total Transactions"}), row=1, col=2)
            fig.add_trace(go.Indicator(mode="number", value=250, title={"text": "Avg Transaction Value"}), row=1, col=3)
            fig.add_trace(go.Indicator(mode="number", value=500, title={"text": "Total Customers"}), row=1, col=4)
            
            fig.update_layout(height=400, showlegend=False, template='plotly_white')
            return fig

class SalesDashboardApp:
    """Interactive web dashboard for sales insights"""
    
    def __init__(self):
        # Check if data files exist, generate if not
        if not os.path.exists('sales_transactions.csv'):
            print("Generating sample data...")
            self.generate_sample_data()
        
        self.analytics = SalesAnalytics()
        self.visualizer = SalesVisualizations(self.analytics)
        
        # Initialize Dash app
        self.app = dash.Dash(
            __name__,
            external_stylesheets=[dbc.themes.BOOTSTRAP],
            suppress_callback_exceptions=True
        )
        
        self.app.title = "Sales Insights Dashboard"
        self.app.layout = self.create_layout()
        self.register_callbacks()
    
    def generate_sample_data(self):
        """Generate sample data if files don't exist"""
        import numpy as np
        from datetime import datetime, timedelta
        
        # Generate sample transactions
        np.random.seed(42)
        n_transactions = 5000
        
        products = ['Laptop', 'Smartphone', 'Tablet', 'Headphones', 'Smartwatch']
        categories = ['Electronics', 'Fashion', 'Home', 'Books']
        regions = ['North America', 'Europe', 'Asia Pacific', 'Latin America']
        
        dates = [datetime(2023, 1, 1) + timedelta(days=np.random.randint(0, 365)) for _ in range(n_transactions)]
        
        transactions = pd.DataFrame({
            'transaction_id': [f'TXN{str(i+1).zfill(6)}' for i in range(n_transactions)],
            'transaction_date': dates,
            'customer_id': [f'CUST{str(np.random.randint(1, 501)).zfill(5)}' for _ in range(n_transactions)],
            'product_category': np.random.choice(categories, n_transactions),
            'product': np.random.choice(products, n_transactions),
            'unit_price': np.random.uniform(50, 1000, n_transactions).round(2),
            'quantity': np.random.randint(1, 5, n_transactions),
            'total_amount': np.random.uniform(100, 2000, n_transactions).round(2),
            'region': np.random.choice(regions, n_transactions),
            'country': np.random.choice(['USA', 'UK', 'Germany', 'Japan', 'Australia'], n_transactions),
            'sales_agent': [f'SA{str(np.random.randint(1, 21)).zfill(3)}' for _ in range(n_transactions)],
            'profit': np.random.uniform(10, 500, n_transactions).round(2)
        })
        
        # Save to CSV
        transactions.to_csv('sales_transactions.csv', index=False)
        
        # Create minimal customer and product files
        customers = pd.DataFrame({
            'customer_id': [f'CUST{str(i+1).zfill(5)}' for i in range(500)],
            'customer_name': [f'Customer {i+1}' for i in range(500)]
        })
        customers.to_csv('customers.csv', index=False)
        
        products_df = pd.DataFrame({
            'product_name': products,
            'category': ['Electronics'] * len(products)
        })
        products_df.to_csv('products.csv', index=False)
        
        print("Sample data generated!")
    
    def create_layout(self):
        """Create the dashboard layout"""
        
        layout = dbc.Container([
            # Header
            dbc.Row([
                dbc.Col([
                    html.H1("📊 Sales Insights Dashboard", 
                           className="text-primary mb-2"),
                    html.P("Interactive analytics dashboard for sales performance monitoring",
                          className="text-muted")
                ], width=12)
            ], className="mb-4"),
            
            # Filters Row
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5("Filters", className="card-title"),
                            dbc.Row([
                                dbc.Col([
                                    html.Label("Date Range:", className="form-label"),
                                    dcc.DatePickerRange(
                                        id='date-range',
                                        start_date=pd.to_datetime('2023-01-01'),
                                        end_date=pd.to_datetime('2023-12-31'),
                                        className="mb-3"
                                    )
                                ], width=4),
                                
                                dbc.Col([
                                    html.Label("Product Category:", className="form-label"),
                                    dcc.Dropdown(
                                        id='category-filter',
                                        options=[
                                            {'label': cat, 'value': cat} 
                                            for cat in self.analytics.transactions['product_category'].unique()
                                        ],
                                        value=[],
                                        multi=True,
                                        placeholder="Select categories..."
                                    )
                                ], width=4),
                                
                                dbc.Col([
                                    html.Label("Region:", className="form-label"),
                                    dcc.Dropdown(
                                        id='region-filter',
                                        options=[
                                            {'label': reg, 'value': reg} 
                                            for reg in self.analytics.transactions['region'].unique()
                                        ],
                                        value=[],
                                        multi=True,
                                        placeholder="Select regions..."
                                    )
                                ], width=4)
                            ])
                        ])
                    ], className="mb-4")
                ])
            ]),
            
            # Key Metrics Cards
            dbc.Row([
                dbc.Col([
                    dcc.Graph(
                        id='summary-cards',
                        config={'displayModeBar': False}
                    )
                ], width=12)
            ], className="mb-4"),
            
            # Main Charts Row 1 - Sales Trend
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.H5("Sales Trend Over Time", className="mb-0"),
                            dcc.Dropdown(
                                id='trend-frequency',
                                options=[
                                    {'label': 'Daily', 'value': 'D'},
                                    {'label': 'Weekly', 'value': 'W'},
                                    {'label': 'Monthly', 'value': 'M'},
                                    {'label': 'Quarterly', 'value': 'Q'}
                                ],
                                value='M',
                                clearable=False,
                                style={'width': '150px'}
                            )
                        ], className="d-flex justify-content-between align-items-center"),
                        dbc.CardBody([
                            dcc.Graph(id='sales-trend-chart')
                        ])
                    ])
                ], width=12, className="mb-4")
            ]),
            
            # Main Charts Row 2 - Top Performers and Map
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader(html.H5("Top Performers", className="mb-0")),
                        dbc.CardBody([
                            dbc.Row([
                                dbc.Col([
                                    dcc.Dropdown(
                                        id='top-by',
                                        options=[
                                            {'label': 'By Product', 'value': 'product'},
                                            {'label': 'By Category', 'value': 'category'},
                                            {'label': 'By Region', 'value': 'region'},
                                            {'label': 'By Sales Agent', 'value': 'sales_agent'}
                                        ],
                                        value='product',
                                        clearable=False
                                    )
                                ], width=4),
                                dbc.Col([
                                    dcc.Slider(
                                        id='top-n',
                                        min=5,
                                        max=20,
                                        step=5,
                                        value=10,
                                        marks={i: str(i) for i in [5, 10, 15, 20]}
                                    )
                                ], width=8)
                            ]),
                            dcc.Graph(id='top-performers-chart')
                        ])
                    ])
                ], width=6, className="mb-4"),
                
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader(html.H5("Sales by Region", className="mb-0")),
                        dbc.CardBody([
                            dcc.Graph(id='region-chart')
                        ])
                    ])
                ], width=6, className="mb-4")
            ]),
            
            # Main Charts Row 3 - Product and Category Analysis
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader(html.H5("Sales by Product Category", className="mb-0")),
                        dbc.CardBody([
                            dcc.Graph(id='category-chart')
                        ])
                    ])
                ], width=6, className="mb-4"),
                
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader(html.H5("Top Products", className="mb-0")),
                        dbc.CardBody([
                            dcc.Graph(id='product-chart')
                        ])
                    ])
                ], width=6, className="mb-4")
            ]),
            
            # Data Tables Row
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader(html.H5("Data Preview", className="mb-0")),
                        dbc.CardBody([
                            dbc.Tabs([
                                dbc.Tab(
                                    label="Recent Transactions",
                                    children=html.Div(
                                        id='transactions-table',
                                        className="table-responsive",
                                        style={'maxHeight': '300px', 'overflowY': 'scroll'}
                                    )
                                ),
                                dbc.Tab(
                                    label="Summary Statistics",
                                    children=html.Div(
                                        id='summary-table',
                                        className="table-responsive"
                                    )
                                )
                            ])
                        ])
                    ])
                ], width=12, className="mb-4")
            ]),
            
            # Footer
            dbc.Row([
                dbc.Col([
                    html.Hr(),
                    html.P([
                        "Dashboard created with Python, Plotly, and Dash",
                        html.Br(),
                        html.Small(f"Total Records: {len(self.analytics.transactions):,} transactions",
                                  className="text-muted")
                    ], className="text-center")
                ])
            ])
        ], fluid=True)
        
        return layout
    
    def register_callbacks(self):
        """Register dashboard callbacks"""
        
        @self.app.callback(
            Output('summary-cards', 'figure'),
            Input('date-range', 'start_date'),
            Input('date-range', 'end_date')
        )
        def update_summary_cards(start_date, end_date):
            """Update summary metrics cards"""
            import plotly.graph_objects as go
            from plotly.subplots import make_subplots
            
            # Filter data
            filtered_data = self.analytics.transactions.copy()
            if start_date:
                filtered_data = filtered_data[filtered_data['transaction_date'] >= pd.to_datetime(start_date)]
            if end_date:
                filtered_data = filtered_data[filtered_data['transaction_date'] <= pd.to_datetime(end_date)]
            
            # Calculate metrics
            total_sales = filtered_data['total_amount'].sum()
            total_transactions = len(filtered_data)
            avg_transaction = filtered_data['total_amount'].mean() if total_transactions > 0 else 0
            total_customers = filtered_data['customer_id'].nunique()
            
            # Calculate profit (if column exists)
            if 'profit' in filtered_data.columns:
                total_profit = filtered_data['profit'].sum()
                avg_profit_margin = (total_profit / total_sales * 100) if total_sales > 0 else 0
            else:
                total_profit = total_sales * 0.3  # Assume 30% profit margin
                avg_profit_margin = 30
            
            # Recent sales growth (last 30 days vs previous 30 days)
            if len(filtered_data) > 0:
                max_date = filtered_data['transaction_date'].max()
                last_30_start = max_date - pd.Timedelta(days=30)
                prev_30_start = last_30_start - pd.Timedelta(days=30)
                
                recent_sales = filtered_data[
                    filtered_data['transaction_date'] > last_30_start
                ]['total_amount'].sum()
                
                previous_sales = filtered_data[
                    (filtered_data['transaction_date'] > prev_30_start) &
                    (filtered_data['transaction_date'] <= last_30_start)
                ]['total_amount'].sum()
                
                sales_growth = ((recent_sales - previous_sales) / previous_sales * 100 
                              if previous_sales > 0 else 0)
            else:
                recent_sales = 0
                sales_growth = 0
            
            # Create figure
            fig = make_subplots(
                rows=2, cols=4,
                subplot_titles=('Total Sales', 'Total Transactions', 'Avg Transaction', 'Total Customers',
                              'Recent Sales (30d)', 'Sales Growth', 'Total Profit', 'Profit Margin'),
                specs=[[{'type': 'indicator'}, {'type': 'indicator'}, {'type': 'indicator'}, {'type': 'indicator'}],
                      [{'type': 'indicator'}, {'type': 'indicator'}, {'type': 'indicator'}, {'type': 'indicator'}]]
            )
            
            # Add indicators
            indicators = [
                (total_sales, f"${total_sales:,.0f}", 1, 1),
                (total_transactions, f"{total_transactions:,}", 1, 2),
                (avg_transaction, f"${avg_transaction:,.0f}", 1, 3),
                (total_customers, f"{total_customers:,}", 1, 4),
                (recent_sales, f"${recent_sales:,.0f}", 2, 1),
                (sales_growth, f"{sales_growth:.1f}%", 2, 2),
                (total_profit, f"${total_profit:,.0f}", 2, 3),
                (avg_profit_margin, f"{avg_profit_margin:.1f}%", 2, 4)
            ]
            
            for value, text, row, col in indicators:
                fig.add_trace(
                    go.Indicator(
                        mode="number",
                        value=value,
                        number={'prefix': '$' if 'Sales' in ['Total Sales', 'Recent Sales'][row-2] else '',
                               'suffix': '%' if col in [2, 4] and row == 2 else '',
                               'valueformat': ',.0f' if value > 100 else ',.1f'},
                        title={"text": ""}
                    ),
                    row=row, col=col
                )
            
            fig.update_layout(
                height=400,
                showlegend=False,
                template='plotly_white',
                margin=dict(t=50, b=20, l=20, r=20)
            )
            
            return fig
        
        @self.app.callback(
            Output('sales-trend-chart', 'figure'),
            Input('trend-frequency', 'value'),
            Input('date-range', 'start_date'),
            Input('date-range', 'end_date')
        )
        def update_trend_chart(frequency, start_date, end_date):
            """Update sales trend chart"""
            import plotly.graph_objects as go
            from plotly.subplots import make_subplots
            
            # Filter data
            filtered_data = self.analytics.transactions.copy()
            if start_date:
                filtered_data = filtered_data[filtered_data['transaction_date'] >= pd.to_datetime(start_date)]
            if end_date:
                filtered_data = filtered_data[filtered_data['transaction_date'] <= pd.to_datetime(end_date)]
            
            if len(filtered_data) == 0:
                # Return empty figure
                fig = go.Figure()
                fig.update_layout(
                    title="No data available for selected filters",
                    height=400,
                    template='plotly_white'
                )
                return fig
            
            # Resample data based on frequency
            filtered_data = filtered_data.set_index('transaction_date')
            
            if frequency == 'D':
                resampled = filtered_data.resample('D').agg({
                    'total_amount': 'sum',
                    'transaction_id': 'count'
                }).reset_index()
                resampled.columns = ['period', 'sales', 'transactions']
            elif frequency == 'W':
                resampled = filtered_data.resample('W').agg({
                    'total_amount': 'sum',
                    'transaction_id': 'count'
                }).reset_index()
                resampled.columns = ['period', 'sales', 'transactions']
            elif frequency == 'M':
                resampled = filtered_data.resample('M').agg({
                    'total_amount': 'sum',
                    'transaction_id': 'count'
                }).reset_index()
                resampled.columns = ['period', 'sales', 'transactions']
            else:  # Quarterly
                resampled = filtered_data.resample('Q').agg({
                    'total_amount': 'sum',
                    'transaction_id': 'count'
                }).reset_index()
                resampled.columns = ['period', 'sales', 'transactions']
            
            # Create figure
            fig = make_subplots(
                rows=2, cols=1,
                subplot_titles=('Sales Trend', 'Transactions Trend'),
                vertical_spacing=0.15
            )
            
            # Sales trend
            fig.add_trace(
                go.Scatter(
                    x=resampled['period'],
                    y=resampled['sales'],
                    mode='lines+markers',
                    name='Sales',
                    line=dict(color='#2E86AB', width=3),
                    fill='tozeroy',
                    fillcolor='rgba(46, 134, 171, 0.1)'
                ),
                row=1, col=1
            )
            
            # Transactions trend
            fig.add_trace(
                go.Bar(
                    x=resampled['period'],
                    y=resampled['transactions'],
                    name='Transactions',
                    marker_color='#A23B72'
                ),
                row=2, col=1
            )
            
            fig.update_xaxes(title_text="Date", row=2, col=1)
            fig.update_yaxes(title_text="Sales ($)", row=1, col=1)
            fig.update_yaxes(title_text="Number of Transactions", row=2, col=1)
            
            fig.update_layout(
                height=500,
                showlegend=True,
                template='plotly_white',
                hovermode='x unified'
            )
            
            return fig
        
        @self.app.callback(
            [Output('top-performers-chart', 'figure'),
             Output('region-chart', 'figure'),
             Output('category-chart', 'figure'),
             Output('product-chart', 'figure')],
            [Input('top-by', 'value'),
             Input('top-n', 'value'),
             Input('date-range', 'start_date'),
             Input('date-range', 'end_date'),
             Input('category-filter', 'value'),
             Input('region-filter', 'value')]
        )
        def update_all_charts(top_by, top_n, start_date, end_date, categories, regions):
            """Update all charts based on filters"""
            import plotly.express as px
            
            # Filter data
            filtered_data = self.analytics.transactions.copy()
            if start_date:
                filtered_data = filtered_data[filtered_data['transaction_date'] >= pd.to_datetime(start_date)]
            if end_date:
                filtered_data = filtered_data[filtered_data['transaction_date'] <= pd.to_datetime(end_date)]
            if categories:
                filtered_data = filtered_data[filtered_data['product_category'].isin(categories)]
            if regions:
                filtered_data = filtered_data[filtered_data['region'].isin(regions)]
            
            if len(filtered_data) == 0:
                # Return empty figures
                empty_fig = px.bar(title="No data available")
                empty_fig.update_layout(height=400, template='plotly_white')
                return empty_fig, empty_fig, empty_fig, empty_fig
            
            # Chart 1: Top Performers
            if top_by == 'product':
                group_col = 'product'
                title = f'Top {top_n} Products by Sales'
            elif top_by == 'category':
                group_col = 'product_category'
                title = 'Sales by Product Category'
            elif top_by == 'region':
                group_col = 'region'
                title = 'Sales by Region'
            else:  # sales_agent
                group_col = 'sales_agent'
                title = f'Top {top_n} Sales Agents'
            
            top_data = filtered_data.groupby(group_col).agg({
                'total_amount': 'sum',
                'transaction_id': 'count'
            }).reset_index()
            
            if top_by in ['product', 'sales_agent']:
                top_data = top_data.nlargest(top_n, 'total_amount')
            
            fig1 = px.bar(
                top_data,
                x='total_amount',
                y=group_col,
                orientation='h',
                title=title,
                color='total_amount',
                color_continuous_scale='Viridis',
                text='total_amount'
            )
            
            fig1.update_traces(
                texttemplate='$%{text:,.0f}',
                textposition='outside'
            )
            fig1.update_layout(
                xaxis_title="Sales ($)",
                yaxis_title="",
                height=400,
                template='plotly_white'
            )
            
            # Chart 2: Region Chart
            region_data = filtered_data.groupby('region').agg({
                'total_amount': 'sum',
                'transaction_id': 'count'
            }).reset_index()
            
            fig2 = px.pie(
                region_data,
                values='total_amount',
                names='region',
                title='Sales Distribution by Region',
                hole=0.4
            )
            fig2.update_layout(height=400, template='plotly_white')
            fig2.update_traces(textposition='inside', textinfo='percent+label')
            
            # Chart 3: Category Chart
            category_data = filtered_data.groupby('product_category').agg({
                'total_amount': 'sum',
                'transaction_id': 'count',
                'profit': 'sum' if 'profit' in filtered_data.columns else 'total_amount'
            }).reset_index()
            
            fig3 = px.bar(
                category_data,
                x='product_category',
                y='total_amount',
                title='Sales by Product Category',
                color='product_category',
                text='total_amount'
            )
            fig3.update_traces(
                texttemplate='$%{text:,.0f}',
                textposition='outside'
            )
            fig3.update_layout(
                xaxis_title="Category",
                yaxis_title="Sales ($)",
                height=400,
                template='plotly_white',
                showlegend=False
            )
            
            # Chart 4: Product Chart
            product_data = filtered_data.groupby('product').agg({
                'total_amount': 'sum',
                'quantity': 'sum'
            }).reset_index().nlargest(10, 'total_amount')
            
            fig4 = px.scatter(
                product_data,
                x='total_amount',
                y='quantity',
                size='total_amount',
                color='product',
                title='Top Products: Sales vs Quantity',
                hover_name='product',
                size_max=60
            )
            fig4.update_layout(
                xaxis_title="Total Sales ($)",
                yaxis_title="Quantity Sold",
                height=400,
                template='plotly_white'
            )
            
            return fig1, fig2, fig3, fig4
        
        @self.app.callback(
            [Output('transactions-table', 'children'),
             Output('summary-table', 'children')],
            [Input('date-range', 'start_date'),
             Input('date-range', 'end_date')]
        )
        def update_tables(start_date, end_date):
            """Update data tables"""
            # Filter data
            filtered_data = self.analytics.transactions.copy()
            if start_date:
                filtered_data = filtered_data[filtered_data['transaction_date'] >= pd.to_datetime(start_date)]
            if end_date:
                filtered_data = filtered_data[filtered_data['transaction_date'] <= pd.to_datetime(end_date)]
            
            # Table 1: Recent Transactions
            recent_data = filtered_data.sort_values('transaction_date', ascending=False).head(10)
            recent_data = recent_data[['transaction_date', 'customer_id', 'product', 'quantity', 'total_amount', 'region']]
            
            transactions_table = dbc.Table.from_dataframe(
                recent_data.round(2),
                striped=True,
                bordered=True,
                hover=True,
                responsive=True,
                size='sm'
            )
            
            # Table 2: Summary Statistics
            if len(filtered_data) > 0:
                summary_stats = pd.DataFrame({
                    'Metric': ['Total Sales', 'Avg Sale', 'Max Sale', 'Min Sale', 'Total Transactions', 'Unique Customers'],
                    'Value': [
                        f"${filtered_data['total_amount'].sum():,.2f}",
                        f"${filtered_data['total_amount'].mean():,.2f}",
                        f"${filtered_data['total_amount'].max():,.2f}",
                        f"${filtered_data['total_amount'].min():,.2f}",
                        f"{len(filtered_data):,}",
                        f"{filtered_data['customer_id'].nunique():,}"
                    ]
                })
            else:
                summary_stats = pd.DataFrame({
                    'Metric': ['No data available'],
                    'Value': ['Please adjust filters']
                })
            
            summary_table = dbc.Table.from_dataframe(
                summary_stats,
                striped=True,
                bordered=True,
                hover=True,
                responsive=True,
                size='sm'
            )
            
            return transactions_table, summary_table
    
    def run(self, debug=True, port=8050):
        """Run the dashboard application"""
        print(f"\n{'='*60}")
        print("Sales Insights Dashboard")
        print(f"{'='*60}")
        print(f"\nDashboard is starting...")
        print(f"Open your browser and navigate to: http://localhost:{port}")
        print(f"\nPress CTRL+C to stop the server")
        print(f"{'='*60}\n")
        
        # Use app.run() instead of app.run_server() for newer Dash versions
        self.app.run(debug=debug, port=port)

# Main execution
if __name__ == "__main__":
    # Create and run dashboard
    try:
        dashboard = SalesDashboardApp()
        dashboard.run()
    except Exception as e:
        print(f"Error starting dashboard: {e}")
        print("\nTroubleshooting steps:")
        print("1. Make sure all required packages are installed:")
        print("   pip install pandas dash dash-bootstrap-components plotly")
        print("2. Check if port 8050 is already in use")
        print("3. Try running with a different port: dashboard.run(port=8051)")
