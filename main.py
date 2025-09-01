import tkinter as tk
from tkinter import ttk, filedialog
import pandas as pd
import json
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# --- Global Configuration ---
CATEGORIES = {
    "expenses": ["Food", "Shopping", "Airtime", "Internet", "Charity/Support"],
    "income": ["9jacashflow", "Youtube", "Crypto P2P", "Crypto Trading", "Forex Trading", "Investment", "Filta.ng Salary"]
}

# --- Core Functions ---
def load_and_categorize(file_path, auto_match_rules):
    """Loads a file and performs initial auto-categorization."""
    if file_path.endswith('.csv'):
        df = pd.read_csv(file_path)
    elif file_path.endswith('.xlsx'):
        df = pd.read_excel(file_path)
    else:
        raise ValueError("Unsupported file format.")

    df['Category'] = None
    
    # Simple auto-matching logic (can be expanded)
    for index, row in df.iterrows():
        details = str(row.get('Details', '')).lower()
        account_name = str(row.get('Account Name', '')).lower()
        amount = row.get('Amount', 0)

        if amount < 0:
            transaction_type = "expenses"
        else:
            transaction_type = "income"

        for category, keywords in auto_match_rules[transaction_type].items():
            for keyword in keywords:
                if keyword.lower() in details or keyword.lower() in account_name:
                    df.at[index, 'Category'] = category
                    break
            if df.at[index, 'Category']:
                break
    
    return df

def create_pie_chart(dataframe, ax, title):
    """Generates a pie chart on a given matplotlib axis."""
    category_counts = dataframe.groupby('Category')['Amount'].sum().abs()
    ax.clear()
    ax.pie(category_counts, labels=category_counts.index, autopct='%1.1f%%', startangle=90)
    ax.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
    ax.set_title(title)

# --- GUI Class ---
class ExpenseBot:
    def __init__(self, root):
        self.root = root
        self.root.title("Financial Statement Bot")
        self.dataframe = None
        
        self.auto_match_rules = self.load_auto_match_rules()

        # Create tabs
        self.notebook = ttk.Notebook(root)
        self.expense_tab = ttk.Frame(self.notebook)
        self.income_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.expense_tab, text="Expenses")
        self.notebook.add(self.income_tab, text="Income")
        self.notebook.pack(expand=True, fill="both")
        
        # UI elements
        self.create_widgets()

    def load_auto_match_rules(self):
        """Loads rules from JSON file."""
        try:
            with open('data/auto_match.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {"expenses": {}, "income": {}}

    def create_widgets(self):
        # File loading button
        load_button = ttk.Button(self.root, text="Load Statement", command=self.load_file)
        load_button.pack(pady=10)
        
        # --- Expense Tab Widgets ---
        # (Placeholder for table and chart in expense_tab)
        # --- Income Tab Widgets ---
        # (Placeholder for table and chart in income_tab)
        
    def load_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx"), ("CSV files", "*.csv")])
        if file_path:
            self.dataframe = load_and_categorize(file_path, self.auto_match_rules)
            self.display_data()

    def display_data(self):
        if self.dataframe is None:
            return

        # Clear previous widgets
        for widget in self.expense_tab.winfo_children():
            widget.destroy()
        for widget in self.income_tab.winfo_children():
            widget.destroy()

        # Separate data into expense and income
        expense_df = self.dataframe[self.dataframe['Amount'] < 0]
        income_df = self.dataframe[self.dataframe['Amount'] >= 0]
        
        # Create and populate tables
        # (You would need to create a Treeview widget here and populate it)
        
        # Create pie charts
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
        create_pie_chart(expense_df, ax1, "Expense Categories")
        create_pie_chart(income_df, ax2, "Income Categories")

        # Embed charts in Tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.expense_tab)
        canvas.draw()
        canvas.get_tk_widget().pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True)
        
        # You would also create the "Top 5" lists here based on the dataframes
        # and display them in Labels.

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseBot(root)
    root.mainloop()