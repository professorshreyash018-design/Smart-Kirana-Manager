"""Smart Kirana Pro - branded dashboard and first POS billing workflow."""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from pathlib import Path
import database

NAVY = "#071B49"
ROYAL = "#0245EC"
LIME = "#D9FF3A"
BG = "#F4F7FC"
TEXT = "#15264A"
MUTED = "#687792"
WHITE = "#FFFFFF"
BORDER = "#DCE4F0"


def money(paise):
    return f"₹{paise / 100:,.2f}"


class SmartKiranaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        database.initialize()
        self.title("Smart Kirana Pro")
        self.geometry("1220x780")
        self.minsize(980, 650)
        self.configure(bg=BG)
        self.cart = {}
        self.last_invoice_text = ""
        self.logo_image = None
        self._load_brand_assets()
        self._style()
        self._build()

    def _load_brand_assets(self):
        try:
            from PIL import Image, ImageTk
            logo_path = Path(__file__).parent / "assets" / "smart_kirana_logo.png"
            if logo_path.exists():
                img = Image.open(logo_path).convert("RGB")
                img.thumbnail((62, 62), Image.Resampling.LANCZOS)
                self.logo_image = ImageTk.PhotoImage(img)
            icon_path = Path(__file__).parent / "assets" / "smart_kirana_icon.ico"
            if icon_path.exists():
                self.iconbitmap(str(icon_path))
        except Exception:
            self.logo_image = None

    def _style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=(18, 10),
                        background="#E8EEF9", foreground=NAVY)
        style.map("TNotebook.Tab", background=[("selected", LIME)], foreground=[("selected", NAVY)])
        style.configure("Treeview", rowheight=32, font=("Segoe UI", 10),
                        background=WHITE, fieldbackground=WHITE, foreground=TEXT)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                        background="#E8EEF9", foreground=NAVY, padding=8)
        style.map("Treeview", background=[("selected", "#DCE8FF")], foreground=[("selected", NAVY)])
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=9,
                        background=ROYAL, foreground=WHITE)
        style.map("Primary.TButton", background=[("active", NAVY)])
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=9,
                        background=LIME, foreground=NAVY)
        style.map("Accent.TButton", background=[("active", "#C7ED24")])
        style.configure("TEntry", padding=7)
        style.configure("TCombobox", padding=6)

    def _build(self):
        header = tk.Frame(self, bg=NAVY, height=86)
        header.pack(fill="x")
        header.pack_propagate(False)
        if self.logo_image:
            tk.Label(header, image=self.logo_image, bg=NAVY).pack(side="left", padx=(18, 10), pady=8)
        brand = tk.Frame(header, bg=NAVY)
        brand.pack(side="left", pady=12)
        tk.Label(brand, text="SMART KIRANA PRO", bg=NAVY, fg=WHITE,
                 font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(brand, text="One Shop. One System. Complete Control.", bg=NAVY, fg=LIME,
                 font=("Segoe UI", 9)).pack(anchor="w")
        tk.Label(header, text="OFFLINE SHOP MANAGEMENT", bg=NAVY, fg="#C7D3EA",
                 font=("Segoe UI", 9, "bold")).pack(side="right", padx=24)

        main = tk.Frame(self, bg=BG)
        main.pack(fill="both", expand=True, padx=22, pady=18)
        self.tabs = ttk.Notebook(main)
        self.tabs.pack(fill="both", expand=True)
        self.dashboard_tab = tk.Frame(self.tabs, bg=BG)
        self.billing_tab = tk.Frame(self.tabs, bg=BG)
        self.tabs.add(self.dashboard_tab, text="  Dashboard  ")
        self.tabs.add(self.billing_tab, text="  POS Billing  ")
        self._build_dashboard()
        self._build_billing()

    def _build_dashboard(self):
        body = self.dashboard_tab
        cards = tk.Frame(body, bg=BG)
        cards.pack(fill="x", pady=(16, 6))
        self.card_labels = {}
        for key, label in [("products", "Products"), ("low_stock", "Low stock"), ("sales", "Today's recorded sales")]:
            card = tk.Frame(cards, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=(0, 12), ipady=10)
            tk.Label(card, text=label, bg=WHITE, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", padx=16, pady=(12, 4))
            value = tk.Label(card, text="—", bg=WHITE, fg=NAVY, font=("Segoe UI", 21, "bold"))
            value.pack(anchor="w", padx=16, pady=(0, 12))
            self.card_labels[key] = value

        toolbar = tk.Frame(body, bg=BG)
        toolbar.pack(fill="x", pady=(20, 10))
        tk.Label(toolbar, text="Product inventory", bg=BG, fg=NAVY,
                 font=("Segoe UI", 16, "bold")).pack(side="left")
        ttk.Button(toolbar, text="+ Add product", style="Accent.TButton", command=self.add_product).pack(side="right")
        columns = ("name", "sku", "category", "stock", "price")
        self.tree = ttk.Treeview(body, columns=columns, show="headings")
        for col, title, width in [("name", "Product", 260), ("sku", "SKU", 130), ("category", "Category", 180), ("stock", "Stock", 120), ("price", "Selling price", 150)]:
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True)
        self.refresh()

    def _build_billing(self):
        body = self.billing_tab
        top = tk.Frame(body, bg=BG)
        top.pack(fill="x", padx=14, pady=(16, 10))
        tk.Label(top, text="Create a bill", bg=BG, fg=NAVY, font=("Segoe UI", 17, "bold")).pack(side="left")
        tk.Label(top, text="Select a product and add it to the cart", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="right")
        content = tk.Frame(body, bg=BG)
        content.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        left = tk.Frame(content, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        right = tk.Frame(content, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        right.pack(side="right", fill="both", expand=True)

        tk.Label(left, text="PRODUCTS", bg=WHITE, fg=NAVY, font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=14, pady=(14, 8))
        search_row = tk.Frame(left, bg=WHITE)
        search_row.pack(fill="x", padx=14)
        self.search_var = tk.StringVar()
        search = ttk.Entry(search_row, textvariable=self.search_var)
        search.pack(fill="x", expand=True)
        search.bind("<KeyRelease>", lambda _e: self.refresh_billing_products())
        self.product_tree = ttk.Treeview(left, columns=("name", "stock", "price"), show="headings", height=14)
        for col, title, width in [("name", "Product", 210), ("stock", "Stock", 85), ("price", "Price", 95)]:
            self.product_tree.heading(col, text=title)
            self.product_tree.column(col, width=width, anchor="w")
        self.product_tree.pack(fill="both", expand=True, padx=14, pady=10)
        self.product_tree.bind("<Double-1>", lambda _e: self.add_selected_to_cart())
        controls = tk.Frame(left, bg=WHITE)
        controls.pack(fill="x", padx=14, pady=(0, 14))
        tk.Label(controls, text="Qty", bg=WHITE, fg=TEXT).pack(side="left")
        self.qty_var = tk.StringVar(value="1")
        ttk.Spinbox(controls, from_=0.01, to=99999, increment=1, textvariable=self.qty_var, width=8).pack(side="left", padx=8)
        ttk.Button(controls, text="Add to cart", style="Primary.TButton", command=self.add_selected_to_cart).pack(side="right")

        tk.Label(right, text="CURRENT BILL", bg=WHITE, fg=NAVY, font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=14, pady=(14, 8))
        self.cart_tree = ttk.Treeview(right, columns=("name", "qty", "price", "total"), show="headings", height=13)
        for col, title, width in [("name", "Product", 160), ("qty", "Qty", 55), ("price", "Rate", 75), ("total", "Amount", 90)]:
            self.cart_tree.heading(col, text=title)
            self.cart_tree.column(col, width=width, anchor="w")
        self.cart_tree.pack(fill="both", expand=True, padx=14, pady=10)
        cart_actions = tk.Frame(right, bg=WHITE)
        cart_actions.pack(fill="x", padx=14)
        ttk.Button(cart_actions, text="Remove selected", command=self.remove_cart_item).pack(side="left")
        ttk.Button(cart_actions, text="Clear cart", command=self.clear_cart).pack(side="right")
        self.total_label = tk.Label(right, text="TOTAL  ₹0.00", bg=WHITE, fg=NAVY,
                                    font=("Segoe UI", 19, "bold"))
        self.total_label.pack(anchor="e", padx=16, pady=(16, 8))
        payment_row = tk.Frame(right, bg=WHITE)
        payment_row.pack(fill="x", padx=14, pady=(0, 14))
        tk.Label(payment_row, text="Payment", bg=WHITE, fg=TEXT).pack(side="left")
        self.payment_var = tk.StringVar(value="CASH")
        ttk.Combobox(payment_row, textvariable=self.payment_var, values=("CASH", "UPI"), state="readonly", width=10).pack(side="left", padx=8)
        ttk.Button(payment_row, text="Complete sale", style="Accent.TButton", command=self.complete_sale).pack(side="right")
        self.refresh_billing_products()

    def refresh(self):
        summary = database.dashboard_summary()
        self.card_labels["products"].config(text=str(summary["products"]))
        self.card_labels["low_stock"].config(text=str(summary["low_stock"]))
        self.card_labels["sales"].config(text=money(summary["sales_paise"]))
        for item in self.tree.get_children():
            self.tree.delete(item)
        for p in database.list_products():
            self.tree.insert("", "end", values=(p["name"], p["sku"] or "—", p["category"], f'{p["stock_qty"]:g} {p["unit"]}', money(p["selling_price_paise"])))
        self.refresh_billing_products()

    def refresh_billing_products(self):
        if not hasattr(self, "product_tree"):
            return
        for item in self.product_tree.get_children():
            self.product_tree.delete(item)
        for p in database.list_products(self.search_var.get()):
            self.product_tree.insert("", "end", iid=str(p["id"]), values=(p["name"], f'{p["stock_qty"]:g} {p["unit"]}', money(p["selling_price_paise"])))

    def add_selected_to_cart(self):
        selected = self.product_tree.selection()
        if not selected:
            messagebox.showinfo("Select product", "Select a product from the list first.", parent=self)
            return
        try:
            pid = int(selected[0])
            qty = float(self.qty_var.get())
            if qty <= 0:
                raise ValueError("Quantity must be greater than zero.")
            product = next((p for p in database.list_products() if p["id"] == pid), None)
            if not product:
                raise ValueError("Product not found.")
            new_qty = self.cart.get(pid, {}).get("qty", 0) + qty
            if new_qty > float(product["stock_qty"]):
                raise ValueError(f'Only {product["stock_qty"]:g} {product["unit"]} available.')
            self.cart[pid] = {"name": product["name"], "qty": new_qty, "price": int(product["selling_price_paise"])}
            self.refresh_cart()
        except Exception as exc:
            messagebox.showerror("Could not add item", str(exc), parent=self)

    def refresh_cart(self):
        for item in self.cart_tree.get_children():
            self.cart_tree.delete(item)
        total = 0
        for pid, item in self.cart.items():
            line = round(item["qty"] * item["price"])
            total += line
            self.cart_tree.insert("", "end", iid=str(pid), values=(item["name"], f'{item["qty"]:g}', money(item["price"]), money(line)))
        self.total_paise = total
        self.total_label.config(text=f"TOTAL  {money(total)}")

    def remove_cart_item(self):
        selected = self.cart_tree.selection()
        if selected:
            self.cart.pop(int(selected[0]), None)
            self.refresh_cart()

    def clear_cart(self):
        self.cart.clear()
        self.refresh_cart()

    def complete_sale(self):
        if not self.cart:
            messagebox.showinfo("Empty cart", "Add at least one product before completing the sale.", parent=self)
            return
        method = self.payment_var.get()
        total = self.total_paise
        if method == "UPI":
            if not messagebox.askyesno("UPI payment reminder", "This creates a PENDING UPI bill. A QR scan or customer screenshot is not proof of payment. Continue only if you will verify the payment in the shop's own bank/UPI app.", parent=self):
                return
        try:
            items = [{"product_id": pid, "quantity": item["qty"]} for pid, item in self.cart.items()]
            bill_id, invoice_no, total = database.create_bill(items, method, total)
            self.last_invoice_text = self.make_invoice(invoice_no, items, method, total, "PENDING" if method == "UPI" else "PAID")
            if method == "UPI":
                with database.connect() as con:
                    payment_id = con.execute("SELECT id FROM payments WHERE bill_id=? ORDER BY id DESC LIMIT 1", (bill_id,)).fetchone()[0]
                verify = messagebox.askyesno("UPI pending", f"Bill {invoice_no} is pending. First check the credit in the merchant's own UPI/bank app.\n\nHave you independently verified receipt?", parent=self)
                if verify:
                    ref = simpledialog.askstring("UPI transaction reference", "Enter the reference shown in the merchant's own app:", parent=self)
                    if ref and ref.strip():
                        database.confirm_manual_upi(payment_id, ref.strip())
                        self.last_invoice_text = self.make_invoice(invoice_no, items, method, total, "PAID")
                        messagebox.showinfo("Payment confirmed", "Marked confirmed based on the merchant-app check.", parent=self)
                    else:
                        messagebox.showwarning("Still pending", "No reference entered. The UPI payment remains pending; verify it later.", parent=self)
                else:
                    messagebox.showwarning("Still pending", "The bill remains pending. Do not treat it as paid until verified in the merchant app.", parent=self)
            else:
                messagebox.showinfo("Sale recorded", f"Sale recorded successfully.\nInvoice: {invoice_no}\nTotal: {money(total)}", parent=self)
            self.cart.clear()
            self.refresh_cart()
            self.refresh()
            if messagebox.askyesno("Save invoice", "Would you like to save a text copy of this invoice?", parent=self):
                self.save_invoice()
        except Exception as exc:
            messagebox.showerror("Could not complete sale", str(exc), parent=self)

    def make_invoice(self, invoice_no, items, method, total, status):
        lines = ["SMART KIRANA PRO", "=" * 34, f"Invoice: {invoice_no}", f"Payment: {method}", f"Status: {status}", "-" * 34]
        for item in items:
            product = next((p for p in database.list_products() if p["id"] == item["product_id"]), None)
            if product:
                amount = round(item["quantity"] * int(product["selling_price_paise"]))
                lines.append(f'{product["name"]}  x {item["quantity"]:g}  {money(amount)}')
        lines.extend(["-" * 34, f"TOTAL: {money(total)}", "", "Thank you for shopping!"])
        return "\n".join(lines)

    def save_invoice(self):
        if not self.last_invoice_text:
            return
        path = filedialog.asksaveasfilename(parent=self, defaultextension=".txt", filetypes=[("Text invoice", "*.txt")], initialfile="SmartKirana_Invoice.txt")
        if path:
            Path(path).write_text(self.last_invoice_text, encoding="utf-8")
            messagebox.showinfo("Invoice saved", f"Invoice saved to:\n{path}", parent=self)

    def add_product(self):
        win = tk.Toplevel(self)
        win.title("Add product")
        win.transient(self)
        win.grab_set()
        win.configure(bg=WHITE)
        fields = [("Product name", "name"), ("SKU (optional)", "sku"), ("Category", "category"), ("Unit (pcs/kg/litre)", "unit"), ("Purchase price (₹)", "purchase"), ("Selling price (₹)", "selling"), ("Opening stock", "stock"), ("Low-stock threshold", "low"), ("GST rate % (optional)", "gst")]
        entries = {}
        for r, (label, key) in enumerate(fields):
            tk.Label(win, text=label, bg=WHITE, fg=TEXT, font=("Segoe UI", 10)).grid(row=r, column=0, sticky="w", padx=14, pady=7)
            e = ttk.Entry(win, width=28)
            e.grid(row=r, column=1, padx=14, pady=7)
            entries[key] = e
        entries["category"].insert(0, "General")
        entries["unit"].insert(0, "pcs")
        entries["low"].insert(0, "5")
        entries["gst"].insert(0, "0")

        def save():
            try:
                name = entries["name"].get().strip()
                if not name:
                    raise ValueError("Product name is required.")
                to_paise = lambda x: round(float(x) * 100)
                database.add_product(name, entries["sku"].get(), entries["category"].get(), entries["unit"].get(), to_paise(entries["purchase"].get()), to_paise(entries["selling"].get()), float(entries["stock"].get()), float(entries["low"].get()), float(entries["gst"].get()))
                win.destroy()
                self.refresh()
            except Exception as exc:
                messagebox.showerror("Could not save product", str(exc), parent=win)
        ttk.Button(win, text="Save product", style="Accent.TButton", command=save).grid(row=len(fields), column=0, columnspan=2, pady=14)


if __name__ == "__main__":
    SmartKiranaApp().mainloop()
