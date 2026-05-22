import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime

from database import *

# ==================== CONFIGURATION ====================
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# ==================== MAIN GUI APPLICATION ====================
class ECommerceSystem:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("E-Commerce Store")
        self.root.geometry("1400x800")
        
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (1400 // 2)
        y = (self.root.winfo_screenheight() // 2) - (800 // 2)
        self.root.geometry(f"1400x800+{x}+{y}")
        
        init_database()
        
        self.current_user = None
        self.pending_product = None
        self.main_container = ctk.CTkFrame(self.root, fg_color="#f0f2f5")
        self.main_container.pack(fill="both", expand=True)
        
        self.show_main_screen()
        self.root.mainloop()
    
    def clear_window(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()
    
    def refresh_cart_count(self):
        if self.current_user:
            count = get_cart_count(self.current_user['id'])
            if hasattr(self, 'cart_count_label'):
                self.cart_count_label.configure(text=f"Cart ({count})")
    
    def rebuild_main_screen(self):
        self.clear_window()
        self.show_main_screen()
    
    # ==================== LOGIN POPUP ====================
    def show_login_popup(self, callback_after_login=None):
        popup = ctk.CTkToplevel(self.root)
        popup.title("Login Required")
        popup.geometry("400x420")
        popup.resizable(False, False)
        popup.transient(self.root)
        popup.grab_set()
        popup.focus_force()
        
        popup.update_idletasks()
        x = (popup.winfo_screenwidth() // 2) - (400 // 2)
        y = (popup.winfo_screenheight() // 2) - (420 // 2)
        popup.geometry(f"400x420+{x}+{y}")
        
        ctk.CTkLabel(popup, text="Login Required", font=ctk.CTkFont(size=20, weight="bold"),
                    text_color="#2C3E50").pack(pady=(30, 10))
        ctk.CTkLabel(popup, text="Please login to continue", font=ctk.CTkFont(size=13),
                    text_color="#7F8C8D").pack(pady=(0, 20))
        
        # IMPORTANT: Changed variable names to avoid conflict with function name
        username_entry = ctk.CTkEntry(popup, width=300, height=40, placeholder_text="Username",
                                 fg_color="#F8F9FA", border_color="#E0E0E0")
        username_entry.pack(pady=8)
        
        password_entry = ctk.CTkEntry(popup, width=300, height=40, placeholder_text="Password", show="*",
                                 fg_color="#F8F9FA", border_color="#E0E0E0")
        password_entry.pack(pady=8)
        
        error_label = ctk.CTkLabel(popup, text="", font=ctk.CTkFont(size=11), text_color="#E74C3C")
        error_label.pack(pady=5)
        
        def do_login():
            input_username = username_entry.get().strip()
            input_password = password_entry.get()
            
            if not input_username or not input_password:
                error_label.configure(text="Please enter username and password!")
                return
            
            success, user = login_user(input_username, input_password)
            if success:
                self.current_user = user
                popup.destroy()
                self.rebuild_main_screen()
                self.refresh_cart_count()
                if callback_after_login:
                    callback_after_login()
                messagebox.showinfo("Welcome", f"Welcome back, {user['username']}!")
            else:
                error_label.configure(text="Invalid username or password!")
        
        ctk.CTkButton(popup, text="Login", width=200, height=40,
                     fg_color="#3498DB", hover_color="#2980B9",
                     command=do_login).pack(pady=15)
        
        def show_register():
            popup.destroy()
            self.show_register_popup(callback_after_login)
        
        ctk.CTkButton(popup, text="Create New Account", width=200, height=35,
                     fg_color="transparent", border_width=2, border_color="#27AE60",
                     text_color="#27AE60", hover_color="#E8F8F0",
                     command=show_register).pack(pady=5)
        
        ctk.CTkButton(popup, text="Continue as Guest", width=200, height=35,
                     fg_color="transparent", border_width=2, border_color="#95A5A6",
                     text_color="#95A5A6", hover_color="#F8F9FA",
                     command=popup.destroy).pack(pady=10)
    
    def show_register_popup(self, callback_after_login=None):
        popup = ctk.CTkToplevel(self.root)
        popup.title("Register")
        popup.geometry("450x550")
        popup.resizable(False, False)
        popup.transient(self.root)
        popup.grab_set()
        popup.focus_force()
        
        popup.update_idletasks()
        x = (popup.winfo_screenwidth() // 2) - (450 // 2)
        y = (popup.winfo_screenheight() // 2) - (550 // 2)
        popup.geometry(f"450x550+{x}+{y}")
        
        ctk.CTkLabel(popup, text="Create Account", font=ctk.CTkFont(size=24, weight="bold"),
                    text_color="#2C3E50").pack(pady=(30, 10))
        
        reg_user_entry = ctk.CTkEntry(popup, width=350, height=40, placeholder_text="Username *",
                               fg_color="#F8F9FA", border_color="#E0E0E0")
        reg_user_entry.pack(pady=8)
        
        reg_pass_entry = ctk.CTkEntry(popup, width=350, height=40, placeholder_text="Password *", show="*",
                               fg_color="#F8F9FA", border_color="#E0E0E0")
        reg_pass_entry.pack(pady=8)
        
        reg_confirm_entry = ctk.CTkEntry(popup, width=350, height=40, placeholder_text="Confirm Password *", show="*",
                                  fg_color="#F8F9FA", border_color="#E0E0E0")
        reg_confirm_entry.pack(pady=8)
        
        reg_email_entry = ctk.CTkEntry(popup, width=350, height=40, placeholder_text="Email",
                                fg_color="#F8F9FA", border_color="#E0E0E0")
        reg_email_entry.pack(pady=8)
        
        reg_fullname_entry = ctk.CTkEntry(popup, width=350, height=40, placeholder_text="Full Name",
                                   fg_color="#F8F9FA", border_color="#E0E0E0")
        reg_fullname_entry.pack(pady=8)
        
        error_label = ctk.CTkLabel(popup, text="", font=ctk.CTkFont(size=11), text_color="#E74C3C")
        error_label.pack(pady=5)
        
        def do_register():
            input_username = reg_user_entry.get().strip()
            input_password = reg_pass_entry.get()
            input_confirm = reg_confirm_entry.get()
            input_email = reg_email_entry.get().strip()
            input_fullname = reg_fullname_entry.get().strip()
            
            if not input_username or not input_password:
                error_label.configure(text="Username and Password are required!")
                return
            
            if input_password != input_confirm:
                error_label.configure(text="Passwords do not match!")
                return
            
            if len(input_password) < 4:
                error_label.configure(text="Password must be at least 4 characters!")
                return
            
            success, msg = register_user(input_username, input_password, input_email, input_fullname)
            if success:
                messagebox.showinfo("Success", msg)
                # Auto login after registration
                login_success, user = login_user(input_username, input_password)
                if login_success:
                    self.current_user = user
                    popup.destroy()
                    self.rebuild_main_screen()
                    self.refresh_cart_count()
                    if callback_after_login:
                        callback_after_login()
                    messagebox.showinfo("Welcome", f"Welcome, {user['username']}!")
            else:
                error_label.configure(text=msg)
        
        ctk.CTkButton(popup, text="Register", width=300, height=45,
                     fg_color="#27AE60", hover_color="#1E8449",
                     command=do_register).pack(pady=20)
        
        ctk.CTkButton(popup, text="Back to Login", width=300, height=40,
                     fg_color="transparent", border_width=2, border_color="#3498DB",
                     text_color="#3498DB", command=popup.destroy).pack()
    
    # ==================== MAIN SCREEN ====================
    def show_main_screen(self):
        # Top Header
        header = ctk.CTkFrame(self.main_container, height=80, corner_radius=0, fg_color="#2C3E50")
        header.pack(fill="x")
        
        ctk.CTkLabel(header, text="E-Commerce Store", font=ctk.CTkFont(size=28, weight="bold"),
                    text_color="white").pack(side="left", padx=30, pady=20)
        
        # User info and cart button
        right_frame = ctk.CTkFrame(header, fg_color="transparent")
        right_frame.pack(side="right", padx=30)
        
        if self.current_user:
            ctk.CTkLabel(right_frame, text=f"Welcome, {self.current_user['username']}", 
                        font=ctk.CTkFont(size=12), text_color="#4ecdc4").pack(side="left", padx=10)
            
            ctk.CTkButton(right_frame, text="Logout", width=80, height=35,
                         fg_color="#E74C3C", hover_color="#C0392B",
                         command=self.logout).pack(side="left", padx=5)
        else:
            ctk.CTkLabel(right_frame, text="Not Logged In", 
                        font=ctk.CTkFont(size=12), text_color="#F39C12").pack(side="left", padx=10)
            
            ctk.CTkButton(right_frame, text="Login", width=80, height=35,
                         fg_color="#3498DB", hover_color="#2980B9",
                         command=self.show_login_popup).pack(side="left", padx=5)
        
        self.cart_count_label = ctk.CTkLabel(right_frame, text="Cart (0)", font=ctk.CTkFont(size=14, weight="bold"),
                                            text_color="white")
        self.cart_count_label.pack(side="left", padx=10)
        
        ctk.CTkButton(right_frame, text="View Cart", width=100, height=35,
                     fg_color="#E74C3C", hover_color="#C0392B",
                     command=self.show_cart).pack(side="left", padx=5)
        
        # Main content with sidebar
        content_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Sidebar
        sidebar = ctk.CTkFrame(content_frame, width=220, corner_radius=15, fg_color="white", border_width=1, border_color="#E0E0E0")
        sidebar.pack(side="left", fill="y", padx=(0, 20))
        
        ctk.CTkLabel(sidebar, text="Menu", font=ctk.CTkFont(size=18, weight="bold"),
                    text_color="#2C3E50").pack(pady=15)
        
        nav_buttons = [
            ("Products", self.show_products),
            ("My Orders", self.show_orders),
            ("Checkout", self.show_checkout),
        ]
        
        for text, command in nav_buttons:
            btn = ctk.CTkButton(sidebar, text=text, command=command,
                               fg_color="transparent", text_color="#2C3E50",
                               hover_color="#E8F0FE", anchor="w", height=40,
                               font=ctk.CTkFont(size=13),
                               corner_radius=10)
            btn.pack(pady=5, padx=15, fill="x")
        
        # Main area
        self.main_content = ctk.CTkFrame(content_frame, fg_color="transparent")
        self.main_content.pack(side="right", fill="both", expand=True)
        
        self.show_products()
        if self.current_user:
            self.refresh_cart_count()
    
    def logout(self):
        self.current_user = None
        self.pending_product = None
        self.clear_window()
        self.show_main_screen()
        messagebox.showinfo("Logged Out", "You have been logged out successfully!")
    
    # ==================== PRODUCTS ====================
    def show_products(self):
        for widget in self.main_content.winfo_children():
            widget.destroy()
        
        header_frame = ctk.CTkFrame(self.main_content, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(header_frame, text="All Products", font=ctk.CTkFont(size=24, weight="bold"),
                    text_color="#2C3E50").pack(side="left")
        
        # Search and Filter
        filter_frame = ctk.CTkFrame(self.main_content, fg_color="white", corner_radius=15, border_width=1, border_color="#E0E0E0")
        filter_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(filter_frame, text="Search:", font=ctk.CTkFont(size=13)).pack(side="left", padx=15, pady=10)
        search_entry = ctk.CTkEntry(filter_frame, width=200, height=35, placeholder_text="Product name...",
                                   fg_color="#F8F9FA", border_color="#E0E0E0")
        search_entry.pack(side="left", padx=5)
        
        ctk.CTkLabel(filter_frame, text="Category:", font=ctk.CTkFont(size=13)).pack(side="left", padx=15)
        categories = ["All"] + get_available_categories()
        category_var = ctk.StringVar(value="All")
        category_combo = ctk.CTkComboBox(filter_frame, values=categories, width=150, variable=category_var)
        category_combo.pack(side="left", padx=5)
        
        products_frame = ctk.CTkScrollableFrame(self.main_content, fg_color="transparent")
        products_frame.pack(fill="both", expand=True)
        
        def load_products():
            for widget in products_frame.winfo_children():
                widget.destroy()
            
            search_term = search_entry.get().strip()
            category = category_var.get()
            
            if search_term:
                products = search_products(search_term)
            elif category != "All":
                products = get_products_by_category(category)
            else:
                products = get_all_products()
            
            if not products:
                ctk.CTkLabel(products_frame, text="No products found!", font=ctk.CTkFont(size=16),
                            text_color="#7F8C8D").pack(pady=50)
                return
            
            row_frame = None
            for i, product in enumerate(products):
                if i % 3 == 0:
                    row_frame = ctk.CTkFrame(products_frame, fg_color="transparent")
                    row_frame.pack(fill="x", pady=5)
                
                card = ctk.CTkFrame(row_frame, fg_color="white", corner_radius=12, border_width=1, border_color="#E0E0E0")
                card.pack(side="left", expand=True, fill="both", padx=5, pady=5)
                
                ctk.CTkLabel(card, text=product['name'], font=ctk.CTkFont(size=16, weight="bold"),
                            text_color="#2C3E50").pack(anchor="w", padx=15, pady=(10, 5))
                ctk.CTkLabel(card, text=f"Category: {product['category']}", font=ctk.CTkFont(size=11),
                            text_color="#7F8C8D").pack(anchor="w", padx=15)
                ctk.CTkLabel(card, text=f"Price: Rs. {product['price']:,.0f}", font=ctk.CTkFont(size=14, weight="bold"),
                            text_color="#27AE60").pack(anchor="w", padx=15, pady=(5, 0))
                
                stock_color = "#E74C3C" if product['stock'] < 5 else "#2C3E50"
                ctk.CTkLabel(card, text=f"Stock: {product['stock']}", font=ctk.CTkFont(size=11),
                            text_color=stock_color).pack(anchor="w", padx=15)
                
                qty_frame = ctk.CTkFrame(card, fg_color="transparent")
                qty_frame.pack(fill="x", padx=15, pady=10)
                
                ctk.CTkLabel(qty_frame, text="Qty:", font=ctk.CTkFont(size=12)).pack(side="left")
                qty_var = ctk.StringVar(value="1")
                qty_spin = ctk.CTkEntry(qty_frame, width=60, height=30, textvariable=qty_var,
                                       fg_color="#F8F9FA", border_color="#E0E0E0")
                qty_spin.pack(side="left", padx=5)
                
                def add_to_cart_func(pid=product['product_id'], max_stock=product['stock'], qty_var=qty_var):
                    if not self.current_user:
                        self.pending_product = {'id': pid, 'qty_var': qty_var, 'max_stock': max_stock}
                        self.show_login_popup(self.add_pending_to_cart)
                    else:
                        self.add_to_cart_action(pid, qty_var, max_stock)
                
                ctk.CTkButton(card, text="Add to Cart", width=120, height=32,
                             fg_color="#3498DB", hover_color="#2980B9",
                             command=add_to_cart_func).pack(pady=(0, 10))
        
        ctk.CTkButton(filter_frame, text="Search", width=100, command=load_products,
                     fg_color="#3498DB", hover_color="#2980B9").pack(side="left", padx=5)
        ctk.CTkButton(filter_frame, text="Reset", width=100,
                     command=lambda: [search_entry.delete(0, 'end'), category_var.set("All"), load_products()],
                     fg_color="#95A5A6", hover_color="#7F8C8D").pack(side="left", padx=5)
        
        load_products()
    
    def add_pending_to_cart(self):
        if self.pending_product:
            pid = self.pending_product['id']
            qty_var = self.pending_product['qty_var']
            max_stock = self.pending_product['max_stock']
            self.add_to_cart_action(pid, qty_var, max_stock)
            self.pending_product = None
    
    def add_to_cart_action(self, product_id, qty_var, max_stock):
        try:
            qty_val = qty_var.get().strip()
            if not qty_val:
                qty_val = "1"
            qty = int(qty_val)
            if qty <= 0:
                messagebox.showerror("Error", "Quantity must be at least 1!")
                return
            if qty > max_stock:
                messagebox.showerror("Error", f"Only {max_stock} items available!")
                return
            success, msg = add_to_cart(self.current_user['id'], product_id, qty)
            if success:
                messagebox.showinfo("Success", msg)
                self.refresh_cart_count()
            else:
                messagebox.showerror("Error", msg)
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid quantity!")
    
    # ==================== CART ====================
    def show_cart(self):
        if not self.current_user:
            self.show_login_popup(self.display_cart_after_login)
            return
        self.display_cart()
    
    def display_cart_after_login(self):
        self.display_cart()
        self.refresh_cart_count()
    
    def display_cart(self):
        for widget in self.main_content.winfo_children():
            widget.destroy()
        
        header_frame = ctk.CTkFrame(self.main_content, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(header_frame, text="Your Shopping Cart", font=ctk.CTkFont(size=24, weight="bold"),
                    text_color="#2C3E50").pack(side="left")
        
        cart_items = get_cart_items(self.current_user['id'])
        total = get_cart_total(self.current_user['id'])
        
        if not cart_items:
            ctk.CTkLabel(self.main_content, text="Your cart is empty!", font=ctk.CTkFont(size=16),
                        text_color="#7F8C8D").pack(pady=50)
            ctk.CTkButton(self.main_content, text="Continue Shopping", width=200, height=40,
                         fg_color="#3498DB", command=self.show_products).pack()
            return
        
        items_frame = ctk.CTkFrame(self.main_content, fg_color="white", corner_radius=15, border_width=1, border_color="#E0E0E0")
        items_frame.pack(fill="both", expand=True, pady=(0, 15))
        
        headers_frame = ctk.CTkFrame(items_frame, fg_color="#F8F9FA", corner_radius=10)
        headers_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(headers_frame, text="Product", width=300, font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=10, pady=8)
        ctk.CTkLabel(headers_frame, text="Price", width=100, font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=10)
        ctk.CTkLabel(headers_frame, text="Quantity", width=120, font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=10)
        ctk.CTkLabel(headers_frame, text="Subtotal", width=100, font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=10)
        ctk.CTkLabel(headers_frame, text="Action", width=80, font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=10)
        
        items_scroll = ctk.CTkScrollableFrame(items_frame, fg_color="transparent", height=400)
        items_scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        for item in cart_items:
            item_frame = ctk.CTkFrame(items_scroll, fg_color="#F8F9FA", corner_radius=8)
            item_frame.pack(fill="x", pady=3)
            
            ctk.CTkLabel(item_frame, text=item['product_name'], width=300).pack(side="left", padx=10, pady=10)
            ctk.CTkLabel(item_frame, text=f"Rs. {item['price']:,.0f}", width=100).pack(side="left", padx=10)
            
            qty_var = ctk.StringVar(value=str(item['quantity']))
            qty_spin = ctk.CTkEntry(item_frame, width=70, height=30, textvariable=qty_var,
                                   fg_color="white", border_color="#E0E0E0")
            qty_spin.pack(side="left", padx=10)
            
            def update_qty(pid=item['product_id'], qty_var=qty_var):
                try:
                    qty_val = qty_var.get().strip()
                    if not qty_val:
                        qty_val = "1"
                    qty = int(qty_val)
                    success, msg = update_cart_quantity(self.current_user['id'], pid, qty)
                    if success:
                        self.display_cart()
                        self.refresh_cart_count()
                    else:
                        messagebox.showerror("Error", msg)
                        self.display_cart()
                except ValueError:
                    messagebox.showerror("Error", "Please enter a valid quantity!")
            
            ctk.CTkButton(item_frame, text="Update", width=60, height=28,
                         fg_color="#F39C12", hover_color="#D68910",
                         command=update_qty).pack(side="left", padx=5)
            
            subtotal = item['price'] * item['quantity']
            ctk.CTkLabel(item_frame, text=f"Rs. {subtotal:,.0f}", width=100).pack(side="left", padx=10)
            
            def remove_item(pid=item['product_id']):
                remove_from_cart(self.current_user['id'], pid)
                self.display_cart()
                self.refresh_cart_count()
            
            ctk.CTkButton(item_frame, text="Remove", width=70, height=28,
                         fg_color="#E74C3C", hover_color="#C0392B",
                         command=remove_item).pack(side="left", padx=5)
        
        total_frame = ctk.CTkFrame(self.main_content, fg_color="white", corner_radius=15, border_width=1, border_color="#E0E0E0")
        total_frame.pack(fill="x")
        
        ctk.CTkLabel(total_frame, text=f"Total Amount: Rs. {total:,.0f}", font=ctk.CTkFont(size=20, weight="bold"),
                    text_color="#27AE60").pack(side="left", padx=20, pady=15)
        
        btn_frame = ctk.CTkFrame(total_frame, fg_color="transparent")
        btn_frame.pack(side="right", padx=20)
        
        ctk.CTkButton(btn_frame, text="Continue Shopping", width=150, height=40,
                     fg_color="#3498DB", hover_color="#2980B9",
                     command=self.show_products).pack(side="left", padx=5)
        
        ctk.CTkButton(btn_frame, text="Clear Cart", width=120, height=40,
                     fg_color="#95A5A6", hover_color="#7F8C8D",
                     command=lambda: [clear_cart(self.current_user['id']), self.display_cart(), self.refresh_cart_count()]).pack(side="left", padx=5)
        
        ctk.CTkButton(btn_frame, text="Proceed to Checkout", width=180, height=40,
                     fg_color="#27AE60", hover_color="#1E8449",
                     command=self.show_checkout).pack(side="left", padx=5)
    
    # ==================== CHECKOUT ====================
    def show_checkout(self):
        if not self.current_user:
            self.show_login_popup(self.display_checkout_after_login)
            return
        self.display_checkout()
    
    def display_checkout_after_login(self):
        self.display_checkout()
        self.refresh_cart_count()
    
    def display_checkout(self):
        cart_items = get_cart_items(self.current_user['id'])
        total = get_cart_total(self.current_user['id'])
        
        if not cart_items:
            messagebox.showerror("Error", "Your cart is empty!")
            self.show_products()
            return
        
        for widget in self.main_content.winfo_children():
            widget.destroy()
        
        header_frame = ctk.CTkFrame(self.main_content, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(header_frame, text="Checkout", font=ctk.CTkFont(size=24, weight="bold"),
                    text_color="#2C3E50").pack(side="left")
        
        summary_card = ctk.CTkFrame(self.main_content, fg_color="white", corner_radius=15, border_width=1, border_color="#E0E0E0")
        summary_card.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(summary_card, text="Order Summary", font=ctk.CTkFont(size=18, weight="bold"),
                    text_color="#2C3E50").pack(anchor="w", padx=20, pady=10)
        
        for item in cart_items:
            item_frame = ctk.CTkFrame(summary_card, fg_color="#F8F9FA", corner_radius=8)
            item_frame.pack(fill="x", padx=20, pady=3)
            
            ctk.CTkLabel(item_frame, text=f"{item['product_name']} x {item['quantity']}", width=300).pack(side="left", padx=10, pady=8)
            ctk.CTkLabel(item_frame, text=f"Rs. {item['price'] * item['quantity']:,.0f}", width=150).pack(side="right", padx=10)
        
        ctk.CTkLabel(summary_card, text="-" * 50).pack(pady=5)
        
        total_frame_inner = ctk.CTkFrame(summary_card, fg_color="transparent")
        total_frame_inner.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(total_frame_inner, text="Total Amount:", font=ctk.CTkFont(size=16, weight="bold")).pack(side="left")
        ctk.CTkLabel(total_frame_inner, text=f"Rs. {total:,.0f}", font=ctk.CTkFont(size=16, weight="bold"),
                    text_color="#27AE60").pack(side="right")
        
        info_card = ctk.CTkFrame(self.main_content, fg_color="white", corner_radius=15, border_width=1, border_color="#E0E0E0")
        info_card.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(info_card, text="Customer Information", font=ctk.CTkFont(size=18, weight="bold"),
                    text_color="#2C3E50").pack(anchor="w", padx=20, pady=10)
        
        customer_name = self.current_user.get('full_name') or self.current_user['username']
        ctk.CTkLabel(info_card, text=f"Name: {customer_name}", font=ctk.CTkFont(size=14)).pack(anchor="w", padx=20, pady=5)
        
        def place_order_action():
            success, msg, order_id = place_order(self.current_user['id'], customer_name)
            if success:
                messagebox.showinfo("Success", msg)
                self.refresh_cart_count()
                self.show_orders()
            else:
                messagebox.showerror("Error", msg)
        
        ctk.CTkButton(self.main_content, text="Place Order", width=250, height=50,
                     fg_color="#27AE60", hover_color="#1E8449",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     command=place_order_action).pack(pady=20)
        
        ctk.CTkButton(self.main_content, text="Back to Cart", width=150, height=40,
                     fg_color="#95A5A6", hover_color="#7F8C8D",
                     command=self.show_cart).pack()
    
    # ==================== ORDERS ====================
    def show_orders(self):
        if not self.current_user:
            self.show_login_popup(self.display_orders_after_login)
            return
        self.display_orders()
    
    def display_orders_after_login(self):
        self.display_orders()
    
    def display_orders(self):
        for widget in self.main_content.winfo_children():
            widget.destroy()
        
        header_frame = ctk.CTkFrame(self.main_content, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(header_frame, text="Order History", font=ctk.CTkFont(size=24, weight="bold"),
                    text_color="#2C3E50").pack(side="left")
        
        orders = get_all_orders(self.current_user['id'])
        stats = get_order_summary(self.current_user['id'])
        
        stats_frame = ctk.CTkFrame(self.main_content, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 15))
        
        stat_card1 = ctk.CTkFrame(stats_frame, fg_color="white", corner_radius=12, border_width=1, border_color="#E0E0E0")
        stat_card1.pack(side="left", expand=True, fill="x", padx=5)
        ctk.CTkLabel(stat_card1, text="Total Orders", font=ctk.CTkFont(size=12)).pack(pady=(10, 2))
        ctk.CTkLabel(stat_card1, text=str(stats['total_orders']), font=ctk.CTkFont(size=24, weight="bold"),
                    text_color="#3498DB").pack(pady=(0, 10))
        
        stat_card2 = ctk.CTkFrame(stats_frame, fg_color="white", corner_radius=12, border_width=1, border_color="#E0E0E0")
        stat_card2.pack(side="left", expand=True, fill="x", padx=5)
        ctk.CTkLabel(stat_card2, text="Total Spent", font=ctk.CTkFont(size=12)).pack(pady=(10, 2))
        ctk.CTkLabel(stat_card2, text=f"Rs. {stats['total_revenue']:,.0f}", font=ctk.CTkFont(size=20, weight="bold"),
                    text_color="#27AE60").pack(pady=(0, 10))
        
        if not orders:
            ctk.CTkLabel(self.main_content, text="No orders placed yet!", font=ctk.CTkFont(size=16),
                        text_color="#7F8C8D").pack(pady=50)
            ctk.CTkButton(self.main_content, text="Start Shopping", width=200, height=40,
                         fg_color="#3498DB", command=self.show_products).pack()
            return
        
        orders_frame = ctk.CTkScrollableFrame(self.main_content, fg_color="white", corner_radius=15, border_width=1, border_color="#E0E0E0")
        orders_frame.pack(fill="both", expand=True)
        
        for order in orders:
            order_card = ctk.CTkFrame(orders_frame, fg_color="#F8F9FA", corner_radius=10, border_width=1, border_color="#E0E0E0")
            order_card.pack(fill="x", padx=10, pady=5)
            
            order_header = ctk.CTkFrame(order_card, fg_color="transparent")
            order_header.pack(fill="x", padx=15, pady=(10, 5))
            
            ctk.CTkLabel(order_header, text=f"Order ID: {order['order_id']}", font=ctk.CTkFont(size=13, weight="bold"),
                        text_color="#2C3E50").pack(side="left")
            ctk.CTkLabel(order_header, text=order['order_date'][:19], font=ctk.CTkFont(size=11),
                        text_color="#7F8C8D").pack(side="right")
            
            # Get order items - FIXED: order_items is a list of dictionaries
            order_items_result = get_order_details(order['order_id'])[1]  # Second return value is items
            
            for single_item in order_items_result:
                item_row = ctk.CTkFrame(order_card, fg_color="transparent")
                item_row.pack(fill="x", padx=30, pady=2)
                
                ctk.CTkLabel(item_row, text=f"- {single_item['product_name']} x {single_item['quantity']}", 
                            font=ctk.CTkFont(size=12)).pack(side="left")
                ctk.CTkLabel(item_row, text=f"Rs. {single_item['price'] * single_item['quantity']:,.0f}", 
                            font=ctk.CTkFont(size=12)).pack(side="right")
            
            total_line = ctk.CTkFrame(order_card, fg_color="transparent")
            total_line.pack(fill="x", padx=15, pady=(5, 10))
            
            ctk.CTkLabel(total_line, text="Total:", font=ctk.CTkFont(size=13, weight="bold")).pack(side="left")
            ctk.CTkLabel(total_line, text=f"Rs. {order['total_amount']:,.0f}", 
                        font=ctk.CTkFont(size=13, weight="bold"),
                        text_color="#27AE60").pack(side="right")
            
            status_color = "#27AE60" if order['status'] == "Completed" else "#F39C12"
            ctk.CTkLabel(total_line, text=f"Status: {order['status']}", 
                        font=ctk.CTkFont(size=11), text_color=status_color).pack(side="left", padx=20)

# ==================== RUN ====================
if __name__ == "__main__":
    app = ECommerceSystem()