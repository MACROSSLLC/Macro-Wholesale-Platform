from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models.order import Order, OrderItem, CartItem

orders_bp = Blueprint('orders', __name__)


@orders_bp.route('/')
@login_required
def list_orders():
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '')
    query = Order.query.filter_by(buyer_id=current_user.id)
    if status:
        query = query.filter_by(status=status)
    orders = query.order_by(Order.created_at.desc()).paginate(page=page, per_page=15)
    return render_template('orders/list.html', orders=orders, status_filter=status)


@orders_bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    if not cart_items:
        flash('Your cart is empty.', 'warning')
        return redirect(url_for('cart.view'))

    if request.method == 'POST':
        shipping_address = request.form.get('shipping_address', '').strip()
        shipping_method = request.form.get('shipping_method', 'Standard Freight')
        payment_method = request.form.get('payment_method', 'bank_transfer')
        notes = request.form.get('notes', '')

        if not shipping_address:
            flash('Shipping address is required.', 'danger')
            return redirect(url_for('orders.checkout'))

        order = Order(
            buyer_id=current_user.id,
            shipping_address=shipping_address,
            shipping_method=shipping_method,
            payment_method=payment_method,
            notes=notes,
        )
        db.session.add(order)
        db.session.flush()  # get order.id

        for ci in cart_items:
            price = ci.product.get_price_for_qty(ci.quantity)
            item = OrderItem(
                order_id=order.id,
                product_id=ci.product_id,
                quantity=ci.quantity,
                unit_price=price,
                subtotal=price * ci.quantity,
            )
            db.session.add(item)
            # Reduce stock
            ci.product.stock_qty = max(0, ci.product.stock_qty - ci.quantity)

        db.session.flush()
        order.calculate_totals(discount_rate=current_user.get_discount_rate())

        # Clear cart
        CartItem.query.filter_by(user_id=current_user.id).delete()
        db.session.commit()

        flash(f'Order {order.order_number} placed successfully!', 'success')
        return redirect(url_for('orders.detail', order_id=order.id))

    subtotal = sum(i.get_subtotal() for i in cart_items)
    discount = subtotal * current_user.get_discount_rate()
    tax = (subtotal - discount) * 0.10
    shipping = 0 if subtotal > 5000 else 150.0
    total = subtotal - discount + tax + shipping
    return render_template('orders/checkout.html',
                           cart_items=cart_items,
                           subtotal=subtotal, discount=discount,
                           tax=tax, shipping=shipping, total=total)


@orders_bp.route('/<int:order_id>')
@login_required
def detail(order_id):
    order = Order.query.get_or_404(order_id)
    if order.buyer_id != current_user.id and not current_user.is_admin:
        from flask import abort
        abort(403)
    items = order.items.all()
    return render_template('orders/detail.html', order=order, items=items)


@orders_bp.route('/<int:order_id>/cancel', methods=['POST'])
@login_required
def cancel_order(order_id):
    order = Order.query.get_or_404(order_id)
    if order.buyer_id != current_user.id:
        from flask import abort
        abort(403)
    if order.status not in ('pending', 'confirmed'):
        flash('This order cannot be cancelled.', 'warning')
        return redirect(url_for('orders.detail', order_id=order_id))
    order.status = 'cancelled'
    # Restore stock
    for item in order.items:
        item.product.stock_qty += item.quantity
    db.session.commit()
    flash('Order cancelled successfully.', 'info')
    return redirect(url_for('orders.list_orders'))
