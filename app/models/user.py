from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='buyer')  # buyer, supplier, admin
    company_name = db.Column(db.String(200))
    phone = db.Column(db.String(30))
    address = db.Column(db.Text)
    tax_id = db.Column(db.String(50))
    credit_limit = db.Column(db.Float, default=0.0)
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    tier = db.Column(db.String(20), default='standard')  # standard, silver, gold, platinum
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    # Relationships
    orders = db.relationship('Order', backref='buyer', lazy='dynamic', foreign_keys='Order.buyer_id')
    cart_items = db.relationship('CartItem', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    products = db.relationship('Product', backref='supplier', lazy='dynamic', foreign_keys='Product.supplier_id')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_discount_rate(self):
        discounts = {'standard': 0, 'silver': 0.05, 'gold': 0.10, 'platinum': 0.15}
        return discounts.get(self.tier, 0)

    @property
    def is_admin(self):
        return self.role == 'admin'

    @property
    def is_supplier(self):
        return self.role == 'supplier'

    def __repr__(self):
        return f'<User {self.username} [{self.role}]>'
