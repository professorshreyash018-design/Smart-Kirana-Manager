"""UPI QR request helper for Smart Kirana Pro.

A generated QR only starts a payment request. It is NOT proof of payment.
Install requirements.txt to enable PNG QR generation.
"""
from decimal import Decimal, InvalidOperation
from urllib.parse import urlencode
from pathlib import Path


def build_upi_uri(vpa: str, payee_name: str, amount_rupees, invoice_ref: str, note: str = "Kirana purchase") -> str:
    vpa = (vpa or "").strip()
    if "@" not in vpa or any(ch.isspace() for ch in vpa):
        raise ValueError("Enter the shop's valid UPI ID (VPA).")
    if not payee_name.strip() or not invoice_ref.strip():
        raise ValueError("Payee name and invoice reference are required.")
    try:
        amount = Decimal(str(amount_rupees)).quantize(Decimal("0.01"))
    except InvalidOperation as exc:
        raise ValueError("Invalid payment amount.") from exc
    if amount <= 0:
        raise ValueError("Payment amount must be greater than zero.")
    params = {
        "pa": vpa,
        "pn": payee_name.strip(),
        "am": f"{amount:.2f}",
        "cu": "INR",
        "tn": note.strip()[:80],
        "tr": invoice_ref.strip()[:35],
    }
    return "upi://pay?" + urlencode(params)


def save_upi_qr(uri: str, output_path) -> Path:
    try:
        import qrcode
    except ImportError as exc:
        raise RuntimeError("QR support is not installed. Run: pip install -r requirements.txt") from exc
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    image = qrcode.make(uri)
    image.save(path)
    return path
