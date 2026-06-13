import random
from datetime import date, datetime, timedelta
from werkzeug.security import generate_password_hash

def seed_database():
    """Seeds the database with sample data."""
    from models import db, User, Department, Designation, Employee, Attendance, LeaveRequest
    from models import Category, Product, Warehouse, StockMovement
    from models import Customer, SalesOrder, SalesOrderItem, Invoice
    from models import Supplier, PurchaseOrder, PurchaseOrderItem
    from models import Account, Transaction, Expense, AuditLog
    
    # 1. Users
    users = [
        User(username='admin', email='admin@erp.iitd.ac.in', first_name='Rajesh', last_name='Kumar', role='admin'),
        User(username='manager', email='manager@erp.iitd.ac.in', first_name='Priya', last_name='Sharma', role='manager'),
        User(username='employee', email='employee@erp.iitd.ac.in', first_name='Amit', last_name='Patel', role='employee'),
        User(username='viewer', email='viewer@erp.iitd.ac.in', first_name='Neha', last_name='Singh', role='viewer')
    ]
    for u in users:
        u.set_password(u.username + '123')
        db.session.add(u)
    db.session.commit()
    
    # 2. Departments
    depts = [
        Department(name='Human Resources', code='HR', budget=1500000),
        Department(name='Finance', code='FIN', budget=2000000),
        Department(name='Engineering', code='ENG', budget=5000000),
        Department(name='Marketing', code='MKT', budget=1000000),
        Department(name='Sales', code='SAL', budget=1200000),
        Department(name='Operations', code='OPS', budget=3000000),
        Department(name='IT', code='IT', budget=2500000),
        Department(name='Research & Development', code='R&D', budget=4000000)
    ]
    db.session.add_all(depts)
    db.session.commit()
    
    # 3. Designations
    desigs = [
        Designation(title='Software Engineer', level=2, min_salary=600000, max_salary=1200000),
        Designation(title='Senior Engineer', level=3, min_salary=1200000, max_salary=2000000),
        Designation(title='Tech Lead', level=4, min_salary=2000000, max_salary=3000000),
        Designation(title='Project Manager', level=5, min_salary=2500000, max_salary=4000000),
        Designation(title='HR Executive', level=2, min_salary=400000, max_salary=800000),
        Designation(title='Finance Analyst', level=2, min_salary=500000, max_salary=1000000),
        Designation(title='Marketing Manager', level=4, min_salary=1500000, max_salary=2500000),
        Designation(title='Director', level=6, min_salary=4000000, max_salary=8000000)
    ]
    db.session.add_all(desigs)
    db.session.commit()
    
    # 4. Employees
    first_names = ['Aarav', 'Vihaan', 'Vivaan', 'Ananya', 'Diya', 'Advik', 'Kabir', 'Anika', 'Navya', 'Aryan']
    last_names = ['Gupta', 'Jain', 'Mehta', 'Desai', 'Joshi', 'Chawla', 'Verma', 'Reddy', 'Rao', 'Yadav']
    
    for i in range(1, 21):
        emp = Employee(
            employee_id=f'EMP-{i:03d}',
            first_name=random.choice(first_names),
            last_name=random.choice(last_names),
            email=f'emp{i}@erp.iitd.ac.in',
            phone=f'9876543{i:03d}',
            department_id=random.choice(depts).id,
            designation_id=random.choice(desigs).id,
            date_of_joining=date.today() - timedelta(days=random.randint(100, 1000)),
            salary=random.randint(500000, 2000000),
            gender=random.choice(['Male', 'Female']),
            employment_type=random.choice(['Full-time', 'Part-time', 'Contract'])
        )
        # Assign user_id to the first 4 to match the users
        if i <= 4:
            emp.user_id = users[i-1].id
        db.session.add(emp)
    db.session.commit()
    
    # 5. Categories & Products
    cats = [
        Category(name='Electronics'),
        Category(name='Office Supplies'),
        Category(name='Furniture')
    ]
    db.session.add_all(cats)
    db.session.commit()
    
    products = []
    for i in range(1, 26):
        cost = random.randint(100, 5000)
        p = Product(
            sku=f'PRD-{i:03d}',
            name=f'Product {i}',
            category_id=random.choice(cats).id,
            unit_price=cost * 1.5,
            cost_price=cost,
            stock_quantity=random.randint(10, 200),
            reorder_level=20
        )
        products.append(p)
        db.session.add(p)
    db.session.commit()
    
    # 6. Warehouses
    warehouses = [
        Warehouse(name='Main Warehouse', code='WH01', location='Delhi', capacity=10000),
        Warehouse(name='North Warehouse', code='WH02', location='Chandigarh', capacity=5000),
        Warehouse(name='South Warehouse', code='WH03', location='Bangalore', capacity=8000)
    ]
    db.session.add_all(warehouses)
    db.session.commit()

    # 7. Customers
    customers = []
    for i in range(1, 16):
        c = Customer(
            customer_id=f'CUST-{i:03d}',
            name=f'Customer {i}',
            company=f'Company {i} Pvt Ltd',
            email=f'contact@company{i}.com',
            city=random.choice(['Delhi', 'Mumbai', 'Bangalore', 'Chennai'])
        )
        customers.append(c)
        db.session.add(c)
    db.session.commit()

    # 8. Sales Orders & Invoices
    for i in range(1, 16):
        so = SalesOrder(
            order_number=f'SO-2026-{i:03d}',
            customer_id=random.choice(customers).id,
            order_date=date.today() - timedelta(days=random.randint(1, 30)),
            status=random.choice(['Confirmed', 'Shipped', 'Delivered'])
        )
        db.session.add(so)
        db.session.flush() # get id
        
        # Add items
        num_items = random.randint(1, 5)
        for _ in range(num_items):
            prod = random.choice(products)
            item = SalesOrderItem(
                order_id=so.id,
                product_id=prod.id,
                quantity=random.randint(1, 10),
                unit_price=prod.unit_price
            )
            db.session.add(item)
            
        so.calculate_totals()
        
        # Create invoice if delivered
        if so.status == 'Delivered':
            inv = Invoice(
                invoice_number=f'INV-2026-{i:03d}',
                sales_order_id=so.id,
                amount=so.total_amount,
                status=random.choice(['Paid', 'Unpaid'])
            )
            if inv.status == 'Paid':
                inv.paid_amount = inv.amount
            db.session.add(inv)
            
    db.session.commit()

    # Add remaining necessary seeds for Suppliers, POs, Accounts, Expenses, etc.
    # Simplified to fit in reasonable execution time.
    
    # 9. Suppliers
    suppliers = []
    for i in range(1, 11):
        s = Supplier(supplier_id=f'SUP-{i:03d}', name=f'Supplier {i}', company=f'Vendor {i}')
        suppliers.append(s)
        db.session.add(s)
    db.session.commit()

    # 10. Accounts
    accs = [
        Account(account_code='1001', name='Cash', account_type='Asset', balance=500000),
        Account(account_code='1002', name='Bank', account_type='Asset', balance=2500000),
        Account(account_code='4001', name='Sales Revenue', account_type='Revenue', balance=0),
        Account(account_code='5001', name='Office Expense', account_type='Expense', balance=0)
    ]
    db.session.add_all(accs)
    db.session.commit()
    
    # 11. Expenses
    for i in range(1, 11):
        exp = Expense(
            expense_id=f'EXP-{i:03d}',
            category=random.choice(['Office', 'Travel', 'Utilities']),
            amount=random.randint(1000, 50000),
            status=random.choice(['Approved', 'Pending', 'Reimbursed'])
        )
        db.session.add(exp)
    db.session.commit()

if __name__ == '__main__':
    from app import create_app
    app = create_app()
    with app.app_context():
        seed_database()
        print('Database seeded successfully!')
