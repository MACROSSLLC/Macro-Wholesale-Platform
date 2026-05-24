from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.product import Product
from app.models.order import CartItem

cart_bp = Blueprint('cart', __name__)


@cart_bp.route('/')
@login_required
def view():
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    subtotal = sum(i.get_subtotal() for i in items)
    discount = subtotal * current_user.get_discount_rate()
    tax = (subtotal - discount) * 0.10
    shipping = 0 if subtotal > 5000 else (150.0 if items else 0)
    total = subtotal - discount + tax + shipping
    return render_template('cart/view.html', items=items,
                           subtotal=subtotal, discount=discount,
                           tax=tax, shipping=shipping, total=total)


@cart_bp.route('/add', methods=['POST'])
@login_required
def add():
    product_id = request.form.get('product_id', type=int)
    qty = request.form.get('quantity', 1, type=int)
    product = Product.query.get_or_404(product_id)

    if qty < product.min_order_qty:
        flash(f'Minimum order quantity is {product.min_order_qty} {product.unit}.', 'warning')
        return redirect(url_for('products.detail', product_id=product_id))
    if qty > product.stock_qty:
        flash(f'Only {product.stock_qty} {product.unit} available in stock.', 'warning')
        return redirect(url_for('products.detail', product_id=product_id))

    item = CartItem.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    if item:
        item.quantity = min(item.quantity + qty, product.stock_qty)
    else:
        item = CartItem(user_id=current_user.id, product_id=product_id, quantity=qty)
        db.session.add(item)
    db.session.commit()
    flash(f'Added {product.name} to cart.', 'success')
    return redirect(request.referrer or url_for('cart.view'))


@cart_bp.route('/update', methods=['POST'])
@login_required
def update():
    item_id = request.form.get('item_id', type=int)
    qty = request.form.get('quantity', type=int)
    item = CartItem.query.filter_by(id=item_id, user_id=current_user.id).first_or_404()
    if qty and qty >= item.product.min_order_qty:
        item.quantity = min(qty, item.product.stock_qty)
        db.session.commit()
        flash('Cart updated.', 'success')
    else:
        flash(f'Minimum order is {item.product.min_order_qty} {item.product.unit}.', 'warning')
    return redirect(url_for('cart.view'))


@cart_bp.route('/remove/<int:item_id>', methods=['POST'])
@login_required
def remove(item_id):
    item = CartItem.query.filter_by(id=item_id, user_id=current_user.id).first_or_404()
    db.session.delete(item)
    db.session.commit()
    flash('Item removed from cart.', 'info')
    return redirect(url_for('cart.view'))


@cart_bp.route('/count')
@login_required
def count():
    n = CartItem.query.filter_by(user_id=current_user.id).count()
    return jsonify({'count': n})
