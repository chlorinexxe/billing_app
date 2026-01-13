from sqlalchemy import Column, Integer, String, Float, ForeignKey, Date, DateTime,Text
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.sql import func

Base = declarative_base()

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    hsn = Column(String, nullable=True)
    category = Column(String, nullable=True)

class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    phone = Column(String)
    address = Column(String)
    state = Column(String)
    gst_number = Column(String, nullable=True)

class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True)

    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)

    date = Column(Date, default=func.current_date())
    gst_type = Column(String)

    supplier = relationship("Supplier", back_populates="invoices")
    customer = relationship("Customer")

    items = relationship(
        "InvoiceItem",
        back_populates="invoice",
        cascade="all, delete-orphan"
    )


class InvoiceItem(Base):
    __tablename__ = "invoice_items"

    id = Column(Integer, primary_key=True)

    invoice_id = Column(Integer, ForeignKey("invoices.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)

    quantity = Column(Float, nullable=False)
    rate = Column(Float, nullable=False)

    invoice = relationship("Invoice", back_populates="items")
    product = relationship("Product")


class CustomerProductAlias(Base):
    __tablename__ = "customer_product_alias"

    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    alias_code = Column(String)     # customer-specific ID
    alias_name = Column(String)     # optional customer name

    customer = relationship("Customer")
    product = relationship("Product")



class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True)
    name = Column(String(150), nullable=False)
    description = Column(Text)
    address = Column(Text)
    state = Column(String)

    gst_number = Column(String(20))
    cell = Column(String(15))
    alt_cell = Column(String(15))

    bank_name = Column(String(100))
    bank_account_name = Column(String(150))
    bank_branch = Column(String(100))
    bank_ifsc = Column(String(20))

    created_at = Column(DateTime, server_default=func.now())

    invoices = relationship("Invoice", back_populates="supplier")

    def __repr__(self):
        return f"<Supplier {self.name}>"
