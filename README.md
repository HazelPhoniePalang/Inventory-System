# Grocery Sales & Inventory System

A PyQt6-based desktop application for managing grocery store operations, including user authentication, inventory management, point-of-sale transactions, and sales reporting.

## Features

### User Management
- **Login System** – Role-based authentication for Admin and Cashier users
- **User Accounts** – Admin can create, edit, and delete user accounts
- **User Storage** – Credentials stored securely in `users.csv`

### Admin Features
- **Product Management** – Add, edit, and delete products from inventory
- **Stock Alerts** – Real-time notifications for low-stock items
- **Expiry Alerts** – Track and alert on items nearing expiration
- **Reports** – Generate and view sales reports and inventory summaries

### Cashier Features
- **Barcode Scanning** – Manual barcode entry (simulated scanning)
- **Shopping Cart** – Add products to cart with quantity adjustments
- **Checkout** – Process sales transactions
- **Receipt Management** – Print receipts and save transaction data

### Database
- **CSV-based Storage** – Simple file-based database for easy portability
  - `products.csv` – Product catalog with prices, stock, and expiry dates
  - `users.csv` – User account credentials and roles
  - `sales.csv` – Transaction history

## Prerequisites

- **Python 3.6+**
- **PyQt6**

## Installation

1. **Install PyQt6:**
   ```bash
   pip install PyQt6
   ```

2. **Download the application:**
   - Place `freshub_grocery_system.py` in your desired folder

3. **Run the application:**
   ```bash
   python freshub_grocery_system.py
   ```

## First Run

When you launch the application for the first time, it will automatically generate sample CSV files:
- `products.csv`
- `users.csv`
- `sales.csv`

No manual setup is required.

## How to Use

### Logging In
1. Launch the application
2. Enter your username and password
3. Select your role (Admin or Cashier)
4. Click **Login**

### For Admins
- **Manage Products** – Add new products, edit prices and stock, delete obsolete items
- **Manage Users** – Create cashier accounts, modify user details, remove users
- **View Alerts** – Check low-stock and expiring product notifications
- **Generate Reports** – View sales summaries and inventory status

### For Cashiers
1. **Scan Products** – Type the product barcode and press Enter
2. **Add to Cart** – Products are added with quantity = 1 (adjust as needed)
3. **Review Cart** – Verify items, quantities, and prices
4. **Checkout** – Process payment
5. **Print/Save Receipt** – Generate a receipt for the customer

## Important Notes

### Barcode Scanning
- Barcode scanning is **simulated** – you manually type the barcode number and press Enter
- Make sure barcodes in `products.csv` match what you enter at checkout

### Date Format
- All expiry dates use **YYYY-MM-DD** format (e.g., `2025-12-31`)
- Dates outside this format may not be recognized correctly

### CSV File Structure
Ensure your CSV files follow these formats:

**products.csv:**
```
product_id,name,barcode,price,quantity,expiry_date
```

**users.csv:**
```
username,password,role
```

**sales.csv:**
```
transaction_id,username,product_id,quantity,price,date
```

## File Structure

```
your-folder/
├── freshub_grocery_system.py    (main application)
├── products.csv                 (auto-generated)
├── users.csv                    (auto-generated)
└── sales.csv                    (auto-generated)
```

## Troubleshooting

- **Application won't start** – Ensure PyQt6 is installed: `pip install PyQt6`
- **CSV files not created** – Check folder permissions; the app needs write access
- **Barcode not found** – Verify the barcode exists in `products.csv` and matches your entry exactly

## Future Enhancements

- Database integration (SQLite/MySQL instead of CSV)
- Barcode scanner hardware support
- Advanced reporting and analytics
- User activity logging
- Price history tracking

---

**Version:** 1.0  
**Last Updated:** 2026
