from flask import Blueprint, render_template, abort
from flask_login import login_required, current_user

views_bp = Blueprint('views', __name__)

def admin_required(f):
    """Decorator to restrict access to admin users."""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role not in ('admin', 'manager'):
            abort(403)
        return f(*args, **kwargs)
    return decorated

@views_bp.route('/')
def home():
    return render_template('index.html')

@views_bp.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

# HR Module Pages
@views_bp.route('/employees')
@login_required
def employees():
    return render_template('modules/employees.html')

@views_bp.route('/departments')
@login_required
def departments():
    return render_template('modules/departments.html')

@views_bp.route('/attendance')
@login_required
def attendance():
    return render_template('modules/attendance.html')

@views_bp.route('/leaves')
@login_required
def leaves():
    return render_template('modules/leaves.html')

# Inventory Module Pages
@views_bp.route('/products')
@login_required
def products():
    return render_template('modules/products.html')

@views_bp.route('/categories')
@login_required
def categories():
    return render_template('modules/categories.html')

@views_bp.route('/warehouses')
@login_required
def warehouses():
    return render_template('modules/warehouses.html')

@views_bp.route('/stock-movements')
@login_required
def stock_movements():
    return render_template('modules/stock_movements.html')

# Sales Module Pages
@views_bp.route('/customers')
@login_required
def customers():
    return render_template('modules/customers.html')

@views_bp.route('/sales-orders')
@login_required
def sales_orders():
    return render_template('modules/sales_orders.html')

@views_bp.route('/invoices')
@login_required
def invoices():
    return render_template('modules/invoices.html')

# Purchase Module Pages
@views_bp.route('/suppliers')
@login_required
def suppliers():
    return render_template('modules/suppliers.html')

@views_bp.route('/purchase-orders')
@login_required
def purchase_orders():
    return render_template('modules/purchase_orders.html')

# Finance Module Pages
@views_bp.route('/accounts')
@login_required
@admin_required
def accounts():
    return render_template('modules/accounts.html')

@views_bp.route('/transactions')
@login_required
@admin_required
def transactions():
    return render_template('modules/transactions.html')

@views_bp.route('/expenses')
@login_required
def expenses():
    return render_template('modules/expenses.html')

# Reports
@views_bp.route('/reports')
@login_required
@admin_required
def reports():
    return render_template('modules/reports.html')

# Audit Logs
@views_bp.route('/audit-logs')
@login_required
@admin_required
def audit_logs():
    return render_template('modules/audit_logs.html')
