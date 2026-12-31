# 🛒 Smart Kirana Pro

**Smart billing. Smarter inventory. Better shop management.**

Smart Kirana Pro is a Windows desktop application designed to help small retail shops and kirana stores manage their products, inventory and everyday billing from one place.

Built with Python and SQLite, the application is designed to work offline.

---

## ✨ Features

### 📊 Dashboard
- View total products.
- Monitor low-stock products.
- View today's recorded sales.

### 📦 Product & Inventory Management
- Add new products.
- Store product names, categories and prices.
- Manage stock quantities.
- View available inventory.

### 🧾 POS Billing
- Search and select products.
- Add products to a shopping cart.
- Manage item quantities.
- Calculate bill totals automatically.
- Record cash and UPI payments.

### 💳 Payment Management
- Cash payment recording.
- UPI payment request support.
- Manual UPI payment confirmation.
- Pending payment handling.

### 🗄️ Local Database
- SQLite database.
- Offline data storage.
- Local product and transaction records.

---

## 🖥️ System Requirements

| Requirement | Details |
|---|---|
| Operating System | Windows 10 / Windows 11 |
| Language | Python |
| Database | SQLite |
| Internet | Not required for basic offline operations |
| Python packages | Listed in `requirements.txt` |

---

## 🚀 Installation

### 1. Download the project

Download or clone this repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Alternatively, download the repository as a ZIP and extract it.

### 2. Open the project folder

Open Command Prompt inside the extracted project directory.

### 3. Install dependencies

```bash
py -m pip install -r requirements.txt
```

### 4. Run the application

```bash
py app.py
```

The Smart Kirana Pro application should now open.

---

## 📁 Project Structure

```text
SmartKiranaPro/
│
├── app.py
├── database.py
├── upi.py
├── requirements.txt
├── README.md
│
├── assets/
│   └── smart_kirana_logo.png
│
└── data/
    └── Local database files
```

*The database folder may be created automatically when the application initializes.*

---

## 💳 UPI Payment Information

Smart Kirana Pro supports UPI payment request generation and manual payment confirmation.

**Important:** Scanning a UPI QR code does not automatically prove that a payment was successful. The merchant must independently verify the transaction using their bank or UPI application.

Automatic payment verification through a payment provider is not included in this development release.

Never share or store UPI PINs, OTPs or banking passwords in the application.

---

## 🔒 Data & Privacy

- Shop data is stored locally using SQLite.
- Basic offline operations do not require an online account.
- Keep regular backups of your database.
- Do not share your database files publicly if they contain real customer or transaction information.

---

## 🚧 Development Status

Smart Kirana Pro is an evolving project.

The current development build includes dashboard, product inventory, POS billing basics, cash and manual UPI payment recording, and basic invoice export.

### Planned improvements

- Professional PDF invoices.
- Thermal printer support.
- Customer management.
- Supplier and purchase management.
- Udhaar (credit) management.
- Detailed income and expense reports.
- Advanced accounting features.
- Secure automatic UPI payment verification.
- Backup and restore interface.
- Improved user management.

---

## ⚠️ Important Notice

This is an early development release. Test the software with sample data before using it for actual shop transactions.

The current release does not claim GST compliance, certified accounting functionality or automatic UPI payment verification.

---

## 🏷️ Project Information

**Product:** Smart Kirana Pro  
**Platform:** Windows Desktop  
**Technology:** Python, Tkinter and SQLite  
**Developer / Brand:** TechChip Digital  
**Project Type:** Retail Management Software

---

## 💙 Developed by TechChip Digital

Building useful digital tools and software to make everyday work easier.

**Smart Kirana Pro — One Shop. One System. Complete Control.**
