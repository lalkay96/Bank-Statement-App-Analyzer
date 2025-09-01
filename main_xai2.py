import pandas as pd
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import json
import tabula
import os

class BankStatementBot:
    def __init__(self, root):
        self.root = root
        self.root.title("Bank Statement Analyzer")
        self.df = None
        self.auto_match_file = "auto_match.json"
        self.load_auto_match()
        self.expense_categories = ["Food", "Shopping", "Airtime", "Internet", "Charity/Support"]
        self.income_categories = ["9jacashflow", "Youtube", "Crypto P2P", "Crypto Trading", "Forex Trading", "Investment", "Filta.ng Salary"]
        self.setup_gui()

    def load_auto_match(self):
        # Default auto-match rules
        default_rules = {
            "Temitope Oluwatosin Odunlade": "Food",
            "Raheemot Oyindamola Babatunde": "Food",
            "Ace Supermarket Nigeria": "Shopping",
            "Ace Mall Enterprises": "Shopping",
            "Honey Royal": "Shopping",
            "airtime": "Airtime",
            "spectranet": "Internet",
            "support": "Charity/Support",
            "Mekkys Bridal And Rental Services": "Filta.ng Salary"
        }
        if os.path.exists(self.auto_match_file):
            with open(self.auto_match_file, 'r') as f:
                self.auto_match_rules = json.load(f)
        else:
            self.auto_match_rules = default_rules
            self.save_auto_match()

    def save_auto_match(self):
        with open(self.auto_match_file, 'w') as f:
            json.dump(self.auto_match_rules, f, indent=4)

    def setup_gui(self):
        # Notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(pady=10, expand=True)

        # Tabs
        self.all_tab = ttk.Frame(self.notebook)
        self.expense_tab = ttk.Frame(self.notebook)
        self.income_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.all_tab, text="All Transactions")
        self.notebook.add(self.expense_tab, text="Expenses")
        self.notebook.add(self.income_tab, text="Income")

        # File upload button
        tk.Button(self.root, text="Upload Statement", command=self.upload_file).pack(pady=5)

        # Auto-match editor
        tk.Button(self.root, text="Edit Auto-Match Rules", command=self.edit_auto_match).pack(pady=5)

        # Setup tables and charts for each tab
        self.setup_tab(self.all_tab, "all")
        self.setup_tab(self.expense_tab, "expense")
        self.setup_tab(self.income_tab, "income")

    def setup_tab(self, tab, tab_type):
        # Treeview for table
        columns = ("Date/Time", "Money In", "Money Out", "To/From", "Description", "Category")
        tree = ttk.Treeview(tab, columns=columns, show="headings")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        tree.pack(pady=5, fill="both", expand=True)

        # Category selection dropdown
        tk.Label(tab, text="Assign Category:").pack()
        category_var = tk.StringVar()
        category_dropdown = ttk.Combobox(tab, textvariable=category_var, values=self.expense_categories + self.income_categories)
        category_dropdown.pack()
        tk.Button(tab, text="Apply Category", command=lambda: self.apply_category(tree, category_var, tab_type)).pack()

        # Add New Category
        tk.Label(tab, text="New Category:").pack()
        new_category_var = tk.StringVar()
        tk.Entry(tab, textvariable=new_category_var).pack()
        tk.Button(tab, text="Add Category", command=lambda: self.add_category(new_category_var, category_dropdown)).pack()

        # Pie chart canvas
        fig, ax = plt.subplots(figsize=(6, 4))
        canvas = FigureCanvasTkAgg(fig, master=tab)
        canvas.get_tk_widget().pack(pady=10)

        # Top 5 list
        top_list = tk.Listbox(tab, height=5)
        top_list.pack(pady=5, fill="x")

        # Store references
        setattr(self, f"{tab_type}_tree", tree)
        setattr(self, f"{tab_type}_fig", fig)
        setattr(self, f"{tab_type}_ax", ax)
        setattr(self, f"{tab_type}_canvas", canvas)
        setattr(self, f"{tab_type}_top_list", top_list)

    def upload_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Excel/CSV/PDF", "*.xlsx *.csv *.pdf")])
        if not file_path:
            return
        try:
            if file_path.endswith('.xlsx'):
                self.df = pd.read_excel(file_path)
            elif file_path.endswith('.csv'):
                self.df = pd.read_csv(file_path)
            elif file_path.endswith('.pdf'):
                tables = tabula.read_pdf(file_path, pages='all', multiple_tables=True)
                self.df = tables[0] if tables else pd.DataFrame()
            self.df.fillna('', inplace=True)

            # Preprocess currency columns
            for col in ['Money In', 'Money out']:
                self.df[col] = self.df[col].astype(str).str.replace('₦', '').str.replace(',', '').replace('', '0').astype(float)

            self.df['Category'] = self.df.apply(self.auto_categorize, axis=1)
            self.populate_tabs()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load file: {e}")

    def auto_categorize(self, row):
        to_from = str(row['To / From']).lower()
        description = str(row['Description']).lower()
        for key, category in self.auto_match_rules.items():
            if key.lower() in to_from or key.lower() in description:
                return category
        return ''

    def populate_tabs(self):
        if self.df is None:
            return
        # Clear existing data
        for tree in [self.all_tree, self.expense_tree, self.income_tree]:
            for item in tree.get_children():
                tree.delete(item)
        # Populate All Transactions
        for _, row in self.df.iterrows():
            money_in = f"₦{row['Money In']:,.2f}" if row['Money In'] else ''
            money_out = f"₦{row['Money out']:,.2f}" if row['Money out'] else ''
            self.all_tree.insert("", "end", values=(
                row['Date/Time'], money_in, money_out, row['To / From'], row['Description'], row['Category']
            ))
        # Populate Expenses
        expenses = self.df[self.df['Money out'] > 0]
        for _, row in expenses.iterrows():
            money_in = f"₦{row['Money In']:,.2f}" if row['Money In'] else ''
            money_out = f"₦{row['Money out']:,.2f}" if row['Money out'] else ''
            self.expense_tree.insert("", "end", values=(
                row['Date/Time'], money_in, money_out, row['To / From'], row['Description'], row['Category']
            ))
        # Populate Income
        income = self.df[self.df['Money In'] > 0]
        for _, row in income.iterrows():
            money_in = f"₦{row['Money In']:,.2f}" if row['Money In'] else ''
            money_out = f"₦{row['Money out']:,.2f}" if row['Money out'] else ''
            self.income_tree.insert("", "end", values=(
                row['Date/Time'], money_in, money_out, row['To / From'], row['Description'], row['Category']
            ))
        # Update charts and top 5 lists
        self.update_charts_and_lists()

    def apply_category(self, tree, category_var, tab_type):
        selected = tree.selection()
        if not selected or not category_var.get():
            messagebox.showwarning("Warning", "Select a transaction and category.")
            return
        for item in selected:
            values = list(tree.item(item, 'values'))
            values[5] = category_var.get()
            tree.item(item, values=values)
            # Update dataframe
            index = self.all_tree.index(item) if tab_type == "all" else \
                    self.expense_tree.index(item) if tab_type == "expense" else \
                    self.income_tree.index(item)
            if tab_type == "all":
                self.df.at[index, 'Category'] = category_var.get()
            elif tab_type == "expense":
                self.df.loc[self.df['Money out'] > 0, 'Category'].iloc[index] = category_var.get()
            elif tab_type == "income":
                self.df.loc[self.df['Money In'] > 0, 'Category'].iloc[index] = category_var.get()
        self.update_charts_and_lists()

    def add_category(self, new_category_var, category_dropdown):
        new_category = new_category_var.get().strip()
        if not new_category:
            messagebox.showwarning("Warning", "Enter a category name.")
            return
        if new_category not in self.expense_categories + self.income_categories:
            self.expense_categories.append(new_category)  # Add to expenses by default
            category_dropdown['values'] = self.expense_categories + self.income_categories
            messagebox.showinfo("Success", f"Category '{new_category}' added.")
            new_category_var.set('')

    def edit_auto_match(self):
        editor = tk.Toplevel(self.root)
        editor.title("Edit Auto-Match Rules")
        tk.Label(editor, text="Keyword:").pack()
        keyword_var = tk.StringVar()
        tk.Entry(editor, textvariable=keyword_var).pack()
        tk.Label(editor, text="Category:").pack()
        category_var = tk.StringVar()
        ttk.Combobox(editor, textvariable=category_var, values=self.expense_categories + self.income_categories).pack()
        tk.Button(editor, text="Add Rule", command=lambda: self.add_auto_match_rule(keyword_var, category_var)).pack()
        tk.Label(editor, text="Existing Rules:").pack()
        rules_list = tk.Listbox(editor)
        for key, value in self.auto_match_rules.items():
            rules_list.insert("end", f"{key}: {value}")
        rules_list.pack()
        tk.Button(editor, text="Delete Selected Rule", command=lambda: self.delete_auto_match_rule(rules_list)).pack()

    def add_auto_match_rule(self, keyword_var, category_var):
        keyword = keyword_var.get().strip()
        category = category_var.get().strip()
        if keyword and category:
            self.auto_match_rules[keyword] = category
            self.save_auto_match()
            messagebox.showinfo("Success", f"Rule added: {keyword} -> {category}")
            keyword_var.set('')
            category_var.set('')
            self.populate_tabs()  # Reapply categories
        else:
            messagebox.showwarning("Warning", "Enter both keyword and category.")

    def delete_auto_match_rule(self, rules_list):
        selected = rules_list.curselection()
        if selected:
            rule = rules_list.get(selected[0]).split(": ")[0]
            del self.auto_match_rules[rule]
            self.save_auto_match()
            rules_list.delete(selected[0])
            self.populate_tabs()  # Reapply categories
            messagebox.showinfo("Success", f"Rule for '{rule}' deleted.")
        else:
            messagebox.showwarning("Warning", "Select a rule to delete.")

    def update_charts_and_lists(self):
        # Expense Pie Chart
        expenses = self.df[self.df['Money out'] > 0]
        expense_counts = expenses['Category'].value_counts()
        self.expense_ax.clear()
        if not expense_counts.empty:
            self.expense_ax.pie(expense_counts, labels=expense_counts.index, autopct='%1.1f%%')
            self.expense_ax.set_title("Expense Categories")
        self.expense_canvas.draw()

        # Income Pie Chart
        income = self.df[self.df['Money In'] > 0]
        income_counts = income['Category'].value_counts()
        self.income_ax.clear()
        if not income_counts.empty:
            self.income_ax.pie(income_counts, labels=income_counts.index, autopct='%1.1f%%')
            self.income_ax.set_title("Income Categories")
        self.income_canvas.draw()

        # Top 5 Payees
        self.expense_top_list.delete(0, tk.END)
        payee_counts = expenses.groupby('To / From')['Money out'].apply(
            lambda x: x.sum()
        ).sort_values(ascending=False).head(5)
        for payee, amount in payee_counts.items():
            self.expense_top_list.insert(tk.END, f"{payee}: ₦{amount:,.2f}")

        # Top 5 Income Sources
        self.income_top_list.delete(0, tk.END)
        source_counts = income.groupby('To / From')['Money In'].apply(
            lambda x: x.sum()
        ).sort_values(ascending=False).head(5)
        for source, amount in source_counts.items():
            self.income_top_list.insert(tk.END, f"{source}: ₦{amount:,.2f}")

if __name__ == "__main__":
    root = tk.Tk()
    app = BankStatementBot(root)
    root.mainloop()