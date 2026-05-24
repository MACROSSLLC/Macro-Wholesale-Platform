from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required
from app import db
from app.models.user import User
from app.models.product import Product, Category
from app.models.order import Order
from app.utils.decorators import admin_required
from sqlalchemy import func
from datetime import datetime, timedelta

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    # Stats
    total_revenue = db.session.query(func.sum(Order.total_amount))\
                     .filter(Order.status != 'cancelled').scalar() or 0
    total_orders = Order.query.count()
    total_users = User.query.count()
    total_products = Product.query.filter_by(is_active=True).count()

    # Monthly revenue (last 6 months)
    six_months_ago = datetime.utcnow() - timedelta(days=180)
    monthly_data = db.session.query(
        func.strftime('%Y-%m', Order.created_at).label('month'),
        func.sum(Order.total_amount).label('revenue'),
        func.count(Order.id).label('count')
    ).filter(Order.created_at >= six_months_ago, Order.status != 'cancelled')\
     .group_by(func.strftime('%Y-%m', Order.created_at))\
     .order_by('month').all()

    # Recent orders
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()

    # Order status breakdown
    status_data = db.session.query(Order.status, func.count(Order.id))\
                   .group_by(Order.status).all()

    # Top products by revenue
    from app.models.order import OrderItem
    top_products = db.session.query(
        Product.name,
        func.sum(OrderItem.subtotal).label('revenue'),
        func.sum(OrderItem.quantity).label('qty')
    ).join(OrderItem, Product.id == OrderItem.product_id)\
     .group_by(Product.id)\
     .order_by(func.sum(OrderItem.subtotal).desc()).limit(5).all()

    # Low stock alert
    low_stock = Product.query.filter(Product.stock_qty < 50, Product.is_active == True).all()

    return render_template('admin/dashboard.html',
                           total_revenue=total_revenue,
                           total_orders=total_orders,
                           total_users=total_users,
                           total_products=total_products,
                           monthly_data=monthly_data,
                           recent_orders=recent_orders,
                           status_data=status_data,
                           top_products=top_products,
                           low_stock=low_stock)


@admin_bp.route('/orders')
@login_required
@admin_required
def orders():
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '')
    query = Order.query
    if status:
        query = query.filter_by(status=status)
    orders = query.order_by(Order.created_at.desc()).paginate(page=page, per_page=20)
    return render_template('admin/orders.html', orders=orders, status_filter=status)


@admin_bp.route('/orders/<int:order_id>/status', methods=['POST'])
@login_required
@admin_required
def update_order_status(order_id):
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get('status')
    valid = ['pending', 'confirmed', 'processing', 'shipped', 'delivered', 'cancelled', 'refunded']
    if new_status in valid:
        order.status = new_status
        if request.form.get('tracking_number'):
            order.tracking_number = request.form.get('tracking_number')
        if request.form.get('payment_status'):
            order.payment_status = request.form.get('payment_status')
        db.session.commit()
        flash(f'Order {order.order_number} updated to {new_status}.', 'success')
    return redirect(url_for('admin.orders'))


@admin_bp.route('/users')
@login_required
@admin_required
def users():
    page = request.args.get('page', 1, type=int)
    role = request.args.get('role', '')
    query = User.query
    if role:
        query = query.filter_by(role=role)
    users = query.order_by(User.created_at.desc()).paginate(page=page, per_page=20)
    return render_template('admin/users.html', users=users, role_filter=role)


@admin_bp.route('/users/<int:user_id>/tier', methods=['POST'])
@login_required
@admin_required
def update_user_tier(user_id):
    user = User.query.get_or_404(user_id)
    tier = request.form.get('tier')
    if tier in ('standard', 'silver', 'gold', 'platinum'):
        user.tier = tier
        db.session.commit()
        flash(f'{user.username} tier updated to {tier}.', 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/users/<int:user_id>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_user(user_id):
    user = User.query.get_or_404(user_id)
    user.is_active = not user.is_active
    db.session.commit()
    state = 'activated' if user.is_active else 'deactivated'
    flash(f'{user.username} has been {state}.', 'info')
    return redirect(url_for('admin.users'))


@admin_bp.route('/categories', methods=['GET', 'POST'])
@login_required
@admin_required
def categories():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        if name:
            from app.utils.helpers import slugify
            cat = Category(
                name=name,
                slug=slugify(name),
                description=request.form.get('description', ''),
                icon=request.form.get('icon', 'bi-box'),
            )
            db.session.add(cat)
            db.session.commit()
            flash(f'Category "{name}" created.', 'success')
        return redirect(url_for('admin.categories'))
    cats = Category.query.order_by(Category.name).all()
    return render_template('admin/categories.html', categories=cats)
