"""
Personal Expense Tracker
A desktop expense tracker built with Python, Tkinter, and SQLite.
Run: python app.py
"""

import csv
import sqlite3
import tkinter as tk
from datetime import date, datetime
from pathlib import Path
from tkinter import messagebox, ttk, filedialog

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "expenses.db"
CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Education", "Health", "Entertainment", "Other"]


class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Expense Tracker")
        self.root.geometry("900x620")
        self.root.minsize(760, 520)
        self.root.configure(bg="#f3f6fa")

        self.conn = sqlite3.connect(DB_PATH)
        self.create_table()
        self.build_ui()
        self.refresh_expenses()

        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def create_table(self):
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    expense_date TEXT NOT NULL,
                    category TEXT NOT NULL,
                    description TEXT NOT NULL,
                    amount REAL NOT NULL CHECK(amount > 0)
                )
            """)

    def build_ui(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=27, font=("Arial", 10))
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"))
        style.configure("TButton", font=("Arial", 10), padding=6)
        style.configure("TLabel", background="#f3f6fa", font=("Arial", 10))

        header = tk.Frame(self.root, bg="#17324d", padx=22, pady=17)
        header.pack(fill="x")
        tk.Label(header, text="Personal Expense Tracker", bg="#17324d", fg="white",
                 font=("Arial", 20, "bold")).pack(anchor="w")
        tk.Label(header, text="Record, review, and export your spending",
                 bg="#17324d", fg="#d9e6f2", font=("Arial", 10)).pack(anchor="w", pady=(4, 0))

        summary = tk.Frame(self.root, bg="#f3f6fa", padx=20, pady=14)
        summary.pack(fill="x")
        self.total_var = tk.StringVar(value="₹0.00")
        self.month_var = tk.StringVar(value="₹0.00")
        self.count_var = tk.StringVar(value="0")
        self.summary_card(summary, "TOTAL SPENDING", self.total_var, 0)
        self.summary_card(summary, "THIS MONTH", self.month_var, 1)
        self.summary_card(summary, "TRANSACTIONS", self.count_var, 2)

        form = tk.LabelFrame(self.root, text=" Add an expense ", bg="#f3f6fa",
                             padx=12, pady=10, font=("Arial", 10, "bold"))
        form.pack(fill="x", padx=20, pady=(0, 12))

        self.date_entry = self.make_field(form, "Date (YYYY-MM-DD)", 0, 0, date.today().isoformat())
        self.category_var = tk.StringVar(value=CATEGORIES[0])
        tk.Label(form, text="Category", bg="#f3f6fa").grid(row=0, column=2, sticky="w", padx=7)
        self.category_box = ttk.Combobox(form, textvariable=self.category_var,
                                         values=CATEGORIES, state="readonly", width=17)
        self.category_box.grid(row=1, column=2, padx=7, pady=(3, 0), sticky="ew")

        self.description_entry = self.make_field(form, "Description", 0, 4, "")
        self.amount_entry = self.make_field(form, "Amount (₹)", 0, 6, "")

        ttk.Button(form, text="Add Expense", command=self.add_expense).grid(
            row=1, column=8, padx=7, pady=(3, 0), sticky="ew")
        for col in (1, 3, 5, 7):
            form.grid_columnconfigure(col, weight=1)

        toolbar = tk.Frame(self.root, bg="#f3f6fa", padx=20)
        toolbar.pack(fill="x", pady=(0, 7))
        tk.Label(toolbar, text="Expense History", bg="#f3f6fa",
                 fg="#17324d", font=("Arial", 12, "bold")).pack(side="left")
        ttk.Button(toolbar, text="Export CSV", command=self.export_csv).pack(side="right", padx=(6, 0))
        ttk.Button(toolbar, text="Delete Selected", command=self.delete_selected).pack(side="right")
        ttk.Button(toolbar, text="Refresh", command=self.refresh_expenses).pack(side="right", padx=6)

        table_frame = tk.Frame(self.root, bg="#f3f6fa", padx=20, pady=(0, 10))
        table_frame.pack(fill="both", expand=True)
        columns = ("date", "category", "description", "amount")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        self.tree.heading("date", text="Date")
        self.tree.heading("category", text="Category")
        self.tree.heading("description", text="Description")
        self.tree.heading("amount", text="Amount (₹)")
        self.tree.column("date", width=120, anchor="center")
        self.tree.column("category", width=150, anchor="center")
        self.tree.column("description", width=390)
        self.tree.column("amount", width=130, anchor="e")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        footer = tk.Label(self.root, text="Your data is stored locally in expenses.db",
                          bg="#f3f6fa", fg="#667788", font=("Arial", 8))
        footer.pack(anchor="e", padx=22, pady=(0, 8))

    def summary_card(self, parent, title, variable, column):
        card = tk.Frame(parent, bg="white", padx=15, pady=10,
                        highlightbackground="#d8e1e8", highlightthickness=1)
        card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 9, 0))
        parent.grid_columnconfigure(column, weight=1)
        tk.Label(card, text=title, bg="white", fg="#667788",
                 font=("Arial", 8, "bold")).pack(anchor="w")
        tk.Label(card, textvariable=variable, bg="white", fg="#17324d",
                 font=("Arial", 17, "bold")).pack(anchor="w", pady=(3, 0))

    def make_field(self, parent, label, row, column, default):
        tk.Label(parent, text=label, bg="#f3f6fa").grid(row=row, column=column, sticky="w", padx=7)
        entry = ttk.Entry(parent, width=18)
        entry.grid(row=row + 1, column=column, padx=7, pady=(3, 0), sticky="ew")
        if default:
            entry.insert(0, default)
        return entry

    def add_expense(self):
        expense_date = self.date_entry.get().strip()
        category = self.category_var.get().strip()
        description = self.description_entry.get().strip()
        amount_text = self.amount_entry.get().strip()

        try:
            datetime.strptime(expense_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Invalid date", "Enter the date in YYYY-MM-DD format.")
            return
        if not description:
            messagebox.showerror("Missing description", "Please enter a short description.")
            return
        try:
            amount = float(amount_text)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid amount", "Enter an amount greater than zero.")
            return

        with self.conn:
            self.conn.execute(
                "INSERT INTO expenses (expense_date, category, description, amount) VALUES (?, ?, ?, ?)",
                (expense_date, category, description, amount)
            )
        self.description_entry.delete(0, tk.END)
        self.amount_entry.delete(0, tk.END)
        self.refresh_expenses()
        messagebox.showinfo("Saved", "Expense added successfully.")

    def refresh_expenses(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        rows = self.conn.execute(
            "SELECT id, expense_date, category, description, amount FROM expenses ORDER BY expense_date DESC, id DESC"
        ).fetchall()
        for row in rows:
            self.tree.insert("", tk.END, iid=str(row[0]),
                             values=(row[1], row[2], row[3], f"{row[4]:,.2f}"))

        total = sum(row[4] for row in rows)
        month_prefix = date.today().strftime("%Y-%m")
        monthly = sum(row[4] for row in rows if row[1].startswith(month_prefix))
        self.total_var.set(f"₹{total:,.2f}")
        self.month_var.set(f"₹{monthly:,.2f}")
        self.count_var.set(str(len(rows)))

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No selection", "Select an expense to delete.")
            return
        if not messagebox.askyesno("Confirm deletion", "Delete the selected expense?"):
            return
        with self.conn:
            self.conn.execute("DELETE FROM expenses WHERE id = ?", (int(selected[0]),))
        self.refresh_expenses()

    def export_csv(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="expenses_export.csv"
        )
        if not path:
            return
        rows = self.conn.execute(
            "SELECT expense_date, category, description, amount FROM expenses ORDER BY expense_date DESC"
        ).fetchall()
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)
                writer.writerow(["Date", "Category", "Description", "Amount"])
                writer.writerows(rows)
            messagebox.showinfo("Export complete", f"Expenses exported to:\n{path}")
        except OSError as error:
            messagebox.showerror("Export failed", str(error))

    def close(self):
        self.conn.close()
        self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    app = ExpenseTracker(window)
    window.mainloop()
