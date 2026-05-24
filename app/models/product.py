from app import db
from datetime import datetime


class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    slug = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)
    icon = db.Column(db.String(50), default='bi-box')
    parent_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    products = db.relationship('Product', backref='category', lazy='dynamic')
    children = db.relationship('Category', backref=db.backref('parent', remote_side=[id]))

    def __repr__(self):
        return f'<Category {self.name}>'


class Product(db.Model):
    __tablename__ = 'products'

    id = db.Column(db.Integer, primary_key=True)
    sku = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    supplier_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Pricing
    unit_price = db.Column(db.Float, nullable=False)       # retail/base price
    wholesale_price = db.Column(db.Float, nullable=False)  # standard wholesale
    bulk_price = db.Column(db.Float)                       # bulk discount price
    bulk_min_qty = db.Column(db.Integer, default=100)      # min qty for bulk price

    # Stock
    stock_qty = db.Column(db.Integer, default=0)
    min_order_qty = db.Column(db.Integer, default=10)
    unit = db.Column(db.String(20), default='pcs')  # pcs, kg, box, pallet

    # Meta
    brand = db.Column(db.String(100))
    origin_country = db.Column(db.String(80))
    weight_kg = db.Column(db.Float)
    is_active = db.Column(db.Boolean, default=True)
    is_featured = db.Column(db.Boolean, default=False)
    image_url = db.Column(db.String(300), default='/static/img/placeholder.png')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    cart_items = db.relationship('CartItem', backref='product', lazy='dynamic', cascade='all, delete-orphan')
    order_items = db.relationship('OrderItem', backref='product', lazy='dynamic')

    def get_price_for_qty(self, qty):
        """Return the correct price tier for a given quantity."""
        if self.bulk_price and qty >= self.bulk_min_qty:
            return self.bulk_price
        return self.wholesale_price

    def get_price_tiers(self):
        tiers = [{'min_qty': self.min_order_qty, 'price': self.wholesale_price, 'label': 'Standard'}]
        if self.bulk_price:
            tiers.append({'min_qty': self.bulk_min_qty, 'price': self.bulk_price, 'label': 'Bulk'})
        return tiers

    def __repr__(self):
        return f'<Product {self.sku}: {self.name}>'
