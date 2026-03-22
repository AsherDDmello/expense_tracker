#!/usr/bin/env python3
"""
Expense Tracker Application
A simple command-line expense tracker to manage your daily expenses and income.
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass
class Transaction:
    """Represents a single transaction entry (expense or income)."""
    amount: float
    category: str
    description: str
    date: str
    transaction_type: str  # 'expense' or 'income'
    id: Optional[int] = None

    def __post_init__(self):
        """Validate transaction data."""
        if self.amount <= 0:
            raise ValueError("Amount must be positive")
        if not self.category.strip():
            raise ValueError("Category cannot be empty")
        if not self.description.strip():
            raise ValueError("Description cannot be empty")
        if self.transaction_type not in ['expense', 'income']:
            raise ValueError("Transaction type must be 'expense' or 'income'")


# Backward compatibility alias
Expense = Transaction


class ExpenseTracker:
    """Main expense tracker class with income and monthly tracking support."""
    
    def __init__(self, data_file: str = "expenses.json"):
        """Initialize the expense tracker with a data file."""
        self.data_file = Path(data_file)
        self.transactions: List[Transaction] = []
        self.next_id = 1
        self.monthly_budgets: Dict[str, float] = {}  # Format: "YYYY-MM": budget_amount
        self.load_data()
    
    def load_data(self):
        """Load transactions and budgets from JSON file."""
        if self.data_file.exists():
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    # Handle both old format (expenses) and new format (transactions)
                    if 'transactions' in data:
                        self.transactions = [Transaction(**t) for t in data.get('transactions', [])]
                    else:
                        # Migrate old expenses format
                        expenses_data = data.get('expenses', [])
                        self.transactions = []
                        for exp in expenses_data:
                            if 'transaction_type' not in exp:
                                exp['transaction_type'] = 'expense'
                            self.transactions.append(Transaction(**exp))
                    
                    self.next_id = data.get('next_id', 1)
                    self.monthly_budgets = data.get('monthly_budgets', {})
            except (json.JSONDecodeError, KeyError, TypeError) as e:
                print(f"Error loading data: {e}")
                self.transactions = []
                self.next_id = 1
                self.monthly_budgets = {}
        else:
            self.transactions = []
            self.next_id = 1
            self.monthly_budgets = {}
    
    def save_data(self):
        """Save transactions and budgets to JSON file."""
        data = {
            'transactions': [asdict(t) for t in self.transactions],
            'next_id': self.next_id,
            'monthly_budgets': self.monthly_budgets
        }
        with open(self.data_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    # Backward compatibility methods
    def load_expenses(self):
        """Backward compatibility: reload data."""
        self.load_data()
    
    def save_expenses(self):
        """Backward compatibility: save data."""
        self.save_data()
    
    @property
    def expenses(self) -> List[Transaction]:
        """Get all expenses (backward compatibility)."""
        return [t for t in self.transactions if t.transaction_type == 'expense']
    
    def add_expense(self, amount: float, category: str, description: str, date: Optional[str] = None) -> Transaction:
        """Add a new expense."""
        return self.add_transaction(amount, category, description, 'expense', date)
    
    def add_income(self, amount: float, category: str, description: str, date: Optional[str] = None) -> Transaction:
        """Add a new income entry."""
        return self.add_transaction(amount, category, description, 'income', date)
    
    def add_transaction(self, amount: float, category: str, description: str, 
                       transaction_type: str = 'expense', date: Optional[str] = None) -> Transaction:
        """Add a new transaction (expense or income)."""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        transaction = Transaction(
            id=self.next_id,
            amount=amount,
            category=category,
            description=description,
            date=date,
            transaction_type=transaction_type
        )
        
        self.transactions.append(transaction)
        self.next_id += 1
        self.save_data()
        return transaction
    
    def get_expenses(self, category: Optional[str] = None, 
                    start_date: Optional[str] = None,
                    end_date: Optional[str] = None) -> List[Transaction]:
        """Get expenses with optional filtering."""
        filtered = [t for t in self.transactions if t.transaction_type == 'expense']
        
        if category:
            filtered = [e for e in filtered if e.category.lower() == category.lower()]
        
        if start_date:
            filtered = [e for e in filtered if e.date >= start_date]
        
        if end_date:
            filtered = [e for e in filtered if e.date <= end_date]
        
        return sorted(filtered, key=lambda x: x.date, reverse=True)
    
    def get_income(self, category: Optional[str] = None,
                   start_date: Optional[str] = None,
                   end_date: Optional[str] = None) -> List[Transaction]:
        """Get income entries with optional filtering."""
        filtered = [t for t in self.transactions if t.transaction_type == 'income']
        
        if category:
            filtered = [i for i in filtered if i.category.lower() == category.lower()]
        
        if start_date:
            filtered = [i for i in filtered if i.date >= start_date]
        
        if end_date:
            filtered = [i for i in filtered if i.date <= end_date]
        
        return sorted(filtered, key=lambda x: x.date, reverse=True)
    
    def get_transactions(self, transaction_type: Optional[str] = None,
                        category: Optional[str] = None,
                        start_date: Optional[str] = None,
                        end_date: Optional[str] = None) -> List[Transaction]:
        """Get all transactions with optional filtering."""
        filtered = self.transactions.copy()
        
        if transaction_type:
            filtered = [t for t in filtered if t.transaction_type == transaction_type]
        
        if category:
            filtered = [t for t in filtered if t.category.lower() == category.lower()]
        
        if start_date:
            filtered = [t for t in filtered if t.date >= start_date]
        
        if end_date:
            filtered = [t for t in filtered if t.date <= end_date]
        
        return sorted(filtered, key=lambda x: x.date, reverse=True)
    
    def get_total(self, category: Optional[str] = None,
                  start_date: Optional[str] = None,
                  end_date: Optional[str] = None) -> float:
        """Calculate total expenses with optional filtering."""
        expenses = self.get_expenses(category, start_date, end_date)
        return sum(exp.amount for exp in expenses)
    
    def get_total_income(self, category: Optional[str] = None,
                        start_date: Optional[str] = None,
                        end_date: Optional[str] = None) -> float:
        """Calculate total income with optional filtering."""
        income = self.get_income(category, start_date, end_date)
        return sum(i.amount for i in income)
    
    def get_balance(self, start_date: Optional[str] = None,
                   end_date: Optional[str] = None) -> float:
        """Calculate balance (income - expenses) for a date range."""
        income_total = self.get_total_income(start_date=start_date, end_date=end_date)
        expense_total = self.get_total(start_date=start_date, end_date=end_date)
        return income_total - expense_total
    
    def get_categories(self, transaction_type: Optional[str] = None) -> List[str]:
        """Get list of all unique categories."""
        if transaction_type:
            transactions = [t for t in self.transactions if t.transaction_type == transaction_type]
        else:
            transactions = self.transactions
        return sorted(set(t.category for t in transactions))
    
    def delete_transaction(self, transaction_id: int) -> bool:
        """Delete a transaction by ID."""
        original_count = len(self.transactions)
        self.transactions = [t for t in self.transactions if t.id != transaction_id]
        
        if len(self.transactions) < original_count:
            self.save_data()
            return True
        return False
    
    def delete_expense(self, expense_id: int) -> bool:
        """Delete an expense by ID (backward compatibility)."""
        return self.delete_transaction(expense_id)
    
    def get_summary(self, month: Optional[str] = None) -> Dict:
        """Get summary statistics for all time or a specific month."""
        if month:
            # Get first and last day of month
            year, month_num = map(int, month.split('-'))
            from calendar import monthrange
            last_day = monthrange(year, month_num)[1]
            start_date = f"{month}-01"
            end_date = f"{month}-{last_day:02d}"
        else:
            start_date = None
            end_date = None
        
        total_expenses = self.get_total(start_date=start_date, end_date=end_date)
        total_income = self.get_total_income(start_date=start_date, end_date=end_date)
        balance = total_income - total_expenses
        
        expenses = self.get_expenses(start_date=start_date, end_date=end_date)
        income_list = self.get_income(start_date=start_date, end_date=end_date)
        
        expense_by_category = {}
        for category in self.get_categories('expense'):
            expense_by_category[category] = self.get_total(
                category=category, start_date=start_date, end_date=end_date
            )
        
        income_by_category = {}
        for category in self.get_categories('income'):
            income_by_category[category] = self.get_total_income(
                category=category, start_date=start_date, end_date=end_date
            )
        
        # Monthly budget info
        budget = self.monthly_budgets.get(month, 0) if month else 0
        budget_remaining = budget - total_expenses if budget > 0 else None
        
        return {
            'total_expenses': total_expenses,
            'total_income': total_income,
            'balance': balance,
            'expense_count': len(expenses),
            'income_count': len(income_list),
            'expense_by_category': expense_by_category,
            'income_by_category': income_by_category,
            'average_expense': total_expenses / len(expenses) if expenses else 0,
            'average_income': total_income / len(income_list) if income_list else 0,
            'monthly_budget': budget,
            'budget_remaining': budget_remaining,
            'budget_used_percentage': (total_expenses / budget * 100) if budget > 0 else None
        }
    
    def set_monthly_budget(self, month: str, budget: float):
        """Set monthly budget for a specific month (format: YYYY-MM)."""
        if budget < 0:
            raise ValueError("Budget cannot be negative")
        self.monthly_budgets[month] = budget
        self.save_data()
    
    def get_monthly_budget(self, month: str) -> float:
        """Get monthly budget for a specific month."""
        return self.monthly_budgets.get(month, 0)
    
    def get_monthly_summary(self, month: str) -> Dict:
        """Get summary for a specific month."""
        return self.get_summary(month=month)
    
    def get_all_months(self) -> List[str]:
        """Get list of all months that have transactions."""
        months = set()
        for transaction in self.transactions:
            # Extract YYYY-MM from date
            month_str = transaction.date[:7]
            months.add(month_str)
        return sorted(months, reverse=True)


def print_expense(expense: Expense):
    """Print a single expense in a formatted way."""
    print(f"  [{expense.id}] ${expense.amount:.2f} - {expense.category}")
    print(f"      {expense.description}")
    print(f"      Date: {expense.date}")
    print()


def print_expenses(expenses: List[Expense]):
    """Print a list of expenses."""
    if not expenses:
        print("No expenses found.")
        return
    
    print(f"\n{'='*60}")
    print(f"Found {len(expenses)} expense(s):")
    print(f"{'='*60}\n")
    
    for expense in expenses:
        print_expense(expense)


def print_summary(tracker: ExpenseTracker):
    """Print summary statistics."""
    summary = tracker.get_summary()
    
    print(f"\n{'='*60}")
    print("EXPENSE SUMMARY")
    print(f"{'='*60}")
    print(f"Total Expenses: ${summary['total_expenses']:.2f}")
    print(f"Number of Expenses: {summary['total_count']}")
    print(f"Average Expense: ${summary['average_expense']:.2f}")
    print(f"\nBy Category:")
    for category, amount in summary['by_category'].items():
        percentage = (amount / summary['total_expenses'] * 100) if summary['total_expenses'] > 0 else 0
        print(f"  {category}: ${amount:.2f} ({percentage:.1f}%)")
    print(f"{'='*60}\n")


def main():
    """Main CLI interface."""
    tracker = ExpenseTracker()
    
    print("="*60)
    print("EXPENSE TRACKER")
    print("="*60)
    print("\nCommands:")
    print("  add <amount> <category> <description> [date] - Add expense")
    print("  list [category] [start_date] [end_date]     - List expenses")
    print("  total [category] [start_date] [end_date]    - Show total")
    print("  summary                                      - Show summary")
    print("  categories                                   - List categories")
    print("  delete <id>                                  - Delete expense")
    print("  help                                         - Show this help")
    print("  quit/exit                                    - Exit application")
    print("="*60)
    print()
    
    while True:
        try:
            command = input("> ").strip().split()
            
            if not command:
                continue
            
            cmd = command[0].lower()
            
            if cmd in ['quit', 'exit', 'q']:
                print("Goodbye!")
                break
            
            elif cmd == 'help':
                print("\nCommands:")
                print("  add <amount> <category> <description> [date] - Add expense")
                print("  list [category] [start_date] [end_date]     - List expenses")
                print("  total [category] [start_date] [end_date]    - Show total")
                print("  summary                                      - Show summary")
                print("  categories                                   - List categories")
                print("  delete <id>                                  - Delete expense")
                print("  quit/exit                                    - Exit application\n")
            
            elif cmd == 'add':
                if len(command) < 4:
                    print("Usage: add <amount> <category> <description> [date]")
                    continue
                
                try:
                    amount = float(command[1])
                    category = command[2]
                    description = ' '.join(command[3:-1]) if len(command) > 4 else command[3]
                    date = command[-1] if len(command) > 4 and len(command[-1]) == 10 else None
                    
                    expense = tracker.add_expense(amount, category, description, date)
                    print(f"\n✓ Expense added successfully!")
                    print_expense(expense)
                except ValueError as e:
                    print(f"Error: {e}")
            
            elif cmd == 'list':
                category = None
                start_date = None
                end_date = None
                
                if len(command) > 1:
                    category = command[1] if command[1] not in ['-', ''] else None
                if len(command) > 2:
                    start_date = command[2] if command[2] not in ['-', ''] else None
                if len(command) > 3:
                    end_date = command[3] if command[3] not in ['-', ''] else None
                
                expenses = tracker.get_expenses(category, start_date, end_date)
                print_expenses(expenses)
            
            elif cmd == 'total':
                category = None
                start_date = None
                end_date = None
                
                if len(command) > 1:
                    category = command[1] if command[1] not in ['-', ''] else None
                if len(command) > 2:
                    start_date = command[2] if command[2] not in ['-', ''] else None
                if len(command) > 3:
                    end_date = command[3] if command[3] not in ['-', ''] else None
                
                total = tracker.get_total(category, start_date, end_date)
                filters = []
                if category:
                    filters.append(f"category: {category}")
                if start_date:
                    filters.append(f"from: {start_date}")
                if end_date:
                    filters.append(f"to: {end_date}")
                
                filter_str = f" ({', '.join(filters)})" if filters else ""
                print(f"\nTotal: ${total:.2f}{filter_str}\n")
            
            elif cmd == 'summary':
                print_summary(tracker)
            
            elif cmd == 'categories':
                categories = tracker.get_categories()
                if categories:
                    print(f"\nCategories: {', '.join(categories)}\n")
                else:
                    print("\nNo categories found.\n")
            
            elif cmd == 'delete':
                if len(command) < 2:
                    print("Usage: delete <expense_id>")
                    continue
                
                try:
                    expense_id = int(command[1])
                    if tracker.delete_expense(expense_id):
                        print(f"\n✓ Expense {expense_id} deleted successfully.\n")
                    else:
                        print(f"\n✗ Expense {expense_id} not found.\n")
                except ValueError:
                    print("Error: Invalid expense ID")
            
            else:
                print(f"Unknown command: {cmd}. Type 'help' for available commands.")
        
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
