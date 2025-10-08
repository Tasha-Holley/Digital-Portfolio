import functools
import get
import key
from flask import Flask, render_template, request, redirect, url_for, jsonify, session
import sqlite3
import os
import json
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this in production

def login_required(f):
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Settings file path
SETTINGS_FILE = 'settings.json'

# Default settings
DEFAULT_SETTINGS = {
    'auto_delete_expired': False
}

# Load settings
def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, 'r') as f:
                return json.load(f)
        except:
            return DEFAULT_SETTINGS
    return DEFAULT_SETTINGS

# Save settings
def save_settings_to_file(settings):
    with open(SETTINGS_FILE, 'w') as f:
        json.dump(settings, f)

# Check and delete expired products
def check_and_delete_expired():
    settings = load_settings()
    if not settings.get('auto_delete_expired', False):
        return

    conn = sqlite3.connect("barcodes.db")
    cursor = conn.cursor()
    cursor.execute("SELECT barcode, more_details FROM barcodes")
    products = cursor.fetchall()

    for product in products:
        barcode, more_details = product

        # Check if this product has expiration info
        if more_details and "Days remaining:" in more_details:
            try:
                days_remaining = int(more_details.split("Days remaining: ")[1].rstrip(")"))
                # If expired more than 7 days, delete it
                if days_remaining < -7:
                    print(f"Auto-deleting expired product: {barcode}")
                    cursor.execute("DELETE FROM barcodes WHERE barcode = ?", (barcode,))

                    # Delete the associated image if it exists
                    image_path = os.path.join('static/images', f"{barcode}.jpg")
                    if os.path.exists(image_path):
                        os.remove(image_path)
            except:
                pass

    conn.commit()
    conn.close()


@app.route('/get_settings')
def get_settings():
    return jsonify(load_settings())

@app.route('/save_settings', methods=['POST'])
def save_settings():
    settings = request.json
    current_settings = load_settings()
    current_settings.update(settings)
    save_settings_to_file(current_settings)
    return jsonify({"success": True})

@app.route('/search')
def search():
    query = request.args.get('q', '').lower()
    if not query:
        return render_template('search.html', products=[])

    barcodes = get.get_all_barcodes()
    matching_products = []

    for barcode in barcodes:
        if query in barcode[1].lower():
            category = get.get_product_category(barcode[1])
            matching_products.append({
                'barcode': barcode[0],
                'name': barcode[1],
                'category': category
            })

    return render_template('search.html', products=matching_products, query=query)

@app.route('/search_suggestions')
def search_suggestions():
    query = request.args.get('q', '').lower()
    if not query:
        return jsonify([])

    barcodes = get.get_all_barcodes()
    suggestions = []

    for barcode in barcodes:
        if query in barcode[1].lower():
            category = get.get_product_category(barcode[1])
            suggestions.append({
                'barcode': barcode[0],
                'name': barcode[1],
                'category': category
            })

    return jsonify(suggestions)

@app.route('/add_custom_product', methods=['POST'])
def add_custom_product():
    product_name = request.form.get('productName')
    category = request.form.get('category', 'Leftover')
    storage_date = request.form.get('storageDate')

    if not product_name or not storage_date:
        return "Product name and storage date are required", 400

    # Generate a unique barcode for custom products
    import time
    custom_barcode = f"CUSTOM_{int(time.time())}"

    conn = sqlite3.connect("barcodes.db")
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO barcodes (barcode, product_name, description, category, more_details)
        VALUES (?, ?, ?, ?, ?)
    ''', (custom_barcode, product_name, "Custom product", category, f"Custom expiration date: {storage_date}"))

    conn.commit()
    conn.close()

    return redirect(url_for('index'))

@app.route('/')
@app.route('/home')
@login_required
def index():
    # Check for expired products to auto-delete
    check_and_delete_expired()

    sort_by = request.args.get('sort', 'category')
    barcodes = get.get_all_barcodes()

    if not barcodes:
        return render_template('home.html', categories={})

    if sort_by == 'expiration_asc':
        barcodes.sort(key=lambda x: get_expiration_date(x[1]) or datetime.max)
        return render_template('home.html', sorted_products=barcodes, sort_by=sort_by, generate_card=get.generate_card)
    elif sort_by == 'expiration_desc':
        barcodes.sort(key=lambda x: get_expiration_date(x[1]) or datetime.min, reverse=True)
        return render_template('home.html', sorted_products=barcodes, sort_by=sort_by, generate_card=get.generate_card)
    elif sort_by == 'alphabetical':
        barcodes.sort(key=lambda x: x[1].lower())
        return render_template('home.html', sorted_products=barcodes, sort_by=sort_by, generate_card=get.generate_card)

    # Organize cards by category if not sorting
    categories = {}
    for barcode_row in barcodes:
        product_name = barcode_row[1]
        category = get.get_product_category(product_name)
        if category not in categories:
            categories[category] = []
        card_html = get.generate_card(barcode_row)
        categories[category].append(card_html)

    # Group cards in each category into rows of 3
    categorized_rows = {}
    for category, cards in categories.items():
        category_rows = []
        for i in range(0, len(cards), 3):
            row = cards[i:i + 3]
            category_rows.append(row)
        categorized_rows[category] = category_rows

    return render_template('home.html', categories=categorized_rows, username=session['username'])

@app.route('/category/<category>')
@login_required
def category_page(category):
    barcodes = get.get_all_barcodes()
    category_cards = []

    for barcode_row in barcodes:
        product_name = barcode_row[1]
        if get.get_product_category(product_name) == category:
            card_html = get.generate_card(barcode_row)
            category_cards.append(card_html)

    # Group cards into rows of 3
    card_rows = []
    for i in range(0, len(category_cards), 3):
        row = category_cards[i:i + 3]
        card_rows.append(row)

    return render_template('category.html', category=category, card_rows=card_rows, username=session['username'])


@app.route('/scan', methods=['POST', 'GET'])
@login_required
def scan():
    barcode = request.form.get('barcode')  # Get input
    confirm_duplicate = request.form.get('confirm_duplicate')

    if barcode:
        try:
            # Check if it's a duplicate
            conn = sqlite3.connect("barcodes.db")
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM barcodes WHERE barcode LIKE ?", (barcode + "%",))
            count = cursor.fetchone()[0]
            conn.close()

            settings = load_settings()
            auto_add = settings.get('auto_add_duplicates', False)

            if count > 0 and not auto_add and not confirm_duplicate:
                # If it's a duplicate and we don't auto-add, show confirmation
                return render_template('duplicate_confirm.html', 
                                    barcode=barcode, 
                                    product_name=get.get_product_name(barcode))
            else:
                # Add the barcode if it's not a duplicate, or auto-add is enabled,
                # or user confirmed the duplicate
                get.add_barcode(barcode, session.get('username'))
        except ValueError:
            pass
    return redirect(url_for('index'))

# Helper function to extract expiration date from details
def get_expiration_date(product_details):
    if not product_details:
        return None

    try:
        details = product_details
        if "Custom expiration date:" in details:
            date_str = details.split("Custom expiration date: ")[1].split(" (")[0]
            return datetime.strptime(date_str, '%Y-%m-%d')
        elif "Expires in" in details and "date:" in details:
            date_str = details.split("date: ")[1].split(")")[0]
            return datetime.strptime(date_str, '%Y-%m-%d')
    except Exception as e:
        print(f"Error parsing expiration date: {e}")

    return None


@app.route('/delete/<upc_code>')
@login_required
def delete_product(upc_code):
    # Delete from database
    conn = sqlite3.connect("barcodes.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM barcodes WHERE barcode = ?", (upc_code,))
    conn.commit()
    conn.close()

    # Delete the associated image if it exists
    image_path = os.path.join('static/images', f"{upc_code}.jpg")
    try:
        if os.path.exists(image_path):
            os.remove(image_path)
    except Exception as e:
        print(f"Error deleting image: {e}")

    return "", 204

@app.route('/delete_all')
@login_required
def delete_all_products():
    conn = sqlite3.connect("barcodes.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM barcodes")
    conn.commit()
    conn.close()
    return "", 204

@app.route('/delete_category/<category>')
@login_required
def delete_category_products(category):
    conn = sqlite3.connect("barcodes.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM barcodes WHERE category = ?", (category,))
    conn.commit()
    conn.close()
    return "", 204

@app.route('/delete_expired')
@login_required
def delete_expired_products():
    conn = sqlite3.connect("barcodes.db")
    cursor = conn.cursor()
    cursor.execute("SELECT barcode, more_details FROM barcodes")
    products = cursor.fetchall()

    for product in products:
        if "Days remaining:" in product[1]:
            days = int(product[1].split("Days remaining: ")[1].rstrip(")"))
            if days <= 0:
                cursor.execute("DELETE FROM barcodes WHERE barcode = ?", (product[0],))

    conn.commit()
    conn.close()
    return "", 204

@app.route('/productUPC/<upc_code>')
@login_required
def product_page(upc_code):
    from datetime import datetime, timedelta

    barcodes = get.get_all_barcodes()
    product_info = next((barcode for barcode in barcodes if barcode[0] == upc_code), None)
    if not product_info:
        return redirect('/')

    product_name = product_info[1]
    description = product_info[2]
    image_url = get.save_product_image(upc_code) or '/Images/default.jpg'
    notes = product_info[4] # Assuming notes is now in index 4
    more_details = product_info[5]

    # Get expiration info from key.py
    expiration_days = key.find_group(product_name)

    conn = sqlite3.connect("barcodes.db")
    cursor = conn.cursor()
    cursor.execute("SELECT more_details, storage_option FROM barcodes WHERE barcode = ?", (upc_code,))
    result = cursor.fetchone()
    custom_date_info = result[0] if result else None
    selected_storage_option = result[1] if result and len(result) > 1 else None
    conn.close()

    # Always prepare all storage options for the edit modal
    storage_options = []
    if isinstance(expiration_days, dict):
        for storage, days in expiration_days.items():
            exp_date = datetime.now() + timedelta(days=days)
            storage_options.append({
                'condition': storage,
                'days': days,
                'date': exp_date.strftime('%b %d, %Y')
            })

    # Handle custom date from more_details
    if custom_date_info and "Custom expiration date:" in custom_date_info:
        date_str = custom_date_info.split("Custom expiration date: ")[1].split(" (")[0]
        expiration_date = datetime.strptime(date_str, '%Y-%m-%d')
        time_until_expiration = expiration_date - datetime.now()
        expiration_date_str = expiration_date.strftime('%b %d, %Y')
        time_until_expiration_str = f"{time_until_expiration.days} days"

        return render_template('UPC.html',
                              product_name=product_name,
                              description=description,
                              image_url=image_url,
                              notes=notes,
                              more_details=more_details,
                              expiration_date=expiration_date_str,
                              time_until_expiration=time_until_expiration_str,
                              storage_options=storage_options,
                              storage_option=None,
                              upc_code=upc_code,
                              username=session['username'])

    # Handle selected storage option
    elif selected_storage_option and isinstance(expiration_days, dict) and selected_storage_option in expiration_days:
        days = expiration_days[selected_storage_option]
        exp_date = datetime.now() + timedelta(days=days)
        expiration_date_str = exp_date.strftime('%b %d, %Y')

        # Create a single storage option to display
        selected_option = {
            'condition': selected_storage_option,
            'days': days,
            'date': expiration_date_str
        }

        return render_template('UPC.html',
                              product_name=product_name,
                              description=description,
                              image_url=image_url,
                              notes=notes,
                              more_details=more_details,
                              expiration_date=expiration_date_str,
                              time_until_expiration=f"{days} days",
                              storage_options=storage_options,  # All options for the modal
                              selected_storage_option=selected_option,  # Just the selected one
                              storage_option=selected_storage_option,
                              upc_code=upc_code,
                              username=session['username'])

    # Show all storage options if no selection made
    elif isinstance(expiration_days, dict) and storage_options:
        return render_template('UPC.html',
                              product_name=product_name,
                              description=description,
                              image_url=image_url,
                              notes=notes,
                              more_details=more_details,
                              storage_options=storage_options,
                              upc_code=upc_code,
                              username=session['username'])
    # Fallback for products with no expiration info
    else:
        return render_template('UPC.html',
                              product_name=product_name,
                              description=description,
                              image_url=image_url,
                              notes=notes,
                              more_details=more_details,
                              expiration_date="Unknown",
                              time_until_expiration="Unknown",
                              storage_options=storage_options,
                              upc_code=upc_code,
                              username=session['username'])

@app.route('/update_expiration/<upc_code>', methods=['POST'])
@login_required
def update_expiration(upc_code):
    new_date = request.form.get('new_date')
    if new_date:
        from datetime import datetime
        expiration_date = datetime.strptime(new_date, '%Y-%m-%d')
        time_until_expiration = expiration_date - datetime.now()
        expiration_info = {
            'date': new_date,
            'days_remaining': time_until_expiration.days
        }

        conn = sqlite3.connect("barcodes.db")
        cursor = conn.cursor()
        cursor.execute("UPDATE barcodes SET more_details = ? WHERE barcode = ?", 
                      (f"Custom expiration date: {new_date} (Days remaining: {time_until_expiration.days})", upc_code))
        conn.commit()
        conn.close()
        return redirect(f'/productUPC/{upc_code}')
    else:
        return "Product not found", 404

@app.route('/update_image/<upc_code>', methods=['POST'])
@login_required
def update_image(upc_code):
    data = request.get_json()
    image_url = data.get('image_url')

    conn = sqlite3.connect("barcodes.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE barcodes SET image_url = ? WHERE barcode = ?", 
                  (image_url, upc_code))
    conn.commit()
    conn.close()
    return "", 200

@app.route('/upload_image/<upc_code>', methods=['POST'])
@login_required
def upload_image(upc_code):
    if 'image' not in request.files:
        return 'No image file', 400

    file = request.files['image']
    if file.filename == '':
        return 'No selected file', 400

    if file:
        filename = f"{upc_code}.jpg"
        file.save(os.path.join('static/images', filename))
        return "", 200

@app.route('/update_product/<upc_code>', methods=['POST'])
@login_required
def update_product(upc_code):
    from datetime import datetime
    from key import find_group

    product_name = request.form.get('product_name')
    description = request.form.get('description')
    notes = request.form.get('notes') # Added notes field
    new_date = request.form.get('new_date')
    storage_option = request.form.get('storage_option')
    category = request.form.get('category')

    # Debug logging for product grouping
    expiration_days = find_group(product_name)
    print(f"DEBUG - Product: {product_name}")
    print(f"DEBUG - Group found in key.py: {expiration_days}")

    conn = sqlite3.connect("barcodes.db")
    cursor = conn.cursor()

    # Update product name, description, and notes
    cursor.execute("UPDATE barcodes SET product_name = ?, description = ?, notes = ? WHERE barcode = ?", 
                  (product_name, description, notes, upc_code))

    # Update category if provided
    if category:
        cursor.execute("UPDATE barcodes SET category = ? WHERE barcode = ?", 
                      (category, upc_code))

    # Handle selected storage option or manual expiration date
    if storage_option:
        # Get the expiration days for this storage option
        if isinstance(expiration_days, dict) and storage_option in expiration_days:
            days = expiration_days[storage_option]
            exp_date = datetime.now() + timedelta(days=days)
            exp_date_str = exp_date.strftime('%Y-%m-%d')

            print(f"DEBUG - Selected storage option: {storage_option}")
            print(f"DEBUG - Days until expiration: {days}")
            print(f"DEBUG - Expiration date: {exp_date_str}")

            cursor.execute("UPDATE barcodes SET more_details = ?, storage_option = ? WHERE barcode = ?", 
                          (f"Selected storage option: {storage_option} (Expires in {days} days, date: {exp_date_str})", 
                           storage_option, upc_code))
    # Update expiration date if provided manually
    elif new_date:
        expiration_date = datetime.strptime(new_date, '%Y-%m-%d')
        time_until_expiration = expiration_date - datetime.now()

        print(f"DEBUG - Custom expiration date: {new_date}")
        print(f"DEBUG - Days remaining: {time_until_expiration.days}")

        cursor.execute("UPDATE barcodes SET more_details = ?, storage_option = ? WHERE barcode = ?", 
                      (f"Custom expiration date: {new_date} (Days remaining: {time_until_expiration.days})", 
                       None, upc_code))

    conn.commit()
    conn.close()
    return redirect(f'/productUPC/{upc_code}')

# Initialize the database tables and columns
def init_database():
    try:
        conn = sqlite3.connect("barcodes.db")
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(barcodes)")
        columns = [col[1] for col in cursor.fetchall()]

        # Add storage_option column if it doesn't exist
        if "storage_option" not in columns:
            cursor.execute("ALTER TABLE barcodes ADD COLUMN storage_option TEXT")
            conn.commit()

        # Add category column if it doesn't exist
        if "category" not in columns:
            cursor.execute("ALTER TABLE barcodes ADD COLUMN category TEXT")
            conn.commit()

        # Add notes column if it doesn't exist
        if "notes" not in columns:
            cursor.execute("ALTER TABLE barcodes ADD COLUMN notes TEXT")
            conn.commit()

        conn.close()
    except Exception as e:
        print(f"Error checking database schema: {e}")

# Run the initialization
init_database()


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        # Replace this with actual authentication logic (e.g., database lookup)
        if username == 'User' and password == 'Pass' or username == 'Tester' and password == 'Test':
            session['username'] = username
            return redirect(url_for('index'))
        else:
            return 'Invalid username or password', 401
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))


@app.route('/profile')
@login_required
def profile():
    username = session['username']
    registration_date = datetime(2025, 1, 1)
    time_since_registration = datetime.now() - registration_date

    # Get user stats from get.py
    stats = get.get_user_stats(username)

    # Get categories and counts for the chart
    categories = list(stats['categories'].keys())
    category_counts = list(stats['categories'].values())

    return render_template('profile.html', 
                         username=username,
                         join_date=registration_date.strftime('%B %d, %Y'),
                         stats=stats,
                         categories=categories,
                         category_counts=category_counts)


@app.route('/delete_duplicates')
@login_required
def delete_duplicate_products():
    conn = sqlite3.connect("barcodes.db")
    cursor = conn.cursor()

    # Get all products with number higher than 1 in their name
    cursor.execute("SELECT barcode, product_name FROM barcodes")
    products = cursor.fetchall()

    for product in products:
        barcode, name = product
        # Check if product name starts with a number in parentheses
        if name.startswith('(') and ')' in name:
            try:
                number = int(name[1:name.index(')')])
                if number > 1:
                    cursor.execute("DELETE FROM barcodes WHERE barcode = ?", (barcode,))
            except ValueError:
                continue

    conn.commit()
    conn.close()
    return "", 204

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)