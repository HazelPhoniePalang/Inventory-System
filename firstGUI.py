"""
Grocery Sales & Inventory System
Single-file PyQt6 application using CSV as database.

Features:
- Login (admin / cashier) using users.csv
- Admin: manage products (add/edit/delete), user accounts, view alerts, generate reports
- Cashier: scan barcodes (manual input), add to cart, checkout, print/save receipt
- CSV files: products.csv, users.csv, sales.csv
- Low-stock and expiry alerts

How to run:
1. Install PyQt6: pip install PyQt6
2. Place this file in a folder and run: python freshub_grocery_system.py
3. Sample CSVs will be created automatically if missing.

Notes:
- Barcode scanning is simulated by typing barcode value and pressing Enter.
- Expiry dates use YYYY-MM-DD format.

"""

import csv
import os
import sys
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation

from PyQt6.QtCore import Qt, QDate
from PyQt6.QtWidgets import (
    QApplication, QWidget, QMainWindow, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QMessageBox, QTableWidget, QTableWidgetItem,
    QComboBox, QSpinBox, QDateEdit, QFileDialog, QTextEdit
)

# --- File paths ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRODUCTS_CSV = os.path.join(BASE_DIR, 'products.csv')
USERS_CSV = os.path.join(BASE_DIR, 'users.csv')
SALES_CSV = os.path.join(BASE_DIR, 'sales.csv')
RECEIPTS_DIR = os.path.join(BASE_DIR, 'receipts')

os.makedirs(RECEIPTS_DIR, exist_ok=True)

# --- CSV helpers ---

def ensure_csv_files():
    # Create users.csv with default admin and cashier
    if not os.path.exists(USERS_CSV):
        with open(USERS_CSV, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['username','password','role'])
            writer.writeheader()
            writer.writerow({'username':'admin','password':'admin123','role':'admin'})
            writer.writerow({'username':'cashier','password':'cashier123','role':'cashier'})

    # Create products.csv with example rows
    if not os.path.exists(PRODUCTS_CSV):
        with open(PRODUCTS_CSV, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['barcode','name','price','stock','expiry']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerow({'barcode':'10001','name':'Lucky Me Pancit Canton','price':'25.00','stock':'50','expiry': (datetime.now()+timedelta(days=120)).strftime('%Y-%m-%d')})
            writer.writerow({'barcode':'10002','name':'Coke 1.5L','price':'90.00','stock':'30','expiry': (datetime.now()+timedelta(days=365)).strftime('%Y-%m-%d')})

    # Create sales.csv
    if not os.path.exists(SALES_CSV):
        with open(SALES_CSV, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['sale_id','date','cashier','items','total'])
            writer.writeheader()


def read_csv(filepath):
    if not os.path.exists(filepath):
        return []
    with open(filepath, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return list(reader)


def write_csv(filepath, rows, fieldnames):
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


# --- Data access functions ---

def load_products():
    return read_csv(PRODUCTS_CSV)


def save_products(products):
    fieldnames = ['barcode','name','price','stock','expiry']
    write_csv(PRODUCTS_CSV, products, fieldnames)


def load_users():
    return read_csv(USERS_CSV)


def save_users(users):
    fieldnames = ['username','password','role']
    write_csv(USERS_CSV, users, fieldnames)


def append_sale(sale_row):
    exists = os.path.exists(SALES_CSV)
    with open(SALES_CSV, 'a', newline='', encoding='utf-8') as f:
        fieldnames = ['sale_id','date','cashier','items','total']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not exists:
            writer.writeheader()
        writer.writerow(sale_row)


# --- Business logic helpers ---

def find_product(products, barcode):
    for p in products:
        if p['barcode'] == barcode:
            return p
    return None


def generate_sale_id():
    now = datetime.now()
    return now.strftime('%Y%m%d%H%M%S')


# --- GUI Components ---

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Freshub Davao - Login')
        self.setup_ui()

    def setup_ui(self):
        v = QVBoxLayout()
        v.addWidget(QLabel('Username'))
        self.username = QLineEdit()
        v.addWidget(self.username)

        v.addWidget(QLabel('Password'))
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        v.addWidget(self.password)

        self.msg = QLabel('')
        v.addWidget(self.msg)

        h = QHBoxLayout()
        self.login_btn = QPushButton('Login')
        self.login_btn.clicked.connect(self.handle_login)
        h.addWidget(self.login_btn)

        self.quit_btn = QPushButton('Quit')
        self.quit_btn.clicked.connect(QApplication.instance().quit)
        h.addWidget(self.quit_btn)

        v.addLayout(h)
        self.setLayout(v)

    def handle_login(self):
        username = self.username.text().strip()
        password = self.password.text().strip()
        users = load_users()
        for u in users:
            if u['username'] == username and u['password'] == password:
                role = u['role']
                self.msg.setText(f'Logged in as {role}')
                self.open_main(role, username)
                return
        QMessageBox.warning(self, 'Login failed', 'Invalid credentials')

    def open_main(self, role, username):
        self.main = MainWindow(role, username)
        self.main.show()
        self.close()


class MainWindow(QMainWindow):
    def __init__(self, role, username):
        super().__init__()
        self.role = role
        self.username = username
        self.setWindowTitle(f'Freshub Davao - {role.title()}')
        self.resize(900, 600)
        self.products = load_products()
        self.setup_ui()
        self.refresh_products_table()
        self.check_alerts()

    def setup_ui(self):
        container = QWidget()
        main_layout = QVBoxLayout()

        header = QHBoxLayout()
        header.addWidget(QLabel(f'Logged in: {self.username} ({self.role})'))

        logout_btn = QPushButton('Logout')
        logout_btn.clicked.connect(self.logout)
        header.addWidget(logout_btn)

        main_layout.addLayout(header)

        # Tabs by role - simple: show/hide admin controls
        if self.role == 'admin':
            admin_layout = QHBoxLayout()
            admin_layout.addWidget(QLabel('Admin Controls:'))
            add_prod_btn = QPushButton('Add Product')
            add_prod_btn.clicked.connect(self.open_add_product)
            admin_layout.addWidget(add_prod_btn)

            manage_users_btn = QPushButton('Manage Users')
            manage_users_btn.clicked.connect(self.open_manage_users)
            admin_layout.addWidget(manage_users_btn)

            reports_btn = QPushButton('Generate Reports')
            reports_btn.clicked.connect(self.open_reports)
            admin_layout.addWidget(reports_btn)

            main_layout.addLayout(admin_layout)

        # Cashier controls
        if self.role == 'cashier' or self.role == 'admin':
            cashier_layout = QHBoxLayout()
            cashier_layout.addWidget(QLabel('Cashier Terminal:'))
            open_pos_btn = QPushButton('Open POS')
            open_pos_btn.clicked.connect(self.open_pos)
            cashier_layout.addWidget(open_pos_btn)
            main_layout.addLayout(cashier_layout)

        # Products table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(['Barcode','Name','Price','Stock','Expiry'])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        main_layout.addWidget(self.table)

        # Product edit controls (admin)
        if self.role == 'admin':
            edit_layout = QHBoxLayout()
            self.edit_barcode = QLineEdit()
            self.edit_barcode.setPlaceholderText('Enter barcode to edit')
            edit_layout.addWidget(self.edit_barcode)
            load_btn = QPushButton('Load')
            load_btn.clicked.connect(self.load_product_for_edit)
            edit_layout.addWidget(load_btn)

            delete_btn = QPushButton('Delete')
            delete_btn.clicked.connect(self.delete_product)
            edit_layout.addWidget(delete_btn)

            main_layout.addLayout(edit_layout)

        container.setLayout(main_layout)
        self.setCentralWidget(container)

    def refresh_products_table(self):
        self.products = load_products()
        self.table.setRowCount(len(self.products))
        for r, p in enumerate(self.products):
            self.table.setItem(r, 0, QTableWidgetItem(p['barcode']))
            self.table.setItem(r, 1, QTableWidgetItem(p['name']))
            self.table.setItem(r, 2, QTableWidgetItem(p['price']))
            self.table.setItem(r, 3, QTableWidgetItem(p['stock']))
            self.table.setItem(r, 4, QTableWidgetItem(p.get('expiry','')))

    def open_add_product(self):
        self.add_win = AddEditProductWindow(parent=self)
        self.add_win.show()

    def open_manage_users(self):
        self.user_win = ManageUsersWindow(parent=self)
        self.user_win.show()

    def open_reports(self):
        self.report_win = ReportsWindow(parent=self)
        self.report_win.show()

    def open_pos(self):
        self.pos_win = POSWindow(parent=self, cashier=self.username)
        self.pos_win.show()

    def load_product_for_edit(self):
        barcode = self.edit_barcode.text().strip()
        p = find_product(self.products, barcode)
        if not p:
            QMessageBox.warning(self, 'Not found', 'Product not found')
            return
        self.edit_win = AddEditProductWindow(parent=self, product=p)
        self.edit_win.show()

    def delete_product(self):
        barcode = self.edit_barcode.text().strip()
        p = find_product(self.products, barcode)
        if not p:
            QMessageBox.warning(self, 'Not found', 'Product not found')
            return
        confirm = QMessageBox.question(self, 'Confirm', f'Delete {p["name"]}?')
        if confirm == QMessageBox.StandardButton.Yes:
            self.products = [x for x in self.products if x['barcode'] != barcode]
            save_products(self.products)
            self.refresh_products_table()

    def logout(self):
        self.login = LoginWindow()
        self.login.show()
        self.close()

    def check_alerts(self):
        msgs = []
        today = datetime.now().date()
        for p in self.products:
            try:
                stock = int(p.get('stock', '0'))
            except ValueError:
                stock = 0
            if stock <= 5:
                msgs.append(f'LOW STOCK: {p["name"]} ({stock} left)')
            expiry_str = p.get('expiry','')
            if expiry_str:
                try:
                    exp = datetime.strptime(expiry_str, '%Y-%m-%d').date()
                    if exp <= today + timedelta(days=7):
                        days = (exp - today).days
                        msgs.append(f'EXPIRY ALERT: {p["name"]} expires in {days} day(s)')
                except Exception:
                    pass
        if msgs:
            QMessageBox.information(self, 'Alerts', '\n'.join(msgs))


class AddEditProductWindow(QWidget):
    def __init__(self, parent=None, product=None):
        super().__init__()
        self.parent = parent
        self.product = product
        self.setWindowTitle('Add / Edit Product')
        self.setup_ui()
        if product:
            self.load_product(product)

    def setup_ui(self):
        v = QVBoxLayout()
        v.addWidget(QLabel('Barcode'))
        self.barcode = QLineEdit()
        v.addWidget(self.barcode)

        v.addWidget(QLabel('Name'))
        self.name = QLineEdit()
        v.addWidget(self.name)

        v.addWidget(QLabel('Price'))
        self.price = QLineEdit()
        v.addWidget(self.price)

        v.addWidget(QLabel('Stock'))
        self.stock = QSpinBox()
        self.stock.setMaximum(1000000)
        v.addWidget(self.stock)

        v.addWidget(QLabel('Expiry (YYYY-MM-DD)'))
        self.expiry = QDateEdit()
        self.expiry.setCalendarPopup(True)
        self.expiry.setDate(QDate.currentDate())
        v.addWidget(self.expiry)

        h = QHBoxLayout()
        save_btn = QPushButton('Save')
        save_btn.clicked.connect(self.save)
        h.addWidget(save_btn)
        cancel_btn = QPushButton('Cancel')
        cancel_btn.clicked.connect(self.close)
        h.addWidget(cancel_btn)
        v.addLayout(h)
        self.setLayout(v)

    def load_product(self, p):
        self.barcode.setText(p['barcode'])
        self.barcode.setEnabled(False)
        self.name.setText(p['name'])
        self.price.setText(p['price'])
        try:
            self.stock.setValue(int(p.get('stock','0')))
        except Exception:
            self.stock.setValue(0)
        if p.get('expiry'):
            try:
                dt = datetime.strptime(p['expiry'], '%Y-%m-%d')
                self.expiry.setDate(QDate(dt.year, dt.month, dt.day))
            except Exception:
                pass

    def save(self):
        barcode = self.barcode.text().strip()
        name = self.name.text().strip()
        price_text = self.price.text().strip()
        try:
            price = Decimal(price_text)
        except (InvalidOperation, ValueError):
            QMessageBox.warning(self, 'Invalid', 'Price must be a number')
            return
        stock = str(self.stock.value())
        expiry_qdate = self.expiry.date()
        expiry = expiry_qdate.toString('yyyy-MM-dd')

        products = load_products()
        existing = find_product(products, barcode)
        if existing:
            # update
            existing['name'] = name
            existing['price'] = f'{price:.2f}'
            existing['stock'] = stock
            existing['expiry'] = expiry
        else:
            products.append({'barcode':barcode,'name':name,'price':f'{price:.2f}','stock':stock,'expiry':expiry})
        save_products(products)
        if self.parent:
            self.parent.refresh_products_table()
        self.close()


class ManageUsersWindow(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent
        self.setWindowTitle('Manage Users')
        self.setup_ui()
        self.load_users()

    def setup_ui(self):
        v = QVBoxLayout()
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(['Username','Role','Password'])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        v.addWidget(self.table)

        h = QHBoxLayout()
        self.new_user = QLineEdit()
        self.new_user.setPlaceholderText('username')
        h.addWidget(self.new_user)
        self.new_pass = QLineEdit()
        self.new_pass.setPlaceholderText('password')
        h.addWidget(self.new_pass)
        self.new_role = QComboBox()
        self.new_role.addItems(['admin','cashier'])
        h.addWidget(self.new_role)
        add_btn = QPushButton('Add')
        add_btn.clicked.connect(self.add_user)
        h.addWidget(add_btn)
        delete_btn = QPushButton('Delete selected')
        delete_btn.clicked.connect(self.delete_selected)
        h.addWidget(delete_btn)
        v.addLayout(h)
        self.setLayout(v)

    def load_users(self):
        users = load_users()
        self.table.setRowCount(len(users))
        for r,u in enumerate(users):
            self.table.setItem(r,0,QTableWidgetItem(u['username']))
            self.table.setItem(r,1,QTableWidgetItem(u['role']))
            self.table.setItem(r,2,QTableWidgetItem(u['password']))

    def add_user(self):
        username = self.new_user.text().strip()
        password = self.new_pass.text().strip()
        role = self.new_role.currentText()
        if not username or not password:
            QMessageBox.warning(self, 'Invalid', 'Enter username and password')
            return
        users = load_users()
        if any(u['username']==username for u in users):
            QMessageBox.warning(self, 'Exists', 'Username already exists')
            return
        users.append({'username':username,'password':password,'role':role})
        save_users(users)
        self.load_users()

    def delete_selected(self):
        row = self.table.currentRow()
        if row < 0:
            return
        username = self.table.item(row,0).text()
        users = load_users()
        users = [u for u in users if u['username']!=username]
        save_users(users)
        self.load_users()


class ReportsWindow(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.setWindowTitle('Reports')
        self.setup_ui()

    def setup_ui(self):
        v = QVBoxLayout()
        v.addWidget(QLabel('Generate sales report (CSV)'))
        h = QHBoxLayout()
        self.from_date = QDateEdit()
        self.from_date.setCalendarPopup(True)
        self.from_date.setDate(QDate.currentDate().addDays(-7))
        h.addWidget(self.from_date)
        self.to_date = QDateEdit()
        self.to_date.setCalendarPopup(True)
        self.to_date.setDate(QDate.currentDate())
        h.addWidget(self.to_date)
        gen_btn = QPushButton('Generate')
        gen_btn.clicked.connect(self.generate)
        h.addWidget(gen_btn)
        v.addLayout(h)
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        v.addWidget(self.output)
        self.setLayout(v)

    def generate(self):
        from_dt = datetime.strptime(self.from_date.date().toString('yyyy-MM-dd'), '%Y-%m-%d')
        to_dt = datetime.strptime(self.to_date.date().toString('yyyy-MM-dd'), '%Y-%m-%d')
        sales = read_csv(SALES_CSV)
        filtered = []
        total = Decimal('0')
        for s in sales:
            try:
                sd = datetime.strptime(s['date'], '%Y-%m-%d %H:%M:%S')
            except Exception:
                continue
            if from_dt <= sd <= to_dt + timedelta(days=1):
                filtered.append(s)
                try:
                    total += Decimal(s.get('total','0'))
                except Exception:
                    pass
        # Save report
        report_path = QFileDialog.getSaveFileName(self, 'Save report as', BASE_DIR, 'CSV Files (*.csv)')[0]
        if report_path:
            fieldnames = ['sale_id','date','cashier','items','total']
            write_csv(report_path, filtered, fieldnames)
            self.output.setPlainText(f'Saved {len(filtered)} sales. Total: {total:.2f}\nSaved to: {report_path}')
        else:
            self.output.setPlainText(f'Found {len(filtered)} sales. Total: {total:.2f}')


class POSWindow(QWidget):
    def __init__(self, parent=None, cashier='cashier'):
        super().__init__()
        self.parent = parent
        self.cashier = cashier
        self.setWindowTitle('POS - Freshub Davao')
        self.cart = []  # list of dicts: barcode, name, price, qty
        self.setup_ui()
        self.products = load_products()

    def setup_ui(self):
        v = QVBoxLayout()
        h_scan = QHBoxLayout()
        h_scan.addWidget(QLabel('Scan / Enter barcode'))
        self.scan_input = QLineEdit()
        self.scan_input.returnPressed.connect(self.scan_barcode)
        h_scan.addWidget(self.scan_input)
        v.addLayout(h_scan)

        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(4)
        self.cart_table.setHorizontalHeaderLabels(['Barcode','Name','Qty','Price'])
        v.addWidget(self.cart_table)

        h_actions = QHBoxLayout()
        remove_btn = QPushButton('Remove selected')
        remove_btn.clicked.connect(self.remove_selected)
        h_actions.addWidget(remove_btn)
        clear_btn = QPushButton('Clear cart')
        clear_btn.clicked.connect(self.clear_cart)
        h_actions.addWidget(clear_btn)
        v.addLayout(h_actions)

        h_total = QHBoxLayout()
        self.total_label = QLabel('Total: 0.00')
        h_total.addWidget(self.total_label)
        pay_btn = QPushButton('Checkout')
        pay_btn.clicked.connect(self.checkout)
        h_total.addWidget(pay_btn)
        v.addLayout(h_total)

        self.setLayout(v)

    def scan_barcode(self):
        code = self.scan_input.text().strip()
        if not code:
            return
        products = load_products()
        p = find_product(products, code)
        if not p:
            QMessageBox.warning(self, 'Not found', 'Product not found')
            return
        # add to cart or increment qty
        for item in self.cart:
            if item['barcode'] == code:
                item['qty'] += 1
                break
        else:
            try:
                price = float(p['price'])
            except Exception:
                price = 0.0
            self.cart.append({'barcode':code,'name':p['name'],'qty':1,'price':price})
        self.scan_input.clear()
        self.refresh_cart()

    def refresh_cart(self):
        self.cart_table.setRowCount(len(self.cart))
        total = 0.0
        for r, it in enumerate(self.cart):
            self.cart_table.setItem(r,0,QTableWidgetItem(it['barcode']))
            self.cart_table.setItem(r,1,QTableWidgetItem(it['name']))
            self.cart_table.setItem(r,2,QTableWidgetItem(str(it['qty'])))
            line = it['qty'] * it['price']
            self.cart_table.setItem(r,3,QTableWidgetItem(f'{line:.2f}'))
            total += line
        self.total_label.setText(f'Total: {total:.2f}')

    def remove_selected(self):
        r = self.cart_table.currentRow()
        if r < 0:
            return
        del self.cart[r]
        self.refresh_cart()

    def clear_cart(self):
        self.cart = []
        self.refresh_cart()

    def checkout(self):
        if not self.cart:
            QMessageBox.warning(self, 'Empty', 'Cart is empty')
            return
        # Update product stocks
        products = load_products()
        # Check stock availability
        for it in self.cart:
            p = find_product(products, it['barcode'])
            if not p:
                QMessageBox.warning(self, 'Error', f'Product missing: {it["name"]}')
                return
            try:
                stock = int(p.get('stock','0'))
            except Exception:
                stock = 0
            if it['qty'] > stock:
                QMessageBox.warning(self, 'Stock', f'Not enough stock for {it["name"]}')
                return
        # Deduct
        for it in self.cart:
            p = find_product(products, it['barcode'])
            p['stock'] = str(int(p.get('stock','0')) - it['qty'])
        save_products(products)
        # Record sale
        sale_id = generate_sale_id()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        items_str = ';'.join([f"{i['barcode']}|{i['qty']}|{i['price']}" for i in self.cart])
        total = sum(i['qty']*i['price'] for i in self.cart)
        append_sale({'sale_id':sale_id,'date':now,'cashier':self.cashier,'items':items_str,'total':f'{total:.2f}'})
        # Save receipt file
        receipt_path = os.path.join(RECEIPTS_DIR, f'receipt_{sale_id}.txt')
        with open(receipt_path, 'w', encoding='utf-8') as rf:
            rf.write('Freshub Davao\n')
            rf.write(f'Sale ID: {sale_id}\n')
            rf.write(f'Date: {now}\n')
            rf.write(f'Cashier: {self.cashier}\n')
            rf.write('\nItems:\n')
            for i in self.cart:
                rf.write(f"{i['name']} x{i['qty']} @ {i['price']:.2f} = {i['qty']*i['price']:.2f}\n")
            rf.write('\n')
            rf.write(f'Total: {total:.2f}\n')
        QMessageBox.information(self, 'Done', f'Transaction saved. Receipt: {receipt_path}')
        self.cart = []
        self.refresh_cart()
        if self.parent:
            self.parent.refresh_products_table()


# --- Main ---

def main():
    ensure_csv_files()
    app = QApplication(sys.argv)
    login = LoginWindow()
    login.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
