from flask import Blueprint, render_template
from app.models.product import Product, Category
from app.models.order import Order
from app.models.user import User
from app import db
from sqlalchemy import func

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    featured = Product.query.filter_by(is_featured=True, is_active=True).limit(8).all()
    categories = Category.query.filter_by(parent_id=None).all()
    stats = {
        'products': Product.query.filter_by(is_active=True).count(),
        'suppliers': User.query.filter_by(role='supplier', is_active=True).count(),
        'orders': Order.query.count(),
        'buyers': User.query.filter_by(role='buyer').count(),
    }
    return render_template('index.html', featured=featured, categories=categories, stats=stats)


@main_bp.errorhandler(403)
def forbidden(e):
    return render_template('errors/403.html'), 403


@main_bp.errorhandler(404)
def not_found(e):
    return render_template('errors/404.html'), 404


@main_bp.errorhandler(500)
def server_error(e):
    return render_template('errors/500.html'), 500
