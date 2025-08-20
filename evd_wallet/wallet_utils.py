import frappe

def deduct_wallet_balance(customer, amount, ref_doctype, ref_docname):
    wallet = frappe.get_doc("Wallet", {"customer": customer})
    if wallet.balance < amount:
        frappe.throw(f"Insufficient wallet balance for {customer}. Current: {wallet.balance}")

    wallet.balance -= amount
    wallet.save()

    frappe.get_doc({
        "doctype": "Wallet Transaction",
        "customer": customer,
        "amount": amount,
        "transaction_type": "Debit",
        "reference_doctype": ref_doctype,
        "reference_docname": ref_docname
    }).insert()

def rollback_wallet_transaction(ref_doctype, ref_docname):
    txs = frappe.get_all("Wallet Transaction",
        filters={"reference_doctype": ref_doctype, "reference_docname": ref_docname},
        fields=["name", "customer", "amount", "transaction_type"]
    )
    for tx in txs:
        if tx.transaction_type == "Debit":
            wallet = frappe.get_doc("Wallet", {"customer": tx.customer})
            wallet.balance += tx.amount
            wallet.save()
        frappe.delete_doc("Wallet Transaction", tx.name)
