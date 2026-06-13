const ERP = {
    API_BASE: '/api/v1',
    currentPage: 1,
    perPage: 20,
    
    init() {
        this.detectPage();
        
        // Setup modals
        document.querySelectorAll('.modal-close').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const modal = e.target.closest('.modal');
                if (modal) modal.classList.remove('active');
            });
        });
        
        // Theme toggle logic
        const themeBtn = document.getElementById('theme-toggle');
        if (themeBtn) {
            themeBtn.addEventListener('click', () => {
                const current = document.documentElement.getAttribute('data-theme') || 'dark';
                const next = current === 'light' ? 'dark' : 'light';
                document.documentElement.setAttribute('data-theme', next);
                localStorage.setItem('theme', next);
                themeBtn.querySelector('i').className = next === 'light' ? 'fas fa-moon' : 'fas fa-sun';
            });
            const saved = localStorage.getItem('theme') || 'dark';
            themeBtn.querySelector('i').className = saved === 'light' ? 'fas fa-moon' : 'fas fa-sun';
        }
        
        // Parse token if we need API calls
        // In a real SPA we'd keep the token in JS, but here we mix Flask views with JS.
        // We'll rely on session cookies for API calls since Flask-JWT-Extended can use cookies
        // or we just fetch if the API is configured for it. For this example we assume session cookies work 
        // or we use standard Flask views for some things and APIs for others.
    },
    
    detectPage() {
        const path = window.location.pathname;
        if (path === '/dashboard') this.dashboard.init();
        else if (path === '/employees') this.employees.init();
        else if (path === '/products') this.products.init();
        else if (path === '/sales-orders') this.salesOrders.init();
        // Add more routes as necessary for initialization
    },
    
    async fetch(endpoint, options = {}) {
        const url = `${this.API_BASE}${endpoint}`;
        const defaultOptions = {
            headers: { 'Content-Type': 'application/json' }
        };
        try {
            const response = await fetch(url, { ...defaultOptions, ...options });
            const data = await response.json();
            if (!response.ok) throw new Error(data.error || 'Request failed');
            return data;
        } catch (error) {
            console.error(error);
            // Show toast error
            return null;
        }
    },
    
    utils: {
        formatCurrency(amount) { return '₹' + Number(amount).toLocaleString('en-IN', {minimumFractionDigits: 2}); },
        formatDate(dateStr) { 
            if (!dateStr) return '-';
            return new Date(dateStr).toLocaleDateString('en-IN', {day: '2-digit', month: 'short', year: 'numeric'}); 
        },
        getStatusColor(status) {
            const colors = { 'Active': 'green', 'Inactive': 'red', 'Terminated': 'red', 'Pending': 'orange', 'Approved': 'blue', 'Draft': 'gray', 'Confirmed': 'blue', 'Shipped': 'purple', 'Delivered': 'green', 'Cancelled': 'red', 'Paid': 'green', 'Unpaid': 'red' };
            return colors[status] || 'gray';
        },
        debounce(func, wait) {
            let t;
            return (...a) => { clearTimeout(t); t = setTimeout(() => func(...a), wait); };
        }
    },

    renderPagination(containerId, paginationObj, loadCallbackName) {
        const container = document.getElementById(containerId);
        if (!container || !paginationObj) return;
        
        let html = '';
        if (paginationObj.has_prev) {
            html += `<button class="page-btn" onclick="ERP.${loadCallbackName}(${paginationObj.page - 1})"><i class="fas fa-chevron-left"></i></button>`;
        }
        
        // Simply show current page / total pages for brevity
        html += `<span class="page-btn active">${paginationObj.page}</span>`;
        
        if (paginationObj.has_next) {
            html += `<button class="page-btn" onclick="ERP.${loadCallbackName}(${paginationObj.page + 1})"><i class="fas fa-chevron-right"></i></button>`;
        }
        
        container.innerHTML = html;
    },

    dashboard: {
        init() { this.loadStats(); },
        async loadStats() {
            const data = await ERP.fetch('/dashboard/stats');
            if (data) {
                const setStat = (id, val) => {
                    const el = document.getElementById(id);
                    if (el) el.innerText = val;
                };
                setStat('stat-employees', data.total_employees);
                setStat('stat-products', data.total_products);
                setStat('stat-customers', data.total_customers);
                setStat('stat-revenue', ERP.utils.formatCurrency(data.monthly_revenue));
                setStat('stat-sales', data.total_sales_count);
                setStat('stat-purchases', data.total_purchases_count);
                setStat('stat-low-stock', data.low_stock_products);
                setStat('stat-leaves', data.pending_leave_requests);
            }
        }
    },
    
    employees: {
        init() { this.loadAll(); },
        async loadAll(page = 1) {
            const search = document.getElementById('employee-search')?.value || '';
            const data = await ERP.fetch(`/employees?page=${page}&search=${search}`);
            if (data) {
                this.renderTable(data.data);
                ERP.renderPagination('employee-pagination', data.pagination, 'employees.loadAll');
            }
        },
        renderTable(items) {
            const tbody = document.getElementById('employees-tbody');
            if (!tbody) return;
            tbody.innerHTML = items.map(emp => `
                <tr>
                    <td>${emp.employee_id}</td>
                    <td>${emp.full_name}</td>
                    <td>${emp.email}</td>
                    <td>${emp.department ? emp.department.name : '-'}</td>
                    <td>${emp.designation ? emp.designation.title : '-'}</td>
                    <td><span class="badge badge-${ERP.utils.getStatusColor(emp.status)}">${emp.status}</span></td>
                    <td>${ERP.utils.formatCurrency(emp.salary)}</td>
                    <td>
                        <button class="btn btn-sm btn-icon btn-secondary"><i class="fas fa-edit"></i></button>
                    </td>
                </tr>
            `).join('');
        },
        openForm() {
            document.getElementById('employee-modal').classList.add('active');
        }
    },

    products: {
        init() { this.loadAll(); },
        async loadAll(page = 1) {
            const search = document.getElementById('product-search')?.value || '';
            const data = await ERP.fetch(`/products?page=${page}&search=${search}`);
            if (data) {
                this.renderTable(data.data);
                ERP.renderPagination('product-pagination', data.pagination, 'products.loadAll');
            }
        },
        renderTable(items) {
            const tbody = document.getElementById('products-tbody');
            if (!tbody) return;
            tbody.innerHTML = items.map(p => `
                <tr>
                    <td>${p.sku}</td>
                    <td>${p.name}</td>
                    <td>${p.category ? p.category.name : '-'}</td>
                    <td>${ERP.utils.formatCurrency(p.unit_price)}</td>
                    <td>${p.stock_quantity}</td>
                    <td><span class="badge badge-${p.is_low_stock ? 'red' : 'green'}">${p.is_low_stock ? 'Low Stock' : 'In Stock'}</span></td>
                    <td>
                        <button class="btn btn-sm btn-icon btn-secondary"><i class="fas fa-edit"></i></button>
                    </td>
                </tr>
            `).join('');
        },
        openForm() {
            document.getElementById('product-modal').classList.add('active');
        },
        async saveForm(event) {
            event.preventDefault();
            const formData = new FormData(event.target);
            const data = Object.fromEntries(formData.entries());
            data.unit_price = parseFloat(data.unit_price);
            data.cost_price = parseFloat(data.cost_price);
            data.stock_quantity = parseInt(data.stock_quantity);
            if (data.category_id) data.category_id = parseInt(data.category_id);
            else delete data.category_id;
            
            const res = await ERP.fetch('/products', {
                method: 'POST',
                body: JSON.stringify(data)
            });
            if (res) {
                document.getElementById('product-modal').classList.remove('active');
                event.target.reset();
                this.loadAll();
            }
        }
    },

    salesOrders: {
        init() { this.loadAll(); },
        async loadAll(page = 1) {
            const data = await ERP.fetch(`/sales-orders?page=${page}`);
            if (data) {
                this.renderTable(data.data);
                ERP.renderPagination('sales-pagination', data.pagination, 'salesOrders.loadAll');
            }
        },
        renderTable(items) {
            const tbody = document.getElementById('sales-tbody');
            if (!tbody) return;
            tbody.innerHTML = items.map(so => `
                <tr>
                    <td>${so.order_number}</td>
                    <td>${so.customer ? so.customer.name : '-'}</td>
                    <td>${ERP.utils.formatDate(so.order_date)}</td>
                    <td>${ERP.utils.formatCurrency(so.total_amount)}</td>
                    <td><span class="badge badge-${ERP.utils.getStatusColor(so.status)}">${so.status}</span></td>
                    <td>
                        <button class="btn btn-sm btn-icon btn-secondary"><i class="fas fa-eye"></i></button>
                    </td>
                </tr>
            `).join('');
        },
        openForm() {
            document.getElementById('sales-modal').classList.add('active');
        },
        async saveForm(event) {
            event.preventDefault();
            const formData = new FormData(event.target);
            const data = Object.fromEntries(formData.entries());
            
            const payload = {
                customer_id: parseInt(data.customer_id),
                items: [
                    {
                        product_id: parseInt(data.product_id),
                        quantity: parseInt(data.quantity)
                    }
                ]
            };
            
            const res = await ERP.fetch('/sales-orders', {
                method: 'POST',
                body: JSON.stringify(payload)
            });
            if (res) {
                document.getElementById('sales-modal').classList.remove('active');
                event.target.reset();
                this.loadAll();
            }
        }
    }
};

document.addEventListener('DOMContentLoaded', () => ERP.init());
