"""
Seed the database with demo data.
Run: python seed.py
"""
from app import create_app, db
from app.models.user import User
from app.models.product import Product, Category
from app.models.order import Order, OrderItem
from datetime import datetime, timedelta
import random

app = create_app()

CATEGORIES = [
    ('Electronics', 'electronics', 'bi-cpu', 'Consumer and industrial electronics'),
    ('Textiles & Apparel', 'textiles', 'bi-scissors', 'Clothing, fabrics and accessories'),
    ('Industrial Tools', 'tools', 'bi-tools', 'Hand and power tools'),
    ('Food & Beverages', 'food', 'bi-cup-hot', 'Packaged food and drink products'),
    ('Health & Beauty', 'health', 'bi-heart-pulse', 'Personal care and wellness products'),
    ('Office Supplies', 'office', 'bi-briefcase', 'Stationery and office equipment'),
]

PRODUCTS = [
    # Electronics
    ('USB-C Hub 7-in-1', 'UCH-001', 'Electronics', 'AlphaGadget', 'China', 89.99, 42.50, 35.00, 200, 500, 50, 'pcs', True),
    ('Wireless Bluetooth Earbuds', 'WBE-002', 'Electronics', 'SoundPeak', 'China', 199.99, 89.99, 72.00, 100, 800, 20, 'pcs', True),
    ('4K Security Camera', 'SEC-003', 'Electronics', 'VisionTech', 'China', 149.99, 68.00, 55.00, 200, 300, 30, 'pcs', False),
    ('Smart LED Strip 5m', 'LED-004', 'Electronics', 'LightMaster', 'China', 45.99, 18.50, 14.00, 300, 1000, 50, 'pcs', True),
    ('Portable Power Bank 20000mAh', 'PWR-005', 'Electronics', 'ChargePlus', 'China', 69.99, 28.00, 22.50, 200, 600, 30, 'pcs', False),
    # Textiles
    ('Cotton T-Shirt (Unisex)', 'TSH-010', 'Textiles & Apparel', 'FabricCo', 'Bangladesh', 25.00, 8.50, 6.80, 100, 500, 50, 'pcs', True),
    ('Premium Hooded Sweatshirt', 'SWT-011', 'Textiles & Apparel', 'UrbanWear', 'Bangladesh', 55.00, 22.00, 18.00, 200, 300, 24, 'pcs', False),
    ('100% Linen Fabric Roll', 'LIN-012', 'Textiles & Apparel', 'NaturalFibers', 'India', 8.50, 3.20, None, None, 2000, 100, 'meter', False),
    # Industrial Tools
    ('Professional Drill Set 18V', 'DRL-020', 'Industrial Tools', 'ToolMaster', 'Germany', 289.00, 145.00, 118.00, 50, 150, 10, 'set', True),
    ('Heavy Duty Work Gloves (pair)', 'GLV-021', 'Industrial Tools', 'SafeHands', 'China', 18.99, 6.50, 4.80, 200, 500, 50, 'pcs', False),
    ('Industrial Tape Measure 50m', 'TMP-022', 'Industrial Tools', 'MeasurePro', 'Taiwan', 32.00, 12.50, 9.80, 100, 300, 30, 'pcs', False),
    # Food & Beverages
    ('Green Tea (100 bags)', 'TEA-030', 'Food & Beverages', 'LeafHarvest', 'China', 24.99, 9.50, 7.20, 500, 1200, 100, 'box', True),
    ('Instant Noodles (24pk)', 'NOO-031', 'Food & Beverages', 'NoodleCo', 'Vietnam', 19.99, 7.80, 6.20, 200, 2000, 100, 'box', False),
    ('Mineral Water 500ml (24pk)', 'WAT-032', 'Food & Beverages', 'ClearSpring', 'France', 14.99, 5.50, 4.00, 300, 5000, 100, 'box', True),
    # Health & Beauty
    ('Vitamin C Serum 30ml', 'SRM-040', 'Health & Beauty', 'GlowLabs', 'South Korea', 42.00, 16.50, 13.00, 100, 400, 30, 'pcs', True),
    ('Natural Shampoo 500ml', 'SHP-041', 'Health & Beauty', 'NaturaCare', 'Germany', 28.00, 10.50, 8.50, 200, 600, 50, 'pcs', False),
    # Office
    ('A4 Copy Paper 500 sheets', 'PAP-050', 'Office Supplies', 'PaperMill', 'Finland', 12.99, 4.80, 3.50, 200, 5000, 100, 'box', False),
    ('Ergonomic Office Chair', 'CHR-051', 'Office Supplies', 'ComfortSeat', 'China', 399.00, 185.00, 150.00, 20, 80, 5, 'pcs', True),
    ('Wireless Mouse', 'MOU-052', 'Office Supplies', 'ClickPro', 'China', 49.99, 18.50, 14.00, 100, 400, 30, 'pcs', False),
]

def seed():
    with app.app_context():
        db.create_all()

        # Clear existing
        OrderItem.query.delete()
        Order.query.delete()
        from app.models.order import CartItem
        CartItem.query.delete()
        Product.query.delete()
        Category.query.delete()
        User.query.delete()
        db.session.commit()

        print("🌱 Seeding users…")
        admin = User(username='admin', email='admin@macro.com', role='admin',
                     company_name='Macro Wholesale Corp', tier='platinum', is_verified=True)
        admin.set_password('admin1234')

        supplier1 = User(username='supplier1', email='supplier@example.com', role='supplier',
                         company_name='GlobalSupply Ltd', phone='+1-800-SUPPLY', tier='gold', is_verified=True)
        supplier1.set_password('supplier1234')

        supplier2 = User(username='techdist', email='techdist@example.com', role='supplier',
                         company_name='TechDist International', tier='silver', is_verified=True)
        supplier2.set_password('supplier1234')

        buyer1 = User(username='buyer1', email='buyer@example.com', role='buyer',
                      company_name='MegaMart Inc.', phone='+1-555-0100', tier='gold',
                      address='123 Commerce St, New York, NY 10001, USA', is_verified=True)
        buyer1.set_password('buyer1234')

        buyer2 = User(username='retailking', email='retail@example.com', role='buyer',
                      company_name='RetailKing Stores', tier='silver', is_verified=True)
        buyer2.set_password('buyer1234')

        buyer3 = User(username='shopmaster', email='shop@example.com', role='buyer',
                      company_name='ShopMaster Group', tier='standard')
        buyer3.set_password('buyer1234')

        for u in [admin, supplier1, supplier2, buyer1, buyer2, buyer3]:
            db.session.add(u)
        db.session.commit()

        print("🌱 Seeding categories…")
        cat_map = {}
        for name, slug, icon, desc in CATEGORIES:
            c = Category(name=name, slug=slug, icon=icon, description=desc)
            db.session.add(c)
            db.session.flush()
            cat_map[name] = c.id
        db.session.commit()

        print("🌱 Seeding products…")
        suppliers = [supplier1, supplier2]
        for i, row in enumerate(PRODUCTS):
            name, sku, cat_name, brand, country, retail, ws, bulk, bulk_min, stock, moq, unit, featured = row
            p = Product(
                name=name, sku=sku,
                category_id=cat_map[cat_name],
                supplier_id=suppliers[i % 2].id,
                brand=brand, origin_country=country,
                unit_price=retail, wholesale_price=ws,
                bulk_price=bulk, bulk_min_qty=bulk_min or 100,
                stock_qty=stock, min_order_qty=moq, unit=unit,
                is_featured=featured, is_active=True,
                weight_kg=round(random.uniform(0.1, 5.0), 2)
            )
            db.session.add(p)
        db.session.commit()

        print("🌱 Seeding orders…")
        products = Product.query.all()
        buyers = [buyer1, buyer2, buyer3]
        statuses = ['pending', 'confirmed', 'processing', 'shipped', 'delivered']
        pay_statuses = ['unpaid', 'paid', 'paid', 'paid', 'paid']

        for i in range(20):
            buyer = buyers[i % len(buyers)]
            status = statuses[i % len(statuses)]
            order = Order(
                buyer_id=buyer.id,
                status=status,
                payment_status=pay_statuses[i % len(pay_statuses)],
                payment_method=random.choice(['bank_transfer', 'letter_of_credit', 'paypal']),
                shipping_address='123 Commerce St, New York, NY 10001, USA',
                shipping_method=random.choice(['Standard Freight', 'Express Freight']),
                created_at=datetime.utcnow() - timedelta(days=random.randint(0, 180))
            )
            db.session.add(order)
            db.session.flush()

            # 1-4 items per order
            chosen = random.sample(products, k=random.randint(1, 4))
            for prod in chosen:
                qty = prod.min_order_qty * random.randint(1, 5)
                price = prod.get_price_for_qty(qty)
                item = OrderItem(order_id=order.id, product_id=prod.id,
                                 quantity=qty, unit_price=price, subtotal=price * qty)
                db.session.add(item)

            db.session.flush()
            order.calculate_totals(discount_rate=buyer.get_discount_rate())

        db.session.commit()
        print("✅ Seed complete!")
        print("\n📋 Demo Accounts:")
        print("   Admin:    admin@macro.com / admin1234")
        print("   Buyer:    buyer@example.com / buyer1234")
        print("   Supplier: supplier@example.com / supplier1234")

if __name__ == '__main__':
    seed()
