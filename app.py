from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'plantshop-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///plants.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ─── MODELS ──────────────────────────────────────────────────────────────────

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    orders = db.relationship('Order', backref='user', lazy=True)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    icon = db.Column(db.String(10), default='🌿')
    plants = db.relationship('Plant', backref='category', lazy=True)

class Plant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    scientific_name = db.Column(db.String(120))
    description = db.Column(db.Text)
    care_instructions = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    stock_quantity = db.Column(db.Integer, default=0)
    image_emoji = db.Column(db.String(10), default='🌿')
    light_requirement = db.Column(db.String(50))
    size = db.Column(db.String(50))
    difficulty_level = db.Column(db.String(20))
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'))
    featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    order_date = db.Column(db.DateTime, default=datetime.utcnow)
    total_amount = db.Column(db.Float)
    status = db.Column(db.String(20), default='Processing')
    shipping_address = db.Column(db.Text)
    email = db.Column(db.String(120))
    items = db.relationship('OrderItem', backref='order', lazy=True)

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'))
    plant_id = db.Column(db.Integer, db.ForeignKey('plant.id'))
    quantity = db.Column(db.Integer)
    price_at_time = db.Column(db.Float)
    plant = db.relationship('Plant')

# ─── HELPERS ─────────────────────────────────────────────────────────────────

def get_cart():
    return session.get('cart', {})

def get_cart_count():
    cart = get_cart()
    return sum(cart.values())

def get_cart_total():
    cart = get_cart()
    total = 0
    for plant_id, qty in cart.items():
        plant = Plant.query.get(int(plant_id))
        if plant:
            total += plant.price * qty
    return round(total, 2)

def current_user():
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None

app.jinja_env.globals['get_cart_count'] = get_cart_count
app.jinja_env.globals['current_user'] = current_user

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user():
            flash('Please log in or register to continue.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# ─── ROUTES ──────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    featured = Plant.query.filter_by(featured=True).limit(6).all()
    categories = Category.query.all()
    return render_template('index.html', featured=featured, categories=categories)

@app.route('/shop')
def shop():
    query = Plant.query
    light = request.args.get('light')
    size = request.args.get('size')
    difficulty = request.args.get('difficulty')
    category_id = request.args.get('category')
    price_max = request.args.get('price_max', type=float)
    search = request.args.get('search', '')

    if light:
        query = query.filter_by(light_requirement=light)
    if size:
        query = query.filter_by(size=size)
    if difficulty:
        query = query.filter_by(difficulty_level=difficulty)
    if category_id:
        query = query.filter_by(category_id=category_id)
    if price_max:
        query = query.filter(Plant.price <= price_max)
    if search:
        query = query.filter(Plant.name.ilike(f'%{search}%'))

    plants = query.all()
    categories = Category.query.all()
    return render_template('shop.html', plants=plants, categories=categories,
                           filters=request.args, search=search)

@app.route('/plant/<int:plant_id>')
def plant_detail(plant_id):
    plant = Plant.query.get_or_404(plant_id)
    related = Plant.query.filter_by(category_id=plant.category_id).filter(Plant.id != plant_id).limit(3).all()
    return render_template('product_detail.html', plant=plant, related=related)

@app.route('/cart')
@login_required
def cart():
    cart = get_cart()
    items = []
    for plant_id, qty in cart.items():
        plant = Plant.query.get(int(plant_id))
        if plant:
            items.append({'plant': plant, 'qty': qty, 'subtotal': round(plant.price * qty, 2)})
    total = get_cart_total()
    return render_template('cart.html', items=items, total=total)

@app.route('/cart/add/<int:plant_id>', methods=['POST'])
@login_required
def add_to_cart(plant_id):
    cart = get_cart()
    key = str(plant_id)
    qty = int(request.form.get('quantity', 1))
    cart[key] = cart.get(key, 0) + qty
    session['cart'] = cart
    flash('Added to cart!', 'success')
    return redirect(request.referrer or url_for('shop'))

@app.route('/cart/remove/<int:plant_id>')
@login_required
def remove_from_cart(plant_id):
    cart = get_cart()
    cart.pop(str(plant_id), None)
    session['cart'] = cart
    return redirect(url_for('cart'))

@app.route('/cart/update', methods=['POST'])
@login_required
def update_cart():
    cart = get_cart()
    for key in list(cart.keys()):
        qty = request.form.get(f'qty_{key}', type=int)
        if qty and qty > 0:
            cart[key] = qty
        elif qty == 0:
            cart.pop(key, None)
    session['cart'] = cart
    return redirect(url_for('cart'))

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart = get_cart()
    if not cart:
        return redirect(url_for('cart'))

    items = []
    for plant_id, qty in cart.items():
        plant = Plant.query.get(int(plant_id))
        if plant:
            items.append({'plant': plant, 'qty': qty, 'subtotal': round(plant.price * qty, 2)})
    total = get_cart_total()

    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        address = request.form.get('address')
        city = request.form.get('city')
        zip_code = request.form.get('zip')

        shipping_address = f"{name}, {address}, {city} {zip_code}"

        order = Order(
            user_id=session.get('user_id'),
            total_amount=total,
            shipping_address=shipping_address,
            email=email,
            status='Processing'
        )
        db.session.add(order)
        db.session.flush()

        for plant_id, qty in cart.items():
            plant = Plant.query.get(int(plant_id))
            if plant:
                item = OrderItem(order_id=order.id, plant_id=plant.id,
                                 quantity=qty, price_at_time=plant.price)
                db.session.add(item)

        db.session.commit()
        session['cart'] = {}
        return redirect(url_for('order_confirmation', order_id=order.id))

    return render_template('checkout.html', items=items, total=total)

@app.route('/order/<int:order_id>')
@login_required
def order_confirmation(order_id):
    order = Order.query.get_or_404(order_id)
    user = current_user()
    if order.user_id and order.user_id != user.id and not user.is_admin:
        flash('You do not have access to this order.', 'error')
        return redirect(url_for('profile'))
    return render_template('order_confirmation.html', order=order)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return redirect(url_for('register'))
        user = User(username=username, email=email,
                    password_hash=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        session['user_id'] = user.id
        flash('Welcome to Verdant!', 'success')
        return redirect(url_for('index'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('index'))
        flash('Invalid credentials.', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('Logged out.', 'success')
    return redirect(url_for('index'))

@app.route('/profile')
@login_required
def profile():
    user = current_user()
    orders = Order.query.filter_by(user_id=user.id).order_by(Order.order_date.desc()).all()
    return render_template('profile.html', user=user, orders=orders)

# ─── ADMIN ───────────────────────────────────────────────────────────────────

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        user = current_user()
        if not user or not user.is_admin:
            flash('Admin access required.', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated

@app.route('/admin')
@admin_required
def admin_dashboard():
    total_plants = Plant.query.count()
    total_orders = Order.query.count()
    total_users = User.query.count()
    total_revenue = db.session.query(db.func.sum(Order.total_amount)).scalar() or 0
    recent_orders = Order.query.order_by(Order.order_date.desc()).limit(5).all()
    low_stock = Plant.query.filter(Plant.stock_quantity < 5).all()
    return render_template('admin/dashboard.html', total_plants=total_plants,
                           total_orders=total_orders, total_users=total_users,
                           total_revenue=round(total_revenue, 2),
                           recent_orders=recent_orders, low_stock=low_stock)

@app.route('/admin/plants', methods=['GET', 'POST'])
@admin_required
def admin_plants():
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            plant = Plant(
                name=request.form['name'],
                scientific_name=request.form.get('scientific_name'),
                description=request.form.get('description'),
                care_instructions=request.form.get('care_instructions'),
                price=float(request.form['price']),
                stock_quantity=int(request.form.get('stock', 0)),
                image_emoji=request.form.get('image_emoji', '🌿'),
                light_requirement=request.form.get('light'),
                size=request.form.get('size'),
                difficulty_level=request.form.get('difficulty'),
                category_id=int(request.form.get('category_id', 1)),
                featured=bool(request.form.get('featured'))
            )
            db.session.add(plant)
            db.session.commit()
            flash('Plant added!', 'success')
        elif action == 'delete':
            plant = Plant.query.get(int(request.form['plant_id']))
            if plant:
                db.session.delete(plant)
                db.session.commit()
                flash('Plant deleted.', 'success')
        return redirect(url_for('admin_plants'))

    plants = Plant.query.all()
    categories = Category.query.all()
    return render_template('admin/plants.html', plants=plants, categories=categories)

@app.route('/admin/orders')
@admin_required
def admin_orders():
    orders = Order.query.order_by(Order.order_date.desc()).all()
    return render_template('admin/orders.html', orders=orders)

@app.route('/admin/orders/update/<int:order_id>', methods=['POST'])
@admin_required
def update_order_status(order_id):
    order = Order.query.get_or_404(order_id)
    order.status = request.form['status']
    db.session.commit()
    flash('Order updated.', 'success')
    return redirect(url_for('admin_orders'))

# ─── API ─────────────────────────────────────────────────────────────────────

@app.route('/api/cart/count')
def api_cart_count():
    return jsonify({'count': get_cart_count()})

# ─── SEED ────────────────────────────────────────────────────────────────────

def seed_data():
    if Category.query.first():
        return

    cats = [
        Category(name='Succulents', icon='🪨'),
        Category(name='Foliage', icon='🌿'),
        Category(name='Flowering', icon='🌸'),
        Category(name='Air Plants', icon='💨'),
        Category(name='Ferns', icon='🌱'),
        Category(name='Palms', icon='🌴'),
    ]
    db.session.add_all(cats)
    db.session.flush()

    plants_data = [
        dict(name='Snake Plant', scientific_name='Sansevieria trifasciata',
             description='Nearly indestructible and perfect for beginners. Tolerates low light, drought, and neglect with grace.',
             care_instructions='Water every 2-3 weeks. Avoid overwatering. Tolerates low to bright indirect light.',
             price=24.99, stock_quantity=25, image_emoji='🐍', light_requirement='Low Light',
             size='Medium (6-12")', difficulty_level='Beginner', category_id=cats[1].id, featured=True),
        dict(name='Monstera Deliciosa', scientific_name='Monstera deliciosa',
             description='The iconic Swiss cheese plant. Its dramatic split leaves make it a stunning statement piece.',
             care_instructions='Water weekly. Loves humidity. Bright indirect light is ideal.',
             price=45.99, stock_quantity=15, image_emoji='🌿', light_requirement='Bright Indirect',
             size='Large (12-24")', difficulty_level='Intermediate', category_id=cats[1].id, featured=True),
        dict(name='Echeveria', scientific_name='Echeveria elegans',
             description='A rosette-shaped succulent with powdery blue-green leaves. Drought-tolerant and low maintenance.',
             care_instructions='Water sparingly every 2 weeks. Full sun to bright light. Well-draining soil.',
             price=12.99, stock_quantity=40, image_emoji='🌵', light_requirement='Direct Sun',
             size='Small (under 6")', difficulty_level='Beginner', category_id=cats[0].id, featured=True),
        dict(name='Fiddle Leaf Fig', scientific_name='Ficus lyrata',
             description='The designer\'s favorite. Large, dramatic violin-shaped leaves that command any room.',
             care_instructions='Needs consistent bright indirect light. Water when top inch is dry. Hates drafts.',
             price=65.99, stock_quantity=8, image_emoji='🎻', light_requirement='Bright Indirect',
             size='Extra Large (24+")', difficulty_level='Advanced', category_id=cats[1].id, featured=True),
        dict(name='Peace Lily', scientific_name='Spathiphyllum',
             description='Elegant white blooms and glossy foliage. One of the best air-purifying plants.',
             care_instructions='Keep soil moist. Low to medium light. Droops when thirsty — easy signal to water.',
             price=29.99, stock_quantity=20, image_emoji='🤍', light_requirement='Low Light',
             size='Medium (6-12")', difficulty_level='Beginner', category_id=cats[2].id, featured=True),
        dict(name='String of Pearls', scientific_name='Senecio rowleyanus',
             description='Cascading strings of perfect little spheres. Magical in a hanging planter.',
             care_instructions='Bright indirect light. Water sparingly — drought tolerant. Well-draining soil.',
             price=18.99, stock_quantity=12, image_emoji='📿', light_requirement='Bright Indirect',
             size='Small (under 6")', difficulty_level='Intermediate', category_id=cats[0].id, featured=True),
        dict(name='Pothos', scientific_name='Epipremnum aureum',
             description='The ultimate beginner plant. Trails beautifully and thrives on neglect.',
             care_instructions='Water every 1-2 weeks. Tolerates low light but grows faster in bright indirect.',
             price=14.99, stock_quantity=35, image_emoji='🍃', light_requirement='Low Light',
             size='Small (under 6")', difficulty_level='Beginner', category_id=cats[1].id),
        dict(name='Boston Fern', scientific_name='Nephrolepis exaltata',
             description='Lush, feathery fronds that bring a jungle feel to any space.',
             care_instructions='Keep soil consistently moist. High humidity. Indirect light.',
             price=22.99, stock_quantity=18, image_emoji='🌿', light_requirement='Medium Light',
             size='Medium (6-12")', difficulty_level='Intermediate', category_id=cats[4].id),
        dict(name='Aloe Vera', scientific_name='Aloe barbadensis',
             description='Beautiful, architectural, and medicinally useful. A must-have succulent.',
             care_instructions='Bright indirect to direct sun. Water every 3 weeks. Well-draining soil.',
             price=16.99, stock_quantity=30, image_emoji='🌵', light_requirement='Bright Indirect',
             size='Medium (6-12")', difficulty_level='Beginner', category_id=cats[0].id),
        dict(name='Bird of Paradise', scientific_name='Strelitzia reginae',
             description='Bold, tropical statement plant with enormous paddle-shaped leaves.',
             care_instructions='Full to bright indirect sun. Water weekly in summer, less in winter.',
             price=89.99, stock_quantity=5, image_emoji='🦜', light_requirement='Direct Sun',
             size='Extra Large (24+")', difficulty_level='Advanced', category_id=cats[2].id),
        dict(name='Air Plant Tillandsia', scientific_name='Tillandsia ionantha',
             description='No soil needed! These fascinating plants absorb water and nutrients through their leaves.',
             care_instructions='Mist 2-3x weekly or soak for 30 min weekly. Bright indirect light.',
             price=8.99, stock_quantity=50, image_emoji='🌬️', light_requirement='Bright Indirect',
             size='Small (under 6")', difficulty_level='Beginner', category_id=cats[3].id),
        dict(name='Majesty Palm', scientific_name='Ravenea rivularis',
             description='Graceful palm fronds bring tropical vibes to large interior spaces.',
             care_instructions='Bright indirect light. Keep soil moist. High humidity preferred.',
             price=55.99, stock_quantity=7, image_emoji='🌴', light_requirement='Bright Indirect',
             size='Extra Large (24+")', difficulty_level='Intermediate', category_id=cats[5].id),
    ]

    for p in plants_data:
        db.session.add(Plant(**p))

    admin = User(username='admin', email='admin@verdant.com',
                 password_hash=generate_password_hash('admin123'), is_admin=True)
    db.session.add(admin)
    db.session.commit()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_data()
    app.run(debug=True)
