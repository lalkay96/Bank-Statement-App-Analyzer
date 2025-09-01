import pandas as pd
import tkinter as tk
from tkinter import filedialog, ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Function to load, clean, and categorize the bank statement
def load_and_categorize(file_path, auto_match_rules):
    try:
        if file_path.endswith('.csv'):
            # This file doesn't have empty rows, so we don't need a specific header.
            df = pd.read_csv(file_path)
        elif file_path.endswith('.xlsx'):
            # The header is on the first row
            df = pd.read_excel(file_path)
        else:
            raise ValueError("Unsupported file format. Please use .csv or .xlsx")
    except Exception as e:
        raise ValueError(f"Error loading file: {e}")

    # Clean the numeric columns and fill empty values with 0
    # Note: Using the exact column names 'Money In' and 'Money out' from the file.
    try:
        df['Money In'] = df['Money In'].astype(str).str.replace('₦', '').str.replace(',', '').str.strip().replace('', '0').astype(float)
        df['Money out'] = df['Money out'].astype(str).str.replace('₦', '').str.replace(',', '').str.strip().replace('', '0').astype(float)
    except KeyError as e:
        raise KeyError(f"Missing expected column in file: {e}. Please check your file headers.")

    # Your categorization logic goes here
    df['Category'] = 'Uncategorized'
    # Use 'Description' from the file as the keyword source
    df['Details'] = df['Description']
    for rule in auto_match_rules:
        df.loc[df['Details'].str.contains(rule['keywords'], case=False, na=False), 'Category'] = rule['category']

    return df

class StatementApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Bank Statement Analyzer")
        self.dataframe = None
        
        self.auto_match_rules = [
            {'keywords': 'shoprite', 'category': 'Groceries'},
            {'keywords': 'jara', 'category': 'Food'},
            {'keywords': 'transfer', 'category': 'Transfer'},
            {'keywords': 'tunde', 'category': 'Personal'},
        ]
        
        self.setup_ui()

    def setup_ui(self):
        # Frame for file selection
        file_frame = tk.Frame(self.root)
        file_frame.pack(pady=10)

        self.load_button = tk.Button(file_frame, text="Load Statement", command=self.load_file)
        self.load_button.pack(side=tk.LEFT, padx=5)

        # Notebook for different views
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill='both')

        self.main_tab = ttk.Frame(self.notebook)
        self.expenses_tab = ttk.Frame(self.notebook)
        self.income_tab = ttk.Frame(self.notebook)
        
        self.notebook.add(self.main_tab, text="All Transactions")
        self.notebook.add(self.expenses_tab, text="Expenses")
        self.notebook.add(self.income_tab, text="Income")
        
    def load_file(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Excel files", "*.xlsx"), ("CSV files", "*.csv")]
        )
        if file_path:
            try:
                self.dataframe = load_and_categorize(file_path, self.auto_match_rules)
                self.display_data()
                self.display_summary()
                tk.messagebox.showinfo("Success", "File loaded and processed successfully!")
            except Exception as e:
                tk.messagebox.showerror("Error", f"Failed to process file: {e}")

    def display_data(self):
        # Clear previous data
        for widget in self.main_tab.winfo_children():
            widget.destroy()
        for widget in self.expenses_tab.winfo_children():
            widget.destroy()
        for widget in self.income_tab.winfo_children():
            widget.destroy()
        
        # Display all transactions
        self.create_table(self.main_tab, self.dataframe)
        
        # Display expenses
        expense_df = self.dataframe[self.dataframe['Money out'] > 0]
        self.create_table(self.expenses_tab, expense_df[['Date/Time', 'To / From', 'Description', 'Money out', 'Category']])
        
        # Display income
        income_df = self.dataframe[self.dataframe['Money In'] > 0]
        self.create_table(self.income_tab, income_df[['Date/Time', 'To / From', 'Description', 'Money In', 'Category']])
        
    def create_table(self, tab, df):
        tree = ttk.Treeview(tab)
        tree["columns"] = list(df.columns)
        tree["show"] = "headings"
        
        for col in df.columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
            
        for index, row in df.iterrows():
            tree.insert("", "end", values=list(row))
        
        tree.pack(fill='both', expand=True)

    def display_summary(self):
        # Summary for all transactions
        total_income = self.dataframe['Money In'].sum()
        total_expenses = self.dataframe['Money out'].sum()
        
        # Create a summary plot
        summary_frame = tk.Toplevel(self.root)
        summary_frame.title("Financial Summary")

        fig, ax = plt.subplots(figsize=(6, 4))
        summary_data = {'Total Income': total_income, 'Total Expenses': total_expenses}
        ax.bar(summary_data.keys(), summary_data.values(), color=['green', 'red'])
        ax.set_title("Income vs Expenses")
        ax.set_ylabel("Amount (₦)")
        
        canvas = FigureCanvasTkAgg(fig, master=summary_frame)
        canvas_widget = canvas.get_tk_widget()
        canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

if __name__ == "__main__":
    root = tk.Tk()
    app = StatementApp(root)
    root.mainloop()