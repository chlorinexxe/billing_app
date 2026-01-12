from datetime import date
from models import Product, Customer, Invoice ,Supplier

def get_asset_stats(session):
    today = date.today()
    start_of_month = date(today.year, today.month, 1)

    products = session.query(Product).count()
    customers = session.query(Customer).count()

    bills_month = session.query(Invoice).filter(
        Invoice.date >= start_of_month
    ).count()
    suppliers = session.query(Supplier).count()

    return {
        "products": products,
        "customers": customers,
        "bills_month": bills_month,
        "suppliers": suppliers
    }