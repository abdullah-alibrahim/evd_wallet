import frappe
from . import __version__ as app_version

app_name = "evd_wallet"
app_title = "EVD Wallet System"
app_publisher = "Alrefai Global Tech"
app_description = "Advanced wallet management system for ERPNext with transaction tracking, reservations, and transfers"
app_email = "support@alrefaitech.com"
app_license = "MIT"

doc_events = {
    "Sales Invoice": {
        "validate": ["evd_wallet.hooks.sales_invoice_validate"],
        "before_submit": ["evd_wallet.hooks.sales_invoice_before_submit"],
        "on_submit": ["evd_wallet.hooks.sales_invoice_submit"],
        "on_cancel": ["evd_wallet.hooks.sales_invoice_cancel"],
    },
    "Journal Entry": {
        "on_submit": ["evd_wallet.hooks.journal_entry_submit"],
        "on_cancel": ["evd_wallet.hooks.journal_entry_cancel"],
    }
}

def sales_invoice_validate(doc, method=None):
    if doc.customer:
        balance = frappe.db.get_value("Wallet", {"customer": doc.customer}, "balance") or 0
        if balance < doc.grand_total:
            frappe.throw(f"Insufficient wallet balance for {doc.customer}. Current balance: {balance}")

def sales_invoice_before_submit(doc, method=None):
    pass

def sales_invoice_submit(doc, method=None):
    from evd_wallet.wallet_utils import deduct_wallet_balance
    deduct_wallet_balance(doc.customer, doc.grand_total, ref_doctype="Sales Invoice", ref_docname=doc.name)

def sales_invoice_cancel(doc, method=None):
    from evd_wallet.wallet_utils import rollback_wallet_transaction
    rollback_wallet_transaction("Sales Invoice", doc.name)

def journal_entry_submit(doc, method=None):
    from evd_wallet.wallet_utils import deduct_wallet_balance
    for acc in doc.accounts:
        if acc.party_type == "Customer":
            deduct_wallet_balance(acc.party, acc.debit, ref_doctype="Journal Entry", ref_docname=doc.name)

def journal_entry_cancel(doc, method=None):
    from evd_wallet.wallet_utils import rollback_wallet_transaction
    rollback_wallet_transaction("Journal Entry", doc.name)
