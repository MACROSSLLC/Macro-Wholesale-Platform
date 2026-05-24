from app import db
from datetime import datetime
import random
import string


def generate_order_number():
    chars = string.ascii_uppercase + string.digits
    return 'MWP-' + ''.join(random.choices(chars, k=8))


class Order(db.Model):
    __tablename__ = 'orders'

    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(20), unique=True, nullable=False, default=generate_order_number)
    buyer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Status: pending, confirmed, processing, shipped, delivered, cancelled, refunded
    status = db.Column(db.String(30), default='pending')
    payment_status = db.Column(db.String(20), default='unpaid')  # unpaid, paid, partial, refunded
    payment_method = db.Column(db.String(50), default='bank_transfer')

    # Amounts
    subtotal = db.Column(db.Float, default=0.0)
    discount_amount = db.Column(db.Float, default=0.0)
    tax_amount = db.Column(db.Float, default=0.0)
    shipping_amount = db.Column(db.Float, default=0.0)
    total_amount = db.Column(db.Float, default=0.0)

    # Shipping
    shipping_address = db.Column(db.Text)
    shipping_method = db.Column(db.String(100))
    tracking_number = db.Column(db.String(100))

    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    items = db.relationship('OrderItem', backref='order', lazy='dynamic', cascade='all, delete-orphan')

    STATUS_COLORS = {
        'pending': 'warning',
        'confirmed': 'info',
        'processing': 'primary',
        'shipped': 'secondary',
        'delivered': 'success',
        'cancelled': 'danger',
        'refunded': 'dark',
    }

    def get_status_color(self):
        return self.STATUS_COLORS.get(self.status, 'secondary')

    def calculate_totals(self, discount_rate=0):
        self.subtotal = sum(item.subtotal for item in self.items)
        self.discount_amount = self.subtotal * discount_rate
        self.tax_amount = (self.subtotal - self.discount_amount) * 0.10  # 10% tax
        self.shipping_amount = 0 if self.subtotal > 5000 else 150.0  # Free shipping over $5k
        self.total_amount = (self.subtotal - self.discount_amount + self.tax_amount + self.shipping_amount)

    def __repr__(self):
        return f'<Order {self.order_number}>'


class OrderItem(db.Model):
    __tablename__ = 'order_items'

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    subtotal = db.Column(db.Float, nullable=False)

    def __repr__(self):
        return f'<OrderItem order={self.order_id} product={self.product_id} qty={self.quantity}>'


class CartItem(db.Model):
    __tablename__ = 'cart_items'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def get_price(self):
        return self.product.get_price_for_qty(self.quantity)

    def get_subtotal(self):
        return self.get_price() * self.quantity

    def __repr__(self):
        return f'<CartItem user={self.user_id} product={self.product_id} qty={self.quantity}>'
