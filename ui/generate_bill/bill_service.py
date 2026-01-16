# ui/generate_bill/bill_service.py
from models import Customer, Product, Invoice, InvoiceItem


class BillService:
    def __init__(self, session):
        self.session = session

    def get_products(self):
        return {p.name: p for p in self.session.query(Product).all()}

    def create_invoice(self, supplier, customer_data, items):
        if not customer_data["name"]:
            raise ValueError("Customer name required")

        customer = self.session.query(Customer).filter_by(
            name=customer_data["name"]
        ).first()

        if not customer:
            customer = Customer(**customer_data)
            self.session.add(customer)
            self.session.commit()

        invoice = Invoice(
            supplier_id=supplier.id,
            customer_id=customer.id
        )
        self.session.add(invoice)
        self.session.commit()

        for r in items:
            product = self.session.query(Product).filter_by(name=r["name"]).first()
            if product:
                self.session.add(InvoiceItem(
                    invoice_id=invoice.id,
                    product_id=product.id,
                    quantity=r["qty"],
                    rate=r["rate"]
                ))

        self.session.commit()
        return invoice.id
