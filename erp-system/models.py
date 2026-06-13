"""Database models for ERP System.

Defines all database entities across ERP modules:
- User Management: User, Role
- HR Module: Employee, Department, Designation, Attendance, LeaveRequest
- Inventory Module: Product, Category, Warehouse, StockMovement
- Sales Module: Customer, SalesOrder, SalesOrderItem, Invoice
- Purchase Module: Supplier, PurchaseOrder, PurchaseOrderItem
- Finance Module: Account, Transaction, Expense
"""

from datetime import datetime, date
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# ============================================================
# USER MANAGEMENT
# ============================================================

class User(UserMixin, db.Model):
    """System user with role-based access control."""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='viewer')  # admin, manager, employee, viewer
    is_active = db.Column(db.Boolean, default=True)
    last_login = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': self.full_name,
            'role': self.role,
            'is_active': self.is_active,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# ============================================================
# HR MODULE
# ============================================================

class Department(db.Model):
    """Organizational department."""
    __tablename__ = 'departments'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    code = db.Column(db.String(10), unique=True, nullable=False)  # e.g., 'CS', 'HR', 'FIN'
    description = db.Column(db.Text, nullable=True)
    head_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=True)
    budget = db.Column(db.Float, default=0.0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    employees = db.relationship('Employee', backref='department', lazy='dynamic',
                                foreign_keys='Employee.department_id')
    
    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'code': self.code,
            'description': self.description, 'budget': self.budget,
            'is_active': self.is_active,
            'employee_count': self.employees.count(),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Designation(db.Model):
    """Job title/designation."""
    __tablename__ = 'designations'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), unique=True, nullable=False)
    level = db.Column(db.Integer, default=1)  # 1=Junior, 2=Mid, 3=Senior, 4=Lead, 5=Manager, 6=Director
    min_salary = db.Column(db.Float, default=0.0)
    max_salary = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    employees = db.relationship('Employee', backref='designation', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id, 'title': self.title, 'level': self.level,
            'min_salary': self.min_salary, 'max_salary': self.max_salary
        }

class Employee(db.Model):
    """Employee master record."""
    __tablename__ = 'employees'
    
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.String(20), unique=True, nullable=False)  # e.g., 'EMP-001'
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True, unique=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=True)
    designation_id = db.Column(db.Integer, db.ForeignKey('designations.id'), nullable=True)
    date_of_joining = db.Column(db.Date, nullable=False, default=date.today)
    date_of_birth = db.Column(db.Date, nullable=True)
    gender = db.Column(db.String(10), nullable=True)  # Male, Female, Other
    address = db.Column(db.Text, nullable=True)
    salary = db.Column(db.Float, default=0.0)
    employment_type = db.Column(db.String(20), default='Full-time')  # Full-time, Part-time, Contract, Intern
    status = db.Column(db.String(20), default='Active')  # Active, On Leave, Resigned, Terminated
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('employee', uselist=False))
    attendance_records = db.relationship('Attendance', backref='employee', lazy='dynamic', cascade='all, delete-orphan')
    leave_requests = db.relationship('LeaveRequest', backref='employee', lazy='dynamic', cascade='all, delete-orphan')
    
    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'
    
    def to_dict(self):
        return {
            'id': self.id, 'employee_id': self.employee_id,
            'first_name': self.first_name, 'last_name': self.last_name,
            'full_name': self.full_name, 'email': self.email, 'phone': self.phone,
            'department': self.department.to_dict() if self.department else None,
            'designation': self.designation.to_dict() if self.designation else None,
            'date_of_joining': self.date_of_joining.isoformat() if self.date_of_joining else None,
            'salary': self.salary, 'employment_type': self.employment_type,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Attendance(db.Model):
    """Daily attendance record."""
    __tablename__ = 'attendance'
    
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    check_in = db.Column(db.DateTime, nullable=True)
    check_out = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), default='Present')  # Present, Absent, Half-day, Late, On Leave
    work_hours = db.Column(db.Float, default=0.0)
    notes = db.Column(db.Text, nullable=True)
    
    __table_args__ = (db.UniqueConstraint('employee_id', 'date', name='unique_attendance'),)
    
    def to_dict(self):
        return {
            'id': self.id, 'employee_id': self.employee_id,
            'date': self.date.isoformat(),
            'check_in': self.check_in.isoformat() if self.check_in else None,
            'check_out': self.check_out.isoformat() if self.check_out else None,
            'status': self.status, 'work_hours': self.work_hours, 'notes': self.notes
        }

class LeaveRequest(db.Model):
    """Employee leave request."""
    __tablename__ = 'leave_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    leave_type = db.Column(db.String(30), nullable=False)  # Casual, Sick, Earned, Maternity, Paternity
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    reason = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='Pending')  # Pending, Approved, Rejected, Cancelled
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    approver = db.relationship('User', foreign_keys=[approved_by])
    
    @property
    def days(self):
        return (self.end_date - self.start_date).days + 1
    
    def to_dict(self):
        return {
            'id': self.id, 'employee_id': self.employee_id,
            'leave_type': self.leave_type,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat(),
            'days': self.days, 'reason': self.reason, 'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# ============================================================
# INVENTORY MODULE
# ============================================================

class Category(db.Model):
    """Product category."""
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    parent_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)  # hierarchical
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    parent = db.relationship('Category', remote_side=[id], backref='subcategories')
    products = db.relationship('Product', backref='category', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'description': self.description,
            'parent_id': self.parent_id, 'is_active': self.is_active,
            'product_count': self.products.count()
        }

class Product(db.Model):
    """Product/item master."""
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    sku = db.Column(db.String(50), unique=True, nullable=False)  # e.g., 'PRD-001'
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    unit = db.Column(db.String(20), default='Piece')  # Piece, Kg, Litre, Box, Dozen
    unit_price = db.Column(db.Float, nullable=False, default=0.0)
    cost_price = db.Column(db.Float, nullable=False, default=0.0)
    tax_rate = db.Column(db.Float, default=18.0)  # GST percentage
    stock_quantity = db.Column(db.Integer, default=0)
    reorder_level = db.Column(db.Integer, default=10)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    stock_movements = db.relationship('StockMovement', backref='product', lazy='dynamic')
    
    @property
    def stock_value(self):
        return self.stock_quantity * self.cost_price
    
    @property
    def is_low_stock(self):
        return self.stock_quantity <= self.reorder_level
    
    def to_dict(self):
        return {
            'id': self.id, 'sku': self.sku, 'name': self.name,
            'description': self.description,
            'category': self.category.to_dict() if self.category else None,
            'unit': self.unit, 'unit_price': self.unit_price,
            'cost_price': self.cost_price, 'tax_rate': self.tax_rate,
            'stock_quantity': self.stock_quantity, 'reorder_level': self.reorder_level,
            'stock_value': self.stock_value, 'is_low_stock': self.is_low_stock,
            'is_active': self.is_active
        }

class Warehouse(db.Model):
    """Warehouse/storage location."""
    __tablename__ = 'warehouses'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    code = db.Column(db.String(10), unique=True, nullable=False)
    location = db.Column(db.String(200), nullable=True)
    manager_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=True)
    capacity = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    manager = db.relationship('Employee', backref='managed_warehouses')
    
    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'code': self.code,
            'location': self.location, 'capacity': self.capacity,
            'is_active': self.is_active
        }

class StockMovement(db.Model):
    """Stock in/out transaction."""
    __tablename__ = 'stock_movements'
    
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    warehouse_id = db.Column(db.Integer, db.ForeignKey('warehouses.id'), nullable=True)
    movement_type = db.Column(db.String(20), nullable=False)  # IN, OUT, TRANSFER, ADJUSTMENT
    quantity = db.Column(db.Integer, nullable=False)
    reference = db.Column(db.String(100), nullable=True)  # PO number, SO number, etc.
    notes = db.Column(db.Text, nullable=True)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    warehouse = db.relationship('Warehouse', backref='stock_movements')
    creator = db.relationship('User', backref='stock_movements')
    
    def to_dict(self):
        return {
            'id': self.id, 'product_id': self.product_id,
            'product_name': self.product.name if self.product else None,
            'warehouse': self.warehouse.name if self.warehouse else None,
            'movement_type': self.movement_type, 'quantity': self.quantity,
            'reference': self.reference, 'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# ============================================================
# SALES MODULE
# ============================================================

class Customer(db.Model):
    """Customer master."""
    __tablename__ = 'customers'
    
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.String(20), unique=True, nullable=False)  # e.g., 'CUST-001'
    name = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(120), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    company = db.Column(db.String(200), nullable=True)
    gstin = db.Column(db.String(20), nullable=True)  # GST Identification Number
    address = db.Column(db.Text, nullable=True)
    city = db.Column(db.String(50), nullable=True)
    state = db.Column(db.String(50), nullable=True)
    pincode = db.Column(db.String(10), nullable=True)
    credit_limit = db.Column(db.Float, default=0.0)
    outstanding_balance = db.Column(db.Float, default=0.0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    sales_orders = db.relationship('SalesOrder', backref='customer', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id, 'customer_id': self.customer_id, 'name': self.name,
            'email': self.email, 'phone': self.phone, 'company': self.company,
            'gstin': self.gstin, 'address': self.address, 'city': self.city,
            'state': self.state, 'pincode': self.pincode,
            'credit_limit': self.credit_limit,
            'outstanding_balance': self.outstanding_balance,
            'is_active': self.is_active,
            'total_orders': self.sales_orders.count()
        }

class SalesOrder(db.Model):
    """Sales order header."""
    __tablename__ = 'sales_orders'
    
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(20), unique=True, nullable=False)  # e.g., 'SO-2026-001'
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    order_date = db.Column(db.Date, nullable=False, default=date.today)
    delivery_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(20), default='Draft')  # Draft, Confirmed, Processing, Shipped, Delivered, Cancelled
    subtotal = db.Column(db.Float, default=0.0)
    tax_amount = db.Column(db.Float, default=0.0)
    discount_amount = db.Column(db.Float, default=0.0)
    total_amount = db.Column(db.Float, default=0.0)
    payment_status = db.Column(db.String(20), default='Unpaid')  # Unpaid, Partial, Paid
    notes = db.Column(db.Text, nullable=True)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    items = db.relationship('SalesOrderItem', backref='order', lazy='dynamic', cascade='all, delete-orphan')
    invoice = db.relationship('Invoice', backref='sales_order', uselist=False)
    creator = db.relationship('User', backref='created_sales_orders')
    
    def calculate_totals(self):
        self.subtotal = sum(item.line_total for item in self.items)
        self.tax_amount = sum(item.tax_amount for item in self.items)
        self.total_amount = self.subtotal + self.tax_amount - self.discount_amount
    
    def to_dict(self):
        return {
            'id': self.id, 'order_number': self.order_number,
            'customer': self.customer.to_dict() if self.customer else None,
            'order_date': self.order_date.isoformat(),
            'delivery_date': self.delivery_date.isoformat() if self.delivery_date else None,
            'status': self.status, 'subtotal': self.subtotal,
            'tax_amount': self.tax_amount, 'discount_amount': self.discount_amount,
            'total_amount': self.total_amount, 'payment_status': self.payment_status,
            'items': [item.to_dict() for item in self.items],
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class SalesOrderItem(db.Model):
    """Sales order line item."""
    __tablename__ = 'sales_order_items'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('sales_orders.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Float, nullable=False)
    discount_percent = db.Column(db.Float, default=0.0)
    tax_rate = db.Column(db.Float, default=18.0)
    
    product = db.relationship('Product', backref='sales_items')
    
    @property
    def line_total(self):
        discount = self.quantity * self.unit_price * (self.discount_percent / 100)
        return (self.quantity * self.unit_price) - discount
    
    @property
    def tax_amount(self):
        return self.line_total * (self.tax_rate / 100)
    
    def to_dict(self):
        return {
            'id': self.id, 'product_id': self.product_id,
            'product_name': self.product.name if self.product else None,
            'product_sku': self.product.sku if self.product else None,
            'quantity': self.quantity, 'unit_price': self.unit_price,
            'discount_percent': self.discount_percent,
            'tax_rate': self.tax_rate, 'line_total': self.line_total,
            'tax_amount': self.tax_amount
        }

class Invoice(db.Model):
    """Invoice generated from sales order."""
    __tablename__ = 'invoices'
    
    id = db.Column(db.Integer, primary_key=True)
    invoice_number = db.Column(db.String(20), unique=True, nullable=False)  # e.g., 'INV-2026-001'
    sales_order_id = db.Column(db.Integer, db.ForeignKey('sales_orders.id'), nullable=False)
    invoice_date = db.Column(db.Date, nullable=False, default=date.today)
    due_date = db.Column(db.Date, nullable=True)
    amount = db.Column(db.Float, nullable=False)
    paid_amount = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(20), default='Unpaid')  # Unpaid, Partial, Paid, Overdue, Cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    @property
    def balance_due(self):
        return self.amount - self.paid_amount
    
    def to_dict(self):
        return {
            'id': self.id, 'invoice_number': self.invoice_number,
            'sales_order_id': self.sales_order_id,
            'order_number': self.sales_order.order_number if self.sales_order else None,
            'customer_name': self.sales_order.customer.name if self.sales_order and self.sales_order.customer else None,
            'invoice_date': self.invoice_date.isoformat(),
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'amount': self.amount, 'paid_amount': self.paid_amount,
            'balance_due': self.balance_due, 'status': self.status
        }

# ============================================================
# PURCHASE MODULE
# ============================================================

class Supplier(db.Model):
    """Supplier/vendor master."""
    __tablename__ = 'suppliers'
    
    id = db.Column(db.Integer, primary_key=True)
    supplier_id = db.Column(db.String(20), unique=True, nullable=False)  # e.g., 'SUP-001'
    name = db.Column(db.String(200), nullable=False)
    contact_person = db.Column(db.String(100), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    company = db.Column(db.String(200), nullable=True)
    gstin = db.Column(db.String(20), nullable=True)
    address = db.Column(db.Text, nullable=True)
    city = db.Column(db.String(50), nullable=True)
    state = db.Column(db.String(50), nullable=True)
    payment_terms = db.Column(db.String(50), default='Net 30')  # Net 30, Net 60, COD, Advance
    rating = db.Column(db.Integer, default=3)  # 1-5 star rating
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    purchase_orders = db.relationship('PurchaseOrder', backref='supplier', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id, 'supplier_id': self.supplier_id, 'name': self.name,
            'contact_person': self.contact_person, 'email': self.email,
            'phone': self.phone, 'company': self.company, 'gstin': self.gstin,
            'address': self.address, 'city': self.city, 'state': self.state,
            'payment_terms': self.payment_terms, 'rating': self.rating,
            'is_active': self.is_active,
            'total_orders': self.purchase_orders.count()
        }

class PurchaseOrder(db.Model):
    """Purchase order header."""
    __tablename__ = 'purchase_orders'
    
    id = db.Column(db.Integer, primary_key=True)
    po_number = db.Column(db.String(20), unique=True, nullable=False)  # e.g., 'PO-2026-001'
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id'), nullable=False)
    order_date = db.Column(db.Date, nullable=False, default=date.today)
    expected_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(20), default='Draft')  # Draft, Submitted, Approved, Received, Cancelled
    subtotal = db.Column(db.Float, default=0.0)
    tax_amount = db.Column(db.Float, default=0.0)
    total_amount = db.Column(db.Float, default=0.0)
    payment_status = db.Column(db.String(20), default='Unpaid')
    notes = db.Column(db.Text, nullable=True)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    items = db.relationship('PurchaseOrderItem', backref='order', lazy='dynamic', cascade='all, delete-orphan')
    creator = db.relationship('User', foreign_keys=[created_by], backref='created_purchase_orders')
    approver = db.relationship('User', foreign_keys=[approved_by], backref='approved_purchase_orders')
    
    def calculate_totals(self):
        self.subtotal = sum(item.line_total for item in self.items)
        self.tax_amount = sum(item.tax_amount for item in self.items)
        self.total_amount = self.subtotal + self.tax_amount
    
    def to_dict(self):
        return {
            'id': self.id, 'po_number': self.po_number,
            'supplier': self.supplier.to_dict() if self.supplier else None,
            'order_date': self.order_date.isoformat(),
            'expected_date': self.expected_date.isoformat() if self.expected_date else None,
            'status': self.status, 'subtotal': self.subtotal,
            'tax_amount': self.tax_amount, 'total_amount': self.total_amount,
            'payment_status': self.payment_status,
            'items': [item.to_dict() for item in self.items],
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class PurchaseOrderItem(db.Model):
    """Purchase order line item."""
    __tablename__ = 'purchase_order_items'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('purchase_orders.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Float, nullable=False)
    tax_rate = db.Column(db.Float, default=18.0)
    received_quantity = db.Column(db.Integer, default=0)
    
    product = db.relationship('Product', backref='purchase_items')
    
    @property
    def line_total(self):
        return self.quantity * self.unit_price
    
    @property
    def tax_amount(self):
        return self.line_total * (self.tax_rate / 100)
    
    def to_dict(self):
        return {
            'id': self.id, 'product_id': self.product_id,
            'product_name': self.product.name if self.product else None,
            'quantity': self.quantity, 'unit_price': self.unit_price,
            'tax_rate': self.tax_rate, 'line_total': self.line_total,
            'received_quantity': self.received_quantity
        }

# ============================================================
# FINANCE MODULE
# ============================================================

class Account(db.Model):
    """Chart of accounts."""
    __tablename__ = 'accounts'
    
    id = db.Column(db.Integer, primary_key=True)
    account_code = db.Column(db.String(20), unique=True, nullable=False)  # e.g., '1001'
    name = db.Column(db.String(100), nullable=False)
    account_type = db.Column(db.String(30), nullable=False)  # Asset, Liability, Equity, Revenue, Expense
    parent_id = db.Column(db.Integer, db.ForeignKey('accounts.id'), nullable=True)
    balance = db.Column(db.Float, default=0.0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    parent = db.relationship('Account', remote_side=[id], backref='sub_accounts')
    transactions = db.relationship('Transaction', backref='account', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id, 'account_code': self.account_code, 'name': self.name,
            'account_type': self.account_type, 'balance': self.balance,
            'is_active': self.is_active
        }

class Transaction(db.Model):
    """Financial transaction/journal entry."""
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    transaction_id = db.Column(db.String(20), unique=True, nullable=False)  # e.g., 'TXN-001'
    account_id = db.Column(db.Integer, db.ForeignKey('accounts.id'), nullable=False)
    transaction_type = db.Column(db.String(20), nullable=False)  # Credit, Debit
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, nullable=True)
    reference = db.Column(db.String(100), nullable=True)  # Invoice number, PO number, etc.
    transaction_date = db.Column(db.Date, nullable=False, default=date.today)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    creator = db.relationship('User', backref='transactions')
    
    def to_dict(self):
        return {
            'id': self.id, 'transaction_id': self.transaction_id,
            'account': self.account.name if self.account else None,
            'transaction_type': self.transaction_type, 'amount': self.amount,
            'description': self.description, 'reference': self.reference,
            'transaction_date': self.transaction_date.isoformat(),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Expense(db.Model):
    """Expense tracking."""
    __tablename__ = 'expenses'
    
    id = db.Column(db.Integer, primary_key=True)
    expense_id = db.Column(db.String(20), unique=True, nullable=False)  # e.g., 'EXP-001'
    category = db.Column(db.String(50), nullable=False)  # Office, Travel, Utilities, Marketing, IT, Misc
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, nullable=True)
    expense_date = db.Column(db.Date, nullable=False, default=date.today)
    payment_method = db.Column(db.String(30), default='Bank Transfer')  # Cash, Bank Transfer, Credit Card, UPI
    status = db.Column(db.String(20), default='Pending')  # Pending, Approved, Rejected, Reimbursed
    submitted_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    receipt_url = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    submitter = db.relationship('User', foreign_keys=[submitted_by], backref='submitted_expenses')
    approver = db.relationship('User', foreign_keys=[approved_by], backref='approved_expenses')
    
    def to_dict(self):
        return {
            'id': self.id, 'expense_id': self.expense_id,
            'category': self.category, 'amount': self.amount,
            'description': self.description,
            'expense_date': self.expense_date.isoformat(),
            'payment_method': self.payment_method, 'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# ============================================================
# AUDIT LOG
# ============================================================

class AuditLog(db.Model):
    """System audit trail."""
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    action = db.Column(db.String(50), nullable=False)  # CREATE, UPDATE, DELETE, LOGIN, LOGOUT
    entity_type = db.Column(db.String(50), nullable=True)  # Table name
    entity_id = db.Column(db.Integer, nullable=True)
    details = db.Column(db.Text, nullable=True)
    ip_address = db.Column(db.String(45), nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='audit_logs')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user': self.user.username if self.user else 'System',
            'action': self.action, 'entity_type': self.entity_type,
            'entity_id': self.entity_id, 'details': self.details,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }
