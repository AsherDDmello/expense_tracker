#!/usr/bin/env python3
"""
Expense Tracker Web UI
A beautiful, modern web interface for the expense tracker.
"""

import streamlit as st
import pandas as pd
from datetime import datetime, date
from expense_tracker import ExpenseTracker, Transaction
import plotly.express as px
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .stButton>button {
        width: 100%;
        background-color: #1f77b4;
        color: white;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'tracker' not in st.session_state:
    st.session_state.tracker = ExpenseTracker()
if 'refresh' not in st.session_state:
    st.session_state.refresh = False

def refresh_data():
    """Reload data from file."""
    st.session_state.tracker.load_data()

# Header
st.markdown('<h1 class="main-header">💰 Expense Tracker</h1>', unsafe_allow_html=True)

# Sidebar for adding transactions
with st.sidebar:
    transaction_type = st.radio("Transaction Type", ["Expense", "Income"], horizontal=True)
    
    st.header(f"➕ Add New {transaction_type}")
    
    with st.form(f"add_{transaction_type.lower()}_form", clear_on_submit=True):
        amount = st.number_input("Amount ($)", min_value=0.01, step=0.01, format="%.2f")
        category = st.text_input("Category", placeholder="e.g., Food, Salary, Freelance" if transaction_type == "Income" else "e.g., Food, Transportation, Entertainment")
        description = st.text_area("Description", placeholder=f"Brief description of the {transaction_type.lower()}")
        transaction_date = st.date_input("Date", value=date.today())
        
        submitted = st.form_submit_button(f"Add {transaction_type}", type="primary")
        
        if submitted:
            if amount > 0 and category.strip() and description.strip():
                try:
                    if transaction_type == "Income":
                        transaction = st.session_state.tracker.add_income(
                            amount=float(amount),
                            category=category.strip(),
                            description=description.strip(),
                            date=transaction_date.strftime("%Y-%m-%d")
                        )
                    else:
                        transaction = st.session_state.tracker.add_expense(
                            amount=float(amount),
                            category=category.strip(),
                            description=description.strip(),
                            date=transaction_date.strftime("%Y-%m-%d")
                        )
                    st.success(f"✅ {transaction_type} added successfully! (ID: {transaction.id})")
                    st.rerun()
                except ValueError as e:
                    st.error(f"❌ Error: {e}")
            else:
                st.error("❌ Please fill in all fields")

    st.divider()
    
    # Quick stats in sidebar
    st.header("📊 Quick Stats")
    summary = st.session_state.tracker.get_summary()
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Income", f"${summary['total_income']:.2f}")
    with col2:
        st.metric("Expenses", f"${summary['total_expenses']:.2f}")
    
    balance = summary['balance']
    balance_color = "normal" if balance >= 0 else "inverse"
    st.metric("Balance", f"${balance:.2f}", delta=None)
    
    if summary['expense_count'] > 0:
        st.metric("Avg Expense", f"${summary['average_expense']:.2f}")
    if summary['income_count'] > 0:
        st.metric("Avg Income", f"${summary['average_income']:.2f}")

# Main content area
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📋 Transactions", "📊 Summary", "📅 Monthly View", "📈 Analytics", "⚙️ Manage"])

# Tab 1: Transactions List
with tab1:
    st.header("All Transactions")
    
    # Filters
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        transaction_type_filter = st.selectbox("Type", ["All", "Expense", "Income"])
    
    with col2:
        all_categories = [""] + st.session_state.tracker.get_categories()
        selected_category = st.selectbox("Category", all_categories)
    
    with col3:
        start_date = st.date_input("Start Date", value=None)
    
    with col4:
        end_date = st.date_input("End Date", value=None)
    
    with col5:
        st.write("")  # Spacing
        if st.button("🔄 Refresh"):
            refresh_data()
            st.rerun()
    
    # Get filtered transactions
    type_filter = transaction_type_filter.lower() if transaction_type_filter != "All" else None
    category_filter = selected_category if selected_category else None
    start_filter = start_date.strftime("%Y-%m-%d") if start_date else None
    end_filter = end_date.strftime("%Y-%m-%d") if end_date else None
    
    transactions = st.session_state.tracker.get_transactions(
        transaction_type=type_filter,
        category=category_filter,
        start_date=start_filter,
        end_date=end_filter
    )
    
    if transactions:
        # Display as DataFrame with color coding
        df = pd.DataFrame([{
            'ID': t.id,
            'Type': t.transaction_type.title(),
            'Date': t.date,
            'Amount': t.amount,
            'Category': t.category,
            'Description': t.description
        } for t in transactions])
        
        # Format amount with color
        def format_amount(row):
            if row['Type'] == 'Income':
                return f"${row['Amount']:.2f}"
            else:
                return f"-${row['Amount']:.2f}"
        
        df['Amount'] = df.apply(format_amount, axis=1)
        df = df[['ID', 'Type', 'Date', 'Amount', 'Category', 'Description']]
        
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            height=400
        )
        
        # Totals for filtered results
        col1, col2, col3 = st.columns(3)
        with col1:
            income_total = st.session_state.tracker.get_total_income(
                category=category_filter,
                start_date=start_filter,
                end_date=end_filter
            )
            st.info(f"**Total Income: ${income_total:.2f}**")
        with col2:
            expense_total = st.session_state.tracker.get_total(
                category=category_filter,
                start_date=start_filter,
                end_date=end_filter
            )
            st.info(f"**Total Expenses: ${expense_total:.2f}**")
        with col3:
            balance = income_total - expense_total
            st.info(f"**Balance: ${balance:.2f}**")
    else:
        st.info("No transactions found. Add your first transaction using the sidebar!")

# Tab 2: Summary
with tab2:
    st.header("Financial Summary")
    
    summary = st.session_state.tracker.get_summary()
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Income", f"${summary['total_income']:.2f}")
    
    with col2:
        st.metric("Total Expenses", f"${summary['total_expenses']:.2f}")
    
    with col3:
        balance = summary['balance']
        delta_color = "normal" if balance >= 0 else "inverse"
        st.metric("Balance", f"${balance:.2f}", delta=None)
    
    with col4:
        total_transactions = summary['expense_count'] + summary['income_count']
        st.metric("Transactions", total_transactions)
    
    st.divider()
    
    # Income vs Expenses comparison
    if summary['total_income'] > 0 or summary['total_expenses'] > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            # Income breakdown
            if summary['income_by_category']:
                st.subheader("Income by Category")
                income_df = pd.DataFrame([
                    {'Category': cat, 'Amount': amount}
                    for cat, amount in summary['income_by_category'].items()
                ])
                income_df = income_df.sort_values('Amount', ascending=False)
                
                fig_income = px.pie(
                    income_df,
                    values='Amount',
                    names='Category',
                    title="Income Distribution",
                    hole=0.4,
                    color_discrete_sequence=px.colors.sequential.Greens
                )
                fig_income.update_layout(height=300)
                st.plotly_chart(fig_income, use_container_width=True)
            else:
                st.info("No income data")
        
        with col2:
            # Expense breakdown
            if summary['expense_by_category']:
                st.subheader("Expenses by Category")
                expense_df = pd.DataFrame([
                    {'Category': cat, 'Amount': amount}
                    for cat, amount in summary['expense_by_category'].items()
                ])
                expense_df = expense_df.sort_values('Amount', ascending=False)
                
                fig_expense = px.pie(
                    expense_df,
                    values='Amount',
                    names='Category',
                    title="Expense Distribution",
                    hole=0.4,
                    color_discrete_sequence=px.colors.sequential.Reds
                )
                fig_expense.update_layout(height=300)
                st.plotly_chart(fig_expense, use_container_width=True)
            else:
                st.info("No expense data")
        
        # Income vs Expenses bar chart
        st.subheader("Income vs Expenses Comparison")
        comparison_data = {
            'Type': ['Income', 'Expenses'],
            'Amount': [summary['total_income'], summary['total_expenses']]
        }
        comp_df = pd.DataFrame(comparison_data)
        
        fig_comp = px.bar(
            comp_df,
            x='Type',
            y='Amount',
            title="Income vs Expenses",
            labels={'Amount': 'Amount ($)', 'Type': 'Type'},
            color='Type',
            color_discrete_map={'Income': '#2ecc71', 'Expenses': '#e74c3c'}
        )
        fig_comp.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig_comp, use_container_width=True)
    
    st.divider()
    
    # Category breakdown tables
    col1, col2 = st.columns(2)
    
    with col1:
        if summary['income_by_category']:
            st.subheader("Income by Category")
            income_cat_df = pd.DataFrame([
                {'Category': cat, 'Amount': f"${amount:.2f}"}
                for cat, amount in summary['income_by_category'].items()
            ])
            st.dataframe(income_cat_df, use_container_width=True, hide_index=True)
    
    with col2:
        if summary['expense_by_category']:
            st.subheader("Expenses by Category")
            expense_cat_df = pd.DataFrame([
                {'Category': cat, 'Amount': f"${amount:.2f}"}
                for cat, amount in summary['expense_by_category'].items()
            ])
            st.dataframe(expense_cat_df, use_container_width=True, hide_index=True)

# Tab 3: Monthly View
with tab3:
    st.header("Monthly Tracking")
    
    # Month selector
    all_months = st.session_state.tracker.get_all_months()
    current_month = datetime.now().strftime("%Y-%m")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        selected_month = st.selectbox(
            "Select Month",
            options=[current_month] + [m for m in all_months if m != current_month],
            format_func=lambda x: datetime.strptime(x, "%Y-%m").strftime("%B %Y")
        )
    with col2:
        budget_amount = st.number_input("Monthly Budget ($)", min_value=0.0, step=100.0, 
                                        value=float(st.session_state.tracker.get_monthly_budget(selected_month)),
                                        format="%.2f")
        if st.button("Set Budget"):
            st.session_state.tracker.set_monthly_budget(selected_month, budget_amount)
            st.success(f"Budget set for {datetime.strptime(selected_month, '%Y-%m').strftime('%B %Y')}")
            st.rerun()
    
    # Get monthly summary
    monthly_summary = st.session_state.tracker.get_monthly_summary(selected_month)
    
    # Monthly metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Monthly Income", f"${monthly_summary['total_income']:.2f}")
    
    with col2:
        st.metric("Monthly Expenses", f"${monthly_summary['total_expenses']:.2f}")
    
    with col3:
        monthly_balance = monthly_summary['balance']
        st.metric("Monthly Balance", f"${monthly_balance:.2f}")
    
    with col4:
        if monthly_summary['monthly_budget'] > 0:
            budget_used = monthly_summary['budget_used_percentage']
            st.metric("Budget Used", f"{budget_used:.1f}%")
        else:
            st.metric("Budget", "Not Set")
    
    # Budget progress
    if monthly_summary['monthly_budget'] > 0:
        st.subheader("Budget Progress")
        budget = monthly_summary['monthly_budget']
        spent = monthly_summary['total_expenses']
        remaining = monthly_summary['budget_remaining']
        percentage = monthly_summary['budget_used_percentage']
        
        # Progress bar
        progress_color = "normal" if percentage <= 100 else "inverse"
        st.progress(min(percentage / 100, 1.0))
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Budget", f"${budget:.2f}")
        with col2:
            st.metric("Spent", f"${spent:.2f}")
        with col3:
            if remaining is not None:
                st.metric("Remaining", f"${remaining:.2f}")
            else:
                st.metric("Over Budget", f"${abs(remaining):.2f}")
    
    st.divider()
    
    # Monthly transactions
    year, month = map(int, selected_month.split('-'))
    from calendar import monthrange
    last_day = monthrange(year, month)[1]
    start_date = f"{selected_month}-01"
    end_date = f"{selected_month}-{last_day:02d}"
    
    monthly_expenses = st.session_state.tracker.get_expenses(start_date=start_date, end_date=end_date)
    monthly_income = st.session_state.tracker.get_income(start_date=start_date, end_date=end_date)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader(f"Income ({len(monthly_income)})")
        if monthly_income:
            income_df = pd.DataFrame([{
                'Date': i.date,
                'Amount': f"${i.amount:.2f}",
                'Category': i.category,
                'Description': i.description
            } for i in monthly_income])
            st.dataframe(income_df, use_container_width=True, hide_index=True)
        else:
            st.info("No income for this month")
    
    with col2:
        st.subheader(f"Expenses ({len(monthly_expenses)})")
        if monthly_expenses:
            expense_df = pd.DataFrame([{
                'Date': e.date,
                'Amount': f"${e.amount:.2f}",
                'Category': e.category,
                'Description': e.description
            } for e in monthly_expenses])
            st.dataframe(expense_df, use_container_width=True, hide_index=True)
        else:
            st.info("No expenses for this month")
    
    # Monthly comparison chart
    if all_months:
        st.subheader("Monthly Trends")
        months_data = []
        for month_str in sorted(all_months):
            month_sum = st.session_state.tracker.get_monthly_summary(month_str)
            months_data.append({
                'Month': datetime.strptime(month_str, "%Y-%m").strftime("%b %Y"),
                'Income': month_sum['total_income'],
                'Expenses': month_sum['total_expenses'],
                'Balance': month_sum['balance']
            })
        
        months_df = pd.DataFrame(months_data)
        
        fig_monthly = go.Figure()
        fig_monthly.add_trace(go.Bar(
            x=months_df['Month'],
            y=months_df['Income'],
            name='Income',
            marker_color='#2ecc71'
        ))
        fig_monthly.add_trace(go.Bar(
            x=months_df['Month'],
            y=months_df['Expenses'],
            name='Expenses',
            marker_color='#e74c3c'
        ))
        fig_monthly.update_layout(
            title="Monthly Income vs Expenses",
            xaxis_title="Month",
            yaxis_title="Amount ($)",
            barmode='group',
            height=400
        )
        st.plotly_chart(fig_monthly, use_container_width=True)

# Tab 4: Analytics
with tab4:
    st.header("Financial Analytics")
    
    transactions = st.session_state.tracker.get_transactions()
    
    if transactions:
        # Create DataFrame with proper date parsing
        df = pd.DataFrame([{
            'Date': t.date,
            'Amount': t.amount if t.transaction_type == 'income' else -t.amount,
            'Type': t.transaction_type,
            'Category': t.category,
            'Description': t.description
        } for t in transactions])
        
        df['Date'] = pd.to_datetime(df['Date'])
        df = df.sort_values('Date')
        
        # Time series analysis
        st.subheader("Transactions Over Time")
        
        # Daily totals
        daily_totals = df.groupby('Date')['Amount'].sum().reset_index()
        daily_totals.columns = ['Date', 'Net']
        
        fig_line = px.line(
            daily_totals,
            x='Date',
            y='Net',
            title="Daily Net Balance (Income - Expenses)",
            labels={'Net': 'Net Amount ($)', 'Date': 'Date'},
            markers=True
        )
        fig_line.add_hline(y=0, line_dash="dash", line_color="gray", 
                          annotation_text="Break-even")
        fig_line.update_layout(height=400)
        st.plotly_chart(fig_line, use_container_width=True)
        
        # Separate expenses and income
        expenses_df = df[df['Type'] == 'expense'].copy()
        income_df = df[df['Type'] == 'income'].copy()
        
        if not expenses_df.empty:
            expenses_df['Amount'] = expenses_df['Amount'].abs()
            expenses_df['Month'] = expenses_df['Date'].dt.to_period('M').astype(str)
        
        if not income_df.empty:
            income_df['Month'] = income_df['Date'].dt.to_period('M').astype(str)
        
        col1, col2 = st.columns(2)
        
        with col1:
            if not expenses_df.empty:
                expense_monthly = expenses_df.groupby('Month')['Amount'].sum().reset_index()
                expense_monthly.columns = ['Month', 'Total']
                fig_exp_monthly = px.bar(
                    expense_monthly,
                    x='Month',
                    y='Total',
                    title="Monthly Expenses",
                    labels={'Total': 'Total Amount ($)', 'Month': 'Month'},
                    color='Total',
                    color_continuous_scale='Reds'
                )
                fig_exp_monthly.update_layout(showlegend=False, height=400)
                st.plotly_chart(fig_exp_monthly, use_container_width=True)
        
        with col2:
            if not income_df.empty:
                income_monthly = income_df.groupby('Month')['Amount'].sum().reset_index()
                income_monthly.columns = ['Month', 'Total']
                fig_inc_monthly = px.bar(
                    income_monthly,
                    x='Month',
                    y='Total',
                    title="Monthly Income",
                    labels={'Total': 'Total Amount ($)', 'Month': 'Month'},
                    color='Total',
                    color_continuous_scale='Greens'
                )
                fig_inc_monthly.update_layout(showlegend=False, height=400)
                st.plotly_chart(fig_inc_monthly, use_container_width=True)
        
        # Category trends over time
        if not expenses_df.empty:
            st.subheader("Expense Category Trends")
            category_monthly = expenses_df.groupby(['Month', 'Category'])['Amount'].sum().reset_index()
            fig_cat_trend = px.line(
                category_monthly,
                x='Month',
                y='Amount',
                color='Category',
                title="Expense Category Trends Over Time",
                labels={'Amount': 'Amount ($)', 'Month': 'Month'}
            )
            fig_cat_trend.update_layout(height=400)
            st.plotly_chart(fig_cat_trend, use_container_width=True)
        
        # Statistics
        st.subheader("Statistics")
        col1, col2, col3, col4 = st.columns(4)
        
        expenses_only = [t for t in transactions if t.transaction_type == 'expense']
        income_only = [t for t in transactions if t.transaction_type == 'income']
        
        if expenses_only:
            expense_amounts = [e.amount for e in expenses_only]
            with col1:
                st.metric("Highest Expense", f"${max(expense_amounts):.2f}")
            with col2:
                st.metric("Lowest Expense", f"${min(expense_amounts):.2f}")
            with col3:
                st.metric("Median Expense", f"${sorted(expense_amounts)[len(expense_amounts)//2]:.2f}")
        
        if income_only:
            income_amounts = [i.amount for i in income_only]
            with col4:
                st.metric("Highest Income", f"${max(income_amounts):.2f}")
    else:
        st.info("No transactions to analyze. Add some transactions to see analytics!")

# Tab 5: Manage
with tab5:
    st.header("Manage Transactions")
    
    transactions = st.session_state.tracker.get_transactions()
    
    if transactions:
        st.subheader("Delete Transaction")
        
        # Create a selectbox with transaction details
        transaction_options = {
            f"ID {t.id}: {t.transaction_type.upper()} ${t.amount:.2f} - {t.category} ({t.date})": t.id
            for t in transactions
        }
        
        selected_transaction = st.selectbox(
            "Select transaction to delete",
            options=list(transaction_options.keys())
        )
        
        col1, col2 = st.columns([1, 4])
        
        with col1:
            if st.button("🗑️ Delete", type="primary"):
                transaction_id = transaction_options[selected_transaction]
                if st.session_state.tracker.delete_transaction(transaction_id):
                    st.success(f"✅ Transaction {transaction_id} deleted successfully!")
                    st.rerun()
                else:
                    st.error(f"❌ Failed to delete transaction {transaction_id}")
        
        st.divider()
        
        # Export options
        st.subheader("Export Data")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📥 Export All to CSV"):
                df = pd.DataFrame([{
                    'ID': t.id,
                    'Type': t.transaction_type,
                    'Date': t.date,
                    'Amount': t.amount,
                    'Category': t.category,
                    'Description': t.description
                } for t in transactions])
                
                csv = df.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name=f"transactions_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
        
        with col2:
            if st.button("📥 Export Expenses to CSV"):
                expenses = st.session_state.tracker.get_expenses()
                df = pd.DataFrame([{
                    'ID': e.id,
                    'Date': e.date,
                    'Amount': e.amount,
                    'Category': e.category,
                    'Description': e.description
                } for e in expenses])
                
                csv = df.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name=f"expenses_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
    else:
        st.info("No transactions to manage.")

# Footer
st.divider()
st.markdown(
    "<div style='text-align: center; color: #666; padding: 1rem;'>"
    "💰 Expense Tracker | Built with Streamlit"
    "</div>",
    unsafe_allow_html=True
)
