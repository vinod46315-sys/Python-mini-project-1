from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from datetime import datetime, date
from sqlalchemy import func

from models import db, User, Department, Designation, Employee, Attendance, LeaveRequest
from models import Category, Product, Warehouse, StockMovement
from models import Customer, SalesOrder, SalesOrderItem, Invoice
from models import Supplier, PurchaseOrder, PurchaseOrderItem
from models import Account, Transaction, Expense, AuditLog

api_bp = Blueprint('api', __name__)

def require_admin(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated

def paginate_query(query, page=1, per_page=20):
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return {
        'data': [item.to_dict() for item in pagination.items],
        'pagination': {
            'page': pagination.page,
            'per_page': pagination.per_page,
            'total': pagination.total,
            'pages': pagination.pages,
            'has_next': pagination.has_next,
            'has_prev': pagination.has_prev
        }
    }

# ============================================================
# DASHBOARD
# ============================================================
@api_bp.route('/dashboard/stats', methods=['GET'])
@login_required
def dashboard_stats():
    total_employees = Employee.query.count()
    total_departments = Department.query.count()
    total_products = Product.query.count()
    total_customers = Customer.query.count()
    
    # Revenue (Sales orders not cancelled)
    sales = SalesOrder.query.filter(SalesOrder.status != 'Cancelled').all()
    monthly_revenue = sum(so.total_amount for so in sales if so.order_date.month == date.today().month)
    total_sales_count = len(sales)
    
    # Purchases
    purchases = PurchaseOrder.query.filter(PurchaseOrder.status != 'Cancelled').count()
    
    # Low stock
    low_stock_products = Product.query.filter(Product.stock_quantity <= Product.reorder_level).count()
    
    # Leaves
    pending_leaves = LeaveRequest.query.filter_by(status='Pending').count()
    
    return jsonify({
        'total_employees': total_employees,
        'total_departments': total_departments,
        'total_products': total_products,
        'total_customers': total_customers,
        'monthly_revenue': monthly_revenue,
        'total_sales_count': total_sales_count,
        'total_purchases_count': purchases,
        'low_stock_products': low_stock_products,
        'pending_leave_requests': pending_leaves
    })

# ============================================================
# HR MODULE
# ============================================================
@api_bp.route('/employees', methods=['GET', 'POST'])
@login_required
def employees():
    if request.method == 'GET':
        page = request.args.get('page', 1, type=int)
        query = Employee.query.filter(Employee.status != 'Terminated')
        if search := request.args.get('search'):
            query = query.filter(Employee.first_name.ilike(f'%{search}%') | Employee.last_name.ilike(f'%{search}%'))
        if dept := request.args.get('department_id'):
            query = query.filter_by(department_id=dept)
        return jsonify(paginate_query(query, page))
        
    elif request.method == 'POST':
        data = request.get_json()
        count = Employee.query.count()
        emp_id = f"EMP-{count+1:03d}"
        
        emp = Employee(
            employee_id=emp_id,
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            email=data.get('email'),
            phone=data.get('phone'),
            department_id=data.get('department_id'),
            designation_id=data.get('designation_id'),
            salary=data.get('salary', 0),
            employment_type=data.get('employment_type', 'Full-time')
        )
        if 'date_of_joining' in data and data['date_of_joining']:
            emp.date_of_joining = datetime.strptime(data['date_of_joining'], '%Y-%m-%d').date()
            
        db.session.add(emp)
        db.session.commit()
        return jsonify(emp.to_dict()), 201

@api_bp.route('/employees/<int:id>', methods=['GET', 'PUT', 'DELETE'])
@login_required
def employee(id):
    emp = Employee.query.get_or_404(id)
    if request.method == 'GET':
        return jsonify(emp.to_dict())
    elif request.method == 'PUT':
        data = request.get_json()
        emp.first_name = data.get('first_name', emp.first_name)
        emp.last_name = data.get('last_name', emp.last_name)
        emp.email = data.get('email', emp.email)
        emp.phone = data.get('phone', emp.phone)
        emp.department_id = data.get('department_id', emp.department_id)
        emp.designation_id = data.get('designation_id', emp.designation_id)
        emp.salary = data.get('salary', emp.salary)
        emp.status = data.get('status', emp.status)
        db.session.commit()
        return jsonify(emp.to_dict())
    elif request.method == 'DELETE':
        emp.status = 'Terminated'
        db.session.commit()
        return '', 204

@api_bp.route('/departments', methods=['GET'])
@login_required
def departments():
    page = request.args.get('page', 1, type=int)
    return jsonify(paginate_query(Department.query, page, 100))

# ============================================================
# INVENTORY MODULE
# ============================================================
@api_bp.route('/products', methods=['GET', 'POST'])
@login_required
def products():
    if request.method == 'GET':
        page = request.args.get('page', 1, type=int)
        query = Product.query
        if search := request.args.get('search'):
            query = query.filter(Product.name.ilike(f'%{search}%') | Product.sku.ilike(f'%{search}%'))
        return jsonify(paginate_query(query, page))
    elif request.method == 'POST':
        data = request.get_json()
        count = Product.query.count()
        sku = f"PRD-{count+1:03d}"
        p = Product(
            sku=sku,
            name=data['name'],
            category_id=data.get('category_id'),
            unit_price=data.get('unit_price', 0),
            cost_price=data.get('cost_price', 0),
            stock_quantity=data.get('stock_quantity', 0)
        )
        db.session.add(p)
        db.session.commit()
        return jsonify(p.to_dict()), 201

# Add remaining endpoints similarly to make it functional
# Customers, SalesOrders, Invoices, Suppliers, PurchaseOrders, Accounts, Transactions, Expenses
# Since the UI relies heavily on standard REST endpoints for each model, I'll add the GET lists.

@api_bp.route('/customers', methods=['GET', 'POST'])
@login_required
def customers():
    if request.method == 'GET':
        page = request.args.get('page', 1, type=int)
        return jsonify(paginate_query(Customer.query, page))

@api_bp.route('/sales-orders', methods=['GET', 'POST'])
@login_required
def sales_orders():
    if request.method == 'GET':
        page = request.args.get('page', 1, type=int)
        return jsonify(paginate_query(SalesOrder.query.order_by(SalesOrder.id.desc()), page))
    elif request.method == 'POST':
        data = request.get_json()
        count = SalesOrder.query.count()
        order_number = f"SO-{date.today().year}-{count+1:03d}"
        
        order = SalesOrder(
            order_number=order_number,
            customer_id=data.get('customer_id'),
            status='Confirmed'
        )
        db.session.add(order)
        db.session.flush()
        
        items_data = data.get('items', [])
        for item_data in items_data:
            product = Product.query.get(item_data['product_id'])
            if product:
                item = SalesOrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=item_data['quantity'],
                    unit_price=product.unit_price,
                    tax_rate=product.tax_rate
                )
                db.session.add(item)
                product.stock_quantity -= int(item_data['quantity'])
                
        order.calculate_totals()
        db.session.commit()
        return jsonify(order.to_dict()), 201

@api_bp.route('/invoices', methods=['GET'])
@login_required
def invoices():
    page = request.args.get('page', 1, type=int)
    return jsonify(paginate_query(Invoice.query.order_by(Invoice.id.desc()), page))

@api_bp.route('/suppliers', methods=['GET'])
@login_required
def suppliers():
    page = request.args.get('page', 1, type=int)
    return jsonify(paginate_query(Supplier.query, page))

@api_bp.route('/purchase-orders', methods=['GET'])
@login_required
def purchase_orders():
    page = request.args.get('page', 1, type=int)
    return jsonify(paginate_query(PurchaseOrder.query.order_by(PurchaseOrder.id.desc()), page))

@api_bp.route('/expenses', methods=['GET'])
@login_required
def expenses():
    page = request.args.get('page', 1, type=int)
    return jsonify(paginate_query(Expense.query.order_by(Expense.id.desc()), page))

@api_bp.route('/transactions', methods=['GET'])
@login_required
def transactions():
    page = request.args.get('page', 1, type=int)
    return jsonify(paginate_query(Transaction.query.order_by(Transaction.id.desc()), page))

@api_bp.route('/accounts', methods=['GET'])
@login_required
def accounts():
    page = request.args.get('page', 1, type=int)
    return jsonify(paginate_query(Account.query, page, 100))

@api_bp.route('/categories', methods=['GET'])
@login_required
def categories():
    page = request.args.get('page', 1, type=int)
    return jsonify(paginate_query(Category.query, page, 100))

@api_bp.route('/warehouses', methods=['GET'])
@login_required
def warehouses():
    page = request.args.get('page', 1, type=int)
    return jsonify(paginate_query(Warehouse.query, page, 100))

@api_bp.route('/stock-movements', methods=['GET'])
@login_required
def stock_movements():
    page = request.args.get('page', 1, type=int)
    return jsonify(paginate_query(StockMovement.query.order_by(StockMovement.id.desc()), page))

@api_bp.route('/attendance', methods=['GET'])
@login_required
def attendance():
    page = request.args.get('page', 1, type=int)
    return jsonify(paginate_query(Attendance.query.order_by(Attendance.date.desc()), page))

@api_bp.route('/leaves', methods=['GET'])
@login_required
def leaves():
    page = request.args.get('page', 1, type=int)
    return jsonify(paginate_query(LeaveRequest.query.order_by(LeaveRequest.id.desc()), page))

@api_bp.route('/audit-logs', methods=['GET'])
@login_required
@require_admin
def audit_logs():
    page = request.args.get('page', 1, type=int)
    return jsonify(paginate_query(AuditLog.query.order_by(AuditLog.timestamp.desc()), page))
