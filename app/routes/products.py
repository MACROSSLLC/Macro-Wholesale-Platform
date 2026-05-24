from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app import db
from app.models.product import Product, Category
from app.utils.decorators import supplier_required
from app.utils.helpers import slugify

products_bp = Blueprint('products', __name__)


@products_bp.route('/')
def catalog():
    page = request.args.get('page', 1, type=int)
    category_id = request.args.get('category', type=int)
    search = request.args.get('q', '').strip()
    sort = request.args.get('sort', 'name')

    query = Product.query.filter_by(is_active=True)

    if category_id:
        query = query.filter_by(category_id=category_id)
    if search:
        query = query.filter(
            db.or_(Product.name.ilike(f'%{search}%'),
                   Product.description.ilike(f'%{search}%'),
                   Product.brand.ilike(f'%{search}%'),
                   Product.sku.ilike(f'%{search}%'))
        )

    sort_map = {
        'name': Product.name,
        'price_asc': Product.wholesale_price,
        'price_desc': Product.wholesale_price.desc(),
        'newest': Product.created_at.desc(),
    }
    query = query.order_by(sort_map.get(sort, Product.name))

    products = query.paginate(page=page, per_page=16, error_out=False)
    categories = Category.query.filter_by(parent_id=None).all()

    return render_template('products/catalog.html',
                           products=products, categories=categories,
                           selected_category=category_id, search=search, sort=sort)


@products_bp.route('/<int:product_id>')
def detail(product_id):
    product = Product.query.get_or_404(product_id)
    if not product.is_active and not (current_user.is_authenticated and current_user.is_admin):
        abort(404)
    related = Product.query.filter_by(category_id=product.category_id, is_active=True)\
                    .filter(Product.id != product.id).limit(4).all()
    return render_template('products/detail.html', product=product, related=related)


@products_bp.route('/manage')
@login_required
@supplier_required
def manage():
    page = request.args.get('page', 1, type=int)
    if current_user.is_admin:
        products = Product.query.order_by(Product.created_at.desc()).paginate(page=page, per_page=20)
    else:
        products = Product.query.filter_by(supplier_id=current_user.id)\
                          .order_by(Product.created_at.desc()).paginate(page=page, per_page=20)
    return render_template('products/manage.html', products=products)


@products_bp.route('/new', methods=['GET', 'POST'])
@login_required
@supplier_required
def new_product():
    categories = Category.query.all()
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        if not name:
            flash('Product name is required.', 'danger')
            return render_template('products/form.html', categories=categories, product=None)

        import random
        sku = request.form.get('sku', '').strip() or f'SKU-{random.randint(10000,99999)}'

        product = Product(
            name=name,
            sku=sku,
            description=request.form.get('description', ''),
            category_id=int(request.form.get('category_id', 1)),
            supplier_id=current_user.id,
            unit_price=float(request.form.get('unit_price', 0)),
            wholesale_price=float(request.form.get('wholesale_price', 0)),
            bulk_price=float(request.form.get('bulk_price') or 0) or None,
            bulk_min_qty=int(request.form.get('bulk_min_qty', 100)),
            stock_qty=int(request.form.get('stock_qty', 0)),
            min_order_qty=int(request.form.get('min_order_qty', 10)),
            unit=request.form.get('unit', 'pcs'),
            brand=request.form.get('brand', ''),
            origin_country=request.form.get('origin_country', ''),
            weight_kg=float(request.form.get('weight_kg') or 0) or None,
            is_featured=bool(request.form.get('is_featured')),
        )
        db.session.add(product)
        db.session.commit()
        flash('Product created successfully!', 'success')
        return redirect(url_for('products.manage'))
    return render_template('products/form.html', categories=categories, product=None)


@products_bp.route('/<int:product_id>/edit', methods=['GET', 'POST'])
@login_required
@supplier_required
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    if not current_user.is_admin and product.supplier_id != current_user.id:
        abort(403)
    categories = Category.query.all()
    if request.method == 'POST':
        product.name = request.form.get('name', product.name).strip()
        product.description = request.form.get('description', '')
        product.category_id = int(request.form.get('category_id', product.category_id))
        product.unit_price = float(request.form.get('unit_price', product.unit_price))
        product.wholesale_price = float(request.form.get('wholesale_price', product.wholesale_price))
        bulk = request.form.get('bulk_price', '')
        product.bulk_price = float(bulk) if bulk else None
        product.bulk_min_qty = int(request.form.get('bulk_min_qty', product.bulk_min_qty))
        product.stock_qty = int(request.form.get('stock_qty', product.stock_qty))
        product.min_order_qty = int(request.form.get('min_order_qty', product.min_order_qty))
        product.unit = request.form.get('unit', product.unit)
        product.brand = request.form.get('brand', '')
        product.origin_country = request.form.get('origin_country', '')
        product.is_featured = bool(request.form.get('is_featured'))
        product.is_active = bool(request.form.get('is_active'))
        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('products.manage'))
    return render_template('products/form.html', categories=categories, product=product)


@products_bp.route('/<int:product_id>/delete', methods=['POST'])
@login_required
@supplier_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    if not current_user.is_admin and product.supplier_id != current_user.id:
        abort(403)
    product.is_active = False
    db.session.commit()
    flash('Product deactivated.', 'info')
    return redirect(url_for('products.manage'))
