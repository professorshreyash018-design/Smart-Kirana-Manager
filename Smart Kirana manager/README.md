# Smart Kirana Pro — branded development build

A local-first Windows shop-management starter built with Python, Tkinter and SQLite.

## What's included in this build
- Refreshed navy, Royal Blue and Neon Lime interface theme.
- Custom Smart Kirana Pro brand mark in the app header and Windows icon.
- Dashboard with product, low-stock and recorded-sales summaries.
- Product inventory and Add Product form.
- First POS workflow: product search, cart, quantity selection, total calculation and sale recording.
- Cash checkout and operator-assisted UPI pending/confirmation flow.
- Save a simple text invoice after checkout.

## Run
1. Install Python 3.10 or newer from https://www.python.org/downloads/windows/ and select **Add Python to PATH**.
2. Open Command Prompt in this folder.
3. Run `py -m pip install -r requirements.txt`.
4. Run `py app.py`.

## Existing database
The app creates/uses `data/smart_kirana.db` beside the application. Copy your existing `data` folder into this project folder before running if you want to bring over your current shop data. Keep a backup first.

## UPI safety
- UPI checkout creates a PENDING payment first.
- Only mark it confirmed after independently checking the credit in the merchant's own bank/UPI app.
- A QR scan, customer screenshot, SMS, or customer-provided reference alone is not proof of receipt.
- Never ask for or store a UPI PIN, OTP, password, or customer banking credentials.
- Automatic provider verification is not included; it requires approved merchant onboarding and a secure server-side integration.

## Scope and limitations
This is a development build, not a finished commercial POS/accounting product. Test with sample data and keep backups. It is not GST-certified, does not file GST returns, and the current invoice export is a basic text copy, not a tax invoice template. The current UPI flow is manual, not automatic. The POS workflow should be tested carefully before any real shop use.
