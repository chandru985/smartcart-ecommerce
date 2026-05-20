from flask import Flask, render_template, request, redirect, session
from flask_mysqldb import MySQL
import razorpay
client = razorpay.Client(auth=("rzp_test_SrGnHK93424XAs", "6dHrVo4DwpoGwoNxdZxpUtFy"))

app = Flask(__name__)

app.secret_key = 'smartcartsecret'

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root123'
app.config['MYSQL_DB'] = 'smartcart'

mysql = MySQL(app)

# =========================
# HOME PAGE
# =========================

@app.route('/')
def home():

    if 'user' in session:

        cur = mysql.connection.cursor()

        cur.execute("SELECT * FROM products")

        products = cur.fetchall()

        return render_template(
            'index.html',
            products=products
        )

    return redirect('/login')

# ----------Search products----------
# Search Products
@app.route('/search')
def search():

    query = request.args.get('query')

    cur = mysql.connection.cursor()

    sql = "SELECT * FROM products WHERE name LIKE %s"

    cur.execute(sql, ('%' + query + '%',))

    products = cur.fetchall()

    return render_template(
        'index.html',
        products=products
    )
#---------------------------------------------

# =========================
# PRODUCT DETAILS
# =========================

@app.route('/product/<int:id>')
def product_details(id):

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM products WHERE id=%s",
        (id,)
    )

    product = cur.fetchone()

    return render_template(
        'product_details.html',
        product=product
    )


# =========================
# ADD TO CART
# =========================

@app.route('/add_to_cart/<int:id>')
def add_to_cart(id):

    cur = mysql.connection.cursor()

    # Get product
    cur.execute(
        "SELECT * FROM products WHERE id=%s",
        (id,)
    )

    product = cur.fetchone()

    # Insert into cart
    cur.execute(
        "INSERT INTO cart(product_id, product_name, price, quantity) VALUES(%s,%s,%s,%s)",
        (product[0], product[1], product[2], 1)
    )

    mysql.connection.commit()

    return redirect('/cart')


# =========================
# CART PAGE
# =========================

@app.route('/cart')
def cart():

    cur = mysql.connection.cursor()

    cur.execute("SELECT * FROM cart")

    cart_items = cur.fetchall()

    return render_template(
        'cart.html',
        cart_items=cart_items
    )


# =========================
# INCREASE QUANTITY
# =========================

@app.route('/increase/<int:id>')
def increase(id):

    cur = mysql.connection.cursor()

    cur.execute(
        "UPDATE cart SET quantity = quantity + 1 WHERE id=%s",
        (id,)
    )

    mysql.connection.commit()

    return redirect('/cart')


# =========================
# DECREASE QUANTITY
# =========================

@app.route('/decrease/<int:id>')
def decrease(id):

    cur = mysql.connection.cursor()

    cur.execute(
        "UPDATE cart SET quantity = quantity - 1 WHERE id=%s AND quantity > 1",
        (id,)
    )

    mysql.connection.commit()

    return redirect('/cart')


# =========================
# REMOVE CART ITEM
# =========================

@app.route('/remove/<int:id>')
def remove(id):

    cur = mysql.connection.cursor()

    cur.execute(
        "DELETE FROM cart WHERE id=%s",
        (id,)
    )

    mysql.connection.commit()

    return redirect('/cart')


# =========================
# CHECKOUT PAGE
# =========================

@app.route('/checkout')
def checkout():

    cur = mysql.connection.cursor()

    cur.execute("SELECT * FROM cart")

    cart_items = cur.fetchall()

    total = 0

    for item in cart_items:
        total += item[3] * item[4]

    return render_template(
        'checkout.html',
        cart_items=cart_items,
        total=total
    )


# =========================
# PLACE ORDER
# =========================

@app.route('/place_order')
def place_order():

    cur = mysql.connection.cursor()

    # Get cart items
    cur.execute("SELECT * FROM cart")

    cart_items = cur.fetchall()

    # Save into orders table
    for item in cart_items:

        total = item[3] * item[4]

        cur.execute(
            "INSERT INTO orders(product_name,price,quantity,total_price) VALUES(%s,%s,%s,%s)",
            (item[2], item[3], item[4], total)
        )

    # Clear cart
    cur.execute("DELETE FROM cart")

    mysql.connection.commit()

    return "Order Placed Successfully"


# =========================
# ADMIN DASHBOARD
# =========================

@app.route('/admin')
def admin():

    cur = mysql.connection.cursor()

    # Total Users
    cur.execute("SELECT COUNT(*) FROM users")
    users = cur.fetchone()[0]

    # Total Products
    cur.execute("SELECT COUNT(*) FROM products")
    products = cur.fetchone()[0]

    # Total Orders
    cur.execute("SELECT COUNT(*) FROM orders")
    orders = cur.fetchone()[0]

    return render_template(
        'admin.html',
        users=users,
        products=products,
        orders=orders
    )


# =========================
# ORDER HISTORY
# =========================

@app.route('/orders')
def orders():

    cur = mysql.connection.cursor()

    cur.execute("SELECT * FROM orders")

    all_orders = cur.fetchall()

    return render_template(
        'orders.html',
        all_orders=all_orders
    )


# =========================
# REGISTER PAGE
# =========================

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        cur = mysql.connection.cursor()

        cur.execute(
            "INSERT INTO users(name,email,password) VALUES(%s,%s,%s)",
            (name, email, password)
        )

        mysql.connection.commit()

        cur.close()

        return redirect('/login')

    return render_template('register.html')


# =========================
# LOGIN PAGE
# =========================

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        cur = mysql.connection.cursor()

        cur.execute(
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email, password)
        )

        user = cur.fetchone()

        if user:

            session['user'] = user[1]

            return redirect('/')

        else:

            return "Invalid Email or Password"

    return render_template('login.html')

# ----------------USER PROFILE----------------
# User Profile
@app.route('/profile')
def profile():

    if 'user' in session:

        return render_template(
            'profile.html',
            username=session['user']
        )

    return redirect('/login')

# ------------------------------------------------------------


# =========================
# LOGOUT
# =========================

@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect('/login')


# =========================
# RUN APP
# =========================

if __name__ == '__main__':
    app.run(debug=True)