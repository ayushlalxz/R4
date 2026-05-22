import sys
import os

# Ensure sibling packages are importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, jsonify
)
import hashlib
from database.db import get_db, init_db

try:
    import razorpay as razorpay_lib
except ImportError:
    razorpay_lib = None
    print("\n[WARNING] Razorpay package not found.")
    print("  Run:  pip install razorpay\n")

app = Flask(
    __name__,
    template_folder=os.path.join(os.path.dirname(os.path.dirname(__file__)), 'templates'),
    static_folder=os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static')
)
app.secret_key = 'naturals_secret_key_2024'

# ─────────────────────────────────────────────────────────────────────────────
# RAZORPAY API KEYS — replace the placeholders below with your real test keys.
#
# How to get your keys:
#   1. Go to https://dashboard.razorpay.com
#   2. Settings → API Keys → Generate Test Key
#   3. Copy the Key ID and Key Secret and paste them below.
#
RAZORPAY_KEY_ID     = 'rzp_test_yourkeyhere'   # ← paste your Key ID here
RAZORPAY_KEY_SECRET = 'your_key_secret_here'   # ← paste your Key Secret here
# ─────────────────────────────────────────────────────────────────────────────

razorpay_client = razorpay_lib.Client(
    auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET)
) if razorpay_lib else None


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# ─── Home ────────────────────────────────────────────────────────────────────

@app.route('/')
def home():
    db = get_db()
    featured = db.execute(
        "SELECT * FROM products LIMIT 6"
    ).fetchall()
    oils  = db.execute("SELECT * FROM products WHERE category='oils'  LIMIT 3").fetchall()
    sattu = db.execute("SELECT * FROM products WHERE category='sattu' LIMIT 3").fetchall()
    atta  = db.execute("SELECT * FROM products WHERE category='atta'  LIMIT 3").fetchall()
    db.close()
    return render_template('index.html',
                           featured=featured, oils=oils,
                           sattu=sattu, atta=atta)


# ─── Products ────────────────────────────────────────────────────────────────

@app.route('/products')
def products():
    category = request.args.get('category', 'all')
    search   = request.args.get('q', '').strip()
    db = get_db()

    query  = "SELECT * FROM products WHERE 1=1"
    params = []

    if category != 'all':
        query += " AND category = ?"
        params.append(category)
    if search:
        query += " AND (name LIKE ? OR description LIKE ?)"
        params.extend([f'%{search}%', f'%{search}%'])

    items = db.execute(query, params).fetchall()
    db.close()
    return render_template('products.html',
                           products=items, category=category, search=search)


@app.route('/product/<int:product_id>')
def product_detail(product_id):
    db = get_db()
    product = db.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    related = db.execute(
        "SELECT * FROM products WHERE category = ? AND id != ? LIMIT 3",
        (product['category'], product_id)
    ).fetchall()
    db.close()
    if not product:
        flash('Product not found.', 'error')
        return redirect(url_for('products'))
    return render_template('product_detail.html', product=product, related=related)


# ─── API: products JSON ───────────────────────────────────────────────────────

@app.route('/api/products')
def api_products():
    category = request.args.get('category', 'all')
    db = get_db()
    if category == 'all':
        rows = db.execute("SELECT * FROM products").fetchall()
    else:
        rows = db.execute("SELECT * FROM products WHERE category = ?", (category,)).fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


# ─── Cart ─────────────────────────────────────────────────────────────────────

@app.route('/cart')
def cart():
    if 'user_id' not in session:
        flash('Please log in to view your cart.', 'info')
        return redirect(url_for('login'))
    db = get_db()
    items = db.execute(
        """SELECT c.id as cart_id, c.quantity, p.*
           FROM cart c
           JOIN products p ON c.product_id = p.id
           WHERE c.user_id = ?""",
        (session['user_id'],)
    ).fetchall()
    total = sum(item['price'] * item['quantity'] for item in items)
    db.close()
    return render_template('cart.html', items=items, total=total)


@app.route('/add-to-cart', methods=['POST'])
def add_to_cart():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please log in first.', 'redirect': url_for('login')}), 401

    data       = request.get_json()
    product_id = data.get('product_id')
    quantity   = int(data.get('quantity', 1))

    db = get_db()
    existing = db.execute(
        "SELECT * FROM cart WHERE user_id = ? AND product_id = ?",
        (session['user_id'], product_id)
    ).fetchone()

    if existing:
        db.execute(
            "UPDATE cart SET quantity = quantity + ? WHERE user_id = ? AND product_id = ?",
            (quantity, session['user_id'], product_id)
        )
    else:
        db.execute(
            "INSERT INTO cart (user_id, product_id, quantity) VALUES (?, ?, ?)",
            (session['user_id'], product_id, quantity)
        )
    db.commit()

    count = db.execute(
        "SELECT SUM(quantity) as cnt FROM cart WHERE user_id = ?",
        (session['user_id'],)
    ).fetchone()['cnt'] or 0
    db.close()
    return jsonify({'success': True, 'message': 'Added to cart!', 'cart_count': count})


@app.route('/update-cart', methods=['POST'])
def update_cart():
    if 'user_id' not in session:
        return jsonify({'success': False}), 401
    data     = request.get_json()
    cart_id  = data.get('cart_id')
    quantity = int(data.get('quantity', 1))
    db = get_db()
    if quantity <= 0:
        db.execute("DELETE FROM cart WHERE id = ? AND user_id = ?",
                   (cart_id, session['user_id']))
    else:
        db.execute("UPDATE cart SET quantity = ? WHERE id = ? AND user_id = ?",
                   (quantity, cart_id, session['user_id']))
    db.commit()

    items = db.execute(
        """SELECT c.quantity, p.price
           FROM cart c JOIN products p ON c.product_id = p.id
           WHERE c.user_id = ?""", (session['user_id'],)
    ).fetchall()
    total = sum(i['price'] * i['quantity'] for i in items)
    count = sum(i['quantity'] for i in items)
    db.close()
    return jsonify({'success': True, 'total': total, 'cart_count': count})


@app.route('/remove-from-cart', methods=['POST'])
def remove_from_cart():
    if 'user_id' not in session:
        return jsonify({'success': False}), 401
    data    = request.get_json()
    cart_id = data.get('cart_id')
    db = get_db()
    db.execute("DELETE FROM cart WHERE id = ? AND user_id = ?",
               (cart_id, session['user_id']))
    db.commit()
    items = db.execute(
        """SELECT c.quantity, p.price
           FROM cart c JOIN products p ON c.product_id = p.id
           WHERE c.user_id = ?""", (session['user_id'],)
    ).fetchall()
    total = sum(i['price'] * i['quantity'] for i in items)
    count = sum(i['quantity'] for i in items)
    db.close()
    return jsonify({'success': True, 'total': total, 'cart_count': count})


# ─── Auth ─────────────────────────────────────────────────────────────────────

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('home'))
    if request.method == 'POST':
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE email = ? AND password = ?",
            (email, hash_password(password))
        ).fetchone()
        db.close()
        if user:
            session['user_id']  = user['id']
            session['username'] = user['username']
            flash(f"Welcome back, {user['username']}!", 'success')
            return redirect(url_for('home'))
        flash('Invalid email or password.', 'error')
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('home'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')

        if password != confirm:
            flash('Passwords do not match.', 'error')
            return render_template('register.html')

        db = get_db()
        existing = db.execute(
            "SELECT id FROM users WHERE email = ? OR username = ?",
            (email, username)
        ).fetchone()
        if existing:
            flash('Email or username already registered.', 'error')
            db.close()
            return render_template('register.html')

        db.execute(
            "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
            (username, email, hash_password(password))
        )
        db.commit()
        db.close()
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))


# ─── Cart count helper (context processor) ───────────────────────────────────

@app.context_processor
def inject_cart_count():
    count = 0
    if 'user_id' in session:
        db = get_db()
        row = db.execute(
            "SELECT SUM(quantity) as cnt FROM cart WHERE user_id = ?",
            (session['user_id'],)
        ).fetchone()
        count = row['cnt'] or 0
        db.close()
    return {'cart_count': count}


# ─── Account ──────────────────────────────────────────────────────────────────

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to continue.', 'info')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


@app.route('/account')
@login_required
def account_dashboard():
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],)).fetchone()
    orders = db.execute(
        "SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC LIMIT 3",
        (session['user_id'],)
    ).fetchall()
    order_list = []
    for o in orders:
        items = db.execute(
            "SELECT * FROM order_items WHERE order_id = ?", (o['id'],)
        ).fetchall()
        order_list.append({'order': o, 'items': items, 'count': len(items)})
    default_addr = db.execute(
        "SELECT * FROM addresses WHERE user_id = ? AND is_default = 1",
        (session['user_id'],)
    ).fetchone()
    addr_count = db.execute(
        "SELECT COUNT(*) as cnt FROM addresses WHERE user_id = ?",
        (session['user_id'],)
    ).fetchone()['cnt']
    order_count = db.execute(
        "SELECT COUNT(*) as cnt FROM orders WHERE user_id = ?",
        (session['user_id'],)
    ).fetchone()['cnt']
    db.close()
    return render_template('account/dashboard.html',
                           user=user, orders=order_list,
                           default_addr=default_addr,
                           addr_count=addr_count, order_count=order_count)


@app.route('/account/orders')
@login_required
def account_orders():
    db = get_db()
    orders = db.execute(
        "SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC",
        (session['user_id'],)
    ).fetchall()
    order_list = []
    for o in orders:
        count = db.execute(
            "SELECT COUNT(*) as cnt FROM order_items WHERE order_id = ?", (o['id'],)
        ).fetchone()['cnt']
        order_list.append({'order': o, 'count': count})
    db.close()
    return render_template('account/orders.html', orders=order_list)


@app.route('/account/orders/<int:order_id>')
@login_required
def account_order_detail(order_id):
    db = get_db()
    order = db.execute(
        "SELECT * FROM orders WHERE id = ? AND user_id = ?",
        (order_id, session['user_id'])
    ).fetchone()
    if not order:
        flash('Order not found.', 'error')
        db.close()
        return redirect(url_for('account_orders'))
    items = db.execute(
        "SELECT * FROM order_items WHERE order_id = ?", (order_id,)
    ).fetchall()
    address = None
    if order['address_id']:
        address = db.execute(
            "SELECT * FROM addresses WHERE id = ?", (order['address_id'],)
        ).fetchone()
    db.close()
    statuses = ['pending', 'confirmed', 'processing', 'shipped', 'delivered']
    return render_template('account/order_detail.html',
                           order=order, items=items,
                           address=address, statuses=statuses)


@app.route('/account/addresses')
@login_required
def account_addresses():
    db = get_db()
    addresses = db.execute(
        "SELECT * FROM addresses WHERE user_id = ? ORDER BY is_default DESC, created_at DESC",
        (session['user_id'],)
    ).fetchall()
    db.close()
    indian_states = [
        'Andhra Pradesh','Arunachal Pradesh','Assam','Bihar','Chhattisgarh',
        'Goa','Gujarat','Haryana','Himachal Pradesh','Jharkhand','Karnataka',
        'Kerala','Madhya Pradesh','Maharashtra','Manipur','Meghalaya','Mizoram',
        'Nagaland','Odisha','Punjab','Rajasthan','Sikkim','Tamil Nadu','Telangana',
        'Tripura','Uttar Pradesh','Uttarakhand','West Bengal',
        'Andaman and Nicobar Islands','Chandigarh','Dadra and Nagar Haveli and Daman and Diu',
        'Delhi','Jammu and Kashmir','Ladakh','Lakshadweep','Puducherry'
    ]
    return render_template('account/addresses.html',
                           addresses=addresses, indian_states=indian_states,
                           addr_count=len(addresses))


@app.route('/account/addresses/add', methods=['POST'])
@login_required
def add_address():
    db = get_db()
    count = db.execute(
        "SELECT COUNT(*) as cnt FROM addresses WHERE user_id = ?",
        (session['user_id'],)
    ).fetchone()['cnt']
    if count >= 5:
        flash('You can save a maximum of 5 addresses.', 'error')
        db.close()
        return redirect(url_for('account_addresses'))
    is_default = 1 if count == 0 else 0
    db.execute(
        """INSERT INTO addresses (user_id, full_name, phone, address_line1, address_line2,
           city, state, pincode, is_default)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (session['user_id'],
         request.form.get('full_name', '').strip(),
         request.form.get('phone', '').strip(),
         request.form.get('address_line1', '').strip(),
         request.form.get('address_line2', '').strip(),
         request.form.get('city', '').strip(),
         request.form.get('state', '').strip(),
         request.form.get('pincode', '').strip(),
         is_default)
    )
    db.commit()
    db.close()
    flash('Address saved successfully.', 'success')
    return redirect(url_for('account_addresses'))


@app.route('/account/addresses/delete', methods=['POST'])
@login_required
def delete_address():
    addr_id = request.form.get('address_id')
    db = get_db()
    addr = db.execute(
        "SELECT * FROM addresses WHERE id = ? AND user_id = ?",
        (addr_id, session['user_id'])
    ).fetchone()
    if addr:
        db.execute("DELETE FROM addresses WHERE id = ?", (addr_id,))
        if addr['is_default']:
            next_addr = db.execute(
                "SELECT id FROM addresses WHERE user_id = ? ORDER BY created_at DESC LIMIT 1",
                (session['user_id'],)
            ).fetchone()
            if next_addr:
                db.execute("UPDATE addresses SET is_default = 1 WHERE id = ?", (next_addr['id'],))
        db.commit()
        flash('Address removed.', 'success')
    db.close()
    return redirect(url_for('account_addresses'))


@app.route('/account/addresses/default', methods=['POST'])
@login_required
def set_default_address():
    addr_id = request.form.get('address_id')
    db = get_db()
    db.execute("UPDATE addresses SET is_default = 0 WHERE user_id = ?", (session['user_id'],))
    db.execute(
        "UPDATE addresses SET is_default = 1 WHERE id = ? AND user_id = ?",
        (addr_id, session['user_id'])
    )
    db.commit()
    db.close()
    flash('Default address updated.', 'success')
    return redirect(url_for('account_addresses'))


@app.route('/account/profile', methods=['GET', 'POST'])
@login_required
def account_profile():
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],)).fetchone()
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'update_profile':
            username = request.form.get('username', '').strip()
            email = request.form.get('email', '').strip()
            conflict = db.execute(
                "SELECT id FROM users WHERE (email = ? OR username = ?) AND id != ?",
                (email, username, session['user_id'])
            ).fetchone()
            if conflict:
                flash('Email or username already in use.', 'error')
            else:
                db.execute(
                    "UPDATE users SET username = ?, email = ? WHERE id = ?",
                    (username, email, session['user_id'])
                )
                db.commit()
                session['username'] = username
                flash('Profile updated.', 'success')
                user = db.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],)).fetchone()
    db.close()
    return render_template('account/profile.html', user=user)


@app.route('/account/change-password', methods=['POST'])
@login_required
def change_password():
    current = request.form.get('current_password', '')
    new_pw  = request.form.get('new_password', '')
    confirm = request.form.get('confirm_password', '')
    db = get_db()
    user = db.execute(
        "SELECT * FROM users WHERE id = ? AND password = ?",
        (session['user_id'], hash_password(current))
    ).fetchone()
    if not user:
        flash('Current password is incorrect.', 'error')
    elif new_pw != confirm:
        flash('New passwords do not match.', 'error')
    elif len(new_pw) < 6:
        flash('New password must be at least 6 characters.', 'error')
    else:
        db.execute(
            "UPDATE users SET password = ? WHERE id = ?",
            (hash_password(new_pw), session['user_id'])
        )
        db.commit()
        flash('Password changed successfully.', 'success')
    db.close()
    return redirect(url_for('account_profile'))


# ─── Checkout & Orders ────────────────────────────────────────────────────────

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    db = get_db()
    cart_items = db.execute(
        """SELECT c.id as cart_id, c.quantity, p.*
           FROM cart c JOIN products p ON c.product_id = p.id
           WHERE c.user_id = ?""",
        (session['user_id'],)
    ).fetchall()
    if not cart_items:
        flash('Your cart is empty.', 'info')
        db.close()
        return redirect(url_for('cart'))
    total = sum(i['price'] * i['quantity'] for i in cart_items)
    delivery = 0 if total >= 499 else 49
    addresses = db.execute(
        "SELECT * FROM addresses WHERE user_id = ? ORDER BY is_default DESC",
        (session['user_id'],)
    ).fetchall()
    db.close()
    return render_template('checkout.html',
                           cart_items=cart_items, total=total,
                           delivery=delivery, grand_total=total + delivery,
                           addresses=addresses)


@app.route('/place-order', methods=['POST'])
@login_required
def place_order():
    address_id = request.form.get('address_id')
    payment_method = request.form.get('payment_method', 'cod')
    if not address_id:
        flash('Please select a delivery address.', 'error')
        return redirect(url_for('checkout'))
    db = get_db()
    cart_items = db.execute(
        """SELECT c.id as cart_id, c.quantity, p.*
           FROM cart c JOIN products p ON c.product_id = p.id
           WHERE c.user_id = ?""",
        (session['user_id'],)
    ).fetchall()
    if not cart_items:
        flash('Your cart is empty.', 'info')
        db.close()
        return redirect(url_for('cart'))
    addr = db.execute(
        "SELECT * FROM addresses WHERE id = ? AND user_id = ?",
        (address_id, session['user_id'])
    ).fetchone()
    if not addr:
        flash('Invalid address selected.', 'error')
        db.close()
        return redirect(url_for('checkout'))
    total = sum(i['price'] * i['quantity'] for i in cart_items)
    delivery = 0 if total >= 499 else 49
    cur = db.execute(
        """INSERT INTO orders (user_id, address_id, total_amount, delivery_charge,
           status, payment_method) VALUES (?, ?, ?, ?, 'confirmed', ?)""",
        (session['user_id'], address_id, total, delivery, payment_method)
    )
    order_id = cur.lastrowid
    for item in cart_items:
        db.execute(
            """INSERT INTO order_items (order_id, product_id, product_name, product_price,
               product_image, quantity, subtotal)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (order_id, item['id'], item['name'], item['price'],
             item['image'], item['quantity'], item['price'] * item['quantity'])
        )
    db.execute("DELETE FROM cart WHERE user_id = ?", (session['user_id'],))
    db.commit()
    db.close()
    flash('Order placed successfully! Thank you for shopping with R4.', 'success')
    return redirect(url_for('account_order_detail', order_id=order_id))


# ─── Razorpay Payment Routes ──────────────────────────────────────────────────

@app.route('/create-razorpay-order', methods=['POST'])
@login_required
def create_razorpay_order():
    if not razorpay_client:
        return jsonify({
            'success': False,
            'error': 'Razorpay not configured. Run: pip install razorpay'
        }), 503
    db = get_db()
    cart_items = db.execute(
        """SELECT c.quantity, p.price FROM cart c
           JOIN products p ON c.product_id = p.id
           WHERE c.user_id = ?""",
        (session['user_id'],)
    ).fetchall()
    db.close()
    if not cart_items:
        return jsonify({'success': False, 'error': 'Cart is empty.'}), 400
    total    = sum(i['price'] * i['quantity'] for i in cart_items)
    delivery = 0 if total >= 499 else 49
    amount_paise = int((total + delivery) * 100)
    try:
        rzp_order = razorpay_client.order.create({
            'amount':          amount_paise,
            'currency':        'INR',
            'payment_capture': 1
        })
        return jsonify({
            'success':           True,
            'razorpay_order_id': rzp_order['id'],
            'amount':            amount_paise,
            'currency':          'INR',
            'key_id':            RAZORPAY_KEY_ID
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/verify-razorpay-payment', methods=['POST'])
@login_required
def verify_razorpay_payment():
    if not razorpay_client:
        return jsonify({'success': False, 'error': 'Razorpay not available.'}), 503
    data                = request.get_json()
    razorpay_payment_id = data.get('razorpay_payment_id', '')
    razorpay_order_id   = data.get('razorpay_order_id', '')
    razorpay_signature  = data.get('razorpay_signature', '')
    address_id          = data.get('address_id')
    try:
        razorpay_client.utility.verify_payment_signature({
            'razorpay_order_id':   razorpay_order_id,
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_signature':  razorpay_signature
        })
    except Exception:
        return jsonify({
            'success': False,
            'error':   'Payment signature verification failed. Please contact support.'
        }), 400
    db = get_db()
    cart_items = db.execute(
        """SELECT c.id as cart_id, c.quantity, p.*
           FROM cart c JOIN products p ON c.product_id = p.id
           WHERE c.user_id = ?""",
        (session['user_id'],)
    ).fetchall()
    if not cart_items:
        db.close()
        return jsonify({'success': False, 'error': 'Cart is empty.'}), 400
    addr = db.execute(
        "SELECT * FROM addresses WHERE id = ? AND user_id = ?",
        (address_id, session['user_id'])
    ).fetchone()
    if not addr:
        db.close()
        return jsonify({'success': False, 'error': 'Invalid delivery address.'}), 400
    total    = sum(i['price'] * i['quantity'] for i in cart_items)
    delivery = 0 if total >= 499 else 49
    cur = db.execute(
        """INSERT INTO orders (user_id, address_id, total_amount, delivery_charge,
           status, payment_method) VALUES (?, ?, ?, ?, 'confirmed', 'upi')""",
        (session['user_id'], address_id, total, delivery)
    )
    order_id = cur.lastrowid
    for item in cart_items:
        db.execute(
            """INSERT INTO order_items (order_id, product_id, product_name, product_price,
               product_image, quantity, subtotal)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (order_id, item['id'], item['name'], item['price'],
             item['image'], item['quantity'], item['price'] * item['quantity'])
        )
    db.execute("DELETE FROM cart WHERE user_id = ?", (session['user_id'],))
    db.commit()
    db.close()
    flash('Order placed successfully! Payment received via UPI. Thank you for shopping with R4.', 'success')
    return jsonify({
        'success':  True,
        'redirect': url_for('account_order_detail', order_id=order_id)
    })


@app.route('/account/orders/<int:order_id>/cancel', methods=['POST'])
@login_required
def cancel_order(order_id):
    db = get_db()
    order = db.execute(
        "SELECT * FROM orders WHERE id = ? AND user_id = ?",
        (order_id, session['user_id'])
    ).fetchone()
    if not order:
        flash('Order not found.', 'error')
        db.close()
        return redirect(url_for('account_orders'))
    non_cancellable = ('processing', 'shipped', 'delivered', 'cancelled')
    if order['status'] in non_cancellable:
        flash(f'This order cannot be cancelled — it is already {order["status"]}.', 'error')
        db.close()
        return redirect(url_for('account_order_detail', order_id=order_id))
    db.execute(
        "UPDATE orders SET status = 'cancelled' WHERE id = ?", (order_id,)
    )
    db.commit()
    db.close()
    flash('Order cancelled successfully.', 'success')
    return redirect(url_for('account_order_detail', order_id=order_id))


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
