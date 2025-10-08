import os
import requests
import key
from bs4 import BeautifulSoup
import sqlite3


def barcode_scan(barcode_upc):
    return barcode_upc


def get_product_name(upc_code):
    #Gets info from site, returns name and description
    url = f"https://www.upcitemdb.com/upc/{upc_code}"
    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")
    # Find the product name
    product_name_element = soup.select_one("html body div div p b")
    if product_name_element is not None:
        product_name = product_name_element.text.strip()
    else:
        product_name = "Product name not found on the page."
    return product_name


def get_product_description(upc_code):
    url = f"https://www.upcitemdb.com/upc/{upc_code}"
    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")
    
    # Find COR, Brand, and Model
    details = []
    
    cor = soup.select_one("body > div.page-content > div > div.detail-content > div.detail-col > div > div:nth-child(2) > table > tbody > tr:nth-child(4) > td:nth-child(2)")
    brand = soup.select_one("body > div.page-content > div > div.detail-content > div.detail-col > div > div:nth-child(2) > table > tbody > tr:nth-child(5) > td:nth-child(2)")
    model = soup.select_one("body > div.page-content > div > div.detail-content > div.detail-col > div > div:nth-child(2) > table > tbody > tr:nth-child(6) > td:nth-child(2)")
    
    if cor and cor.text.strip():
        details.append(f"COR: {cor.text.strip()}")
    if brand and brand.text.strip():
        details.append(f"Brand: {brand.text.strip()}")
    if model and model.text.strip():
        details.append(f"Model #: {model.text.strip()}")
    
    if details:
        return ", ".join(details)
    return "No Description available"


def get_product_date(upc_code):
    product_name = get_product_name(upc_code)
    # Find holding dates
    product_dates = key.find_group(product_name)
    #product_dates = expire_date(date)
    return {
        "product_dates": product_dates,
    }


def download_image(url, save_path):
    response = requests.get(url)
    if response.status_code == 200:
        with open(save_path, 'wb') as file:
            file.write(response.content)
        print(f"Image successfully downloaded: {save_path}")
    else:
        print("Failed to retrieve the image. Status code:", response.status_code)



def get_product_image(upc_code):
    url = f"https://www.upcitemdb.com/upc/{upc_code}"
    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")
    product_image_element = soup.select_one("body > div.page-content > div > div.upcdetail.box.row > div.l.col-sm-3.col-xs-6.main-img > img")
    if product_image_element is not None:
        return product_image_element['src']
    return None

def save_product_image(upc_code):
    if not os.path.exists('static/images'):
        os.makedirs('static/images')

    image_url = get_product_image(upc_code)
    if image_url:
        image_filename = os.path.join('static/images', f"{upc_code}.jpg")
        download_image(image_url, image_filename)
        return f"/images/{upc_code}.jpg"
    return "/images/NoImage.png"



def get_product_price(upc_code):
    #Gets info from site, returns name and description
    url = f"https://www.upcitemdb.com/upc/{upc_code}"
    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")
    # Find the product name
    product_price_element = soup.find(
        "html > body > div:nth-child(1) > div > div:nth-child(3) > div >div:nth-child(2) > table > tbody"
    )
    # if product_price_element is not None:
    #  rows = product_price_element.find_all('tr')
    #   for row in rows:
    #       product_price = row.find_all('td')
    # else:
    product_price = "Product name not found on the page."

    return product_price


def create_table():
    conn = sqlite3.connect("barcodes.db")
    cursor = conn.cursor()
    
    # Create the table if it doesn't exist
    cursor.execute('''CREATE TABLE IF NOT EXISTS barcodes (
                        barcode TEXT PRIMARY KEY,
                        product_name TEXT,
                        description TEXT,
                        image_url TEXT,
                        price TEXT,
                        more_details TEXT,
                        added_by TEXT
                    )''')
    
    # Check if added_by column exists
    cursor.execute("PRAGMA table_info(barcodes)")
    columns = [col[1] for col in cursor.fetchall()]
    
    # Add added_by column if it doesn't exist
    if 'added_by' not in columns:
        cursor.execute("ALTER TABLE barcodes ADD COLUMN added_by TEXT")
    
    conn.commit()
    conn.close()


def add_barcode(barcode_upc, username=None):
    conn = sqlite3.connect("barcodes.db")
    cursor = conn.cursor()

    # Check if barcode already exists
    cursor.execute("SELECT COUNT(*), product_name FROM barcodes WHERE barcode LIKE ? || '%'", (barcode_upc,))
    result = cursor.fetchone()
    count = result[0] if result else 0

    if count > 0:
        # If the product already exists, we'll add a new entry with a unique barcode
        # by appending a count number to the original barcode
        original_product_name = result[1] if result else get_product_name(barcode_upc)

        # Strip any existing numbering format like "(1) "
        if ")" in original_product_name:
            try:
                original_product_name = original_product_name.split(") ", 1)[1]
            except:
                pass

        # Create a unique barcode by appending the count
        unique_barcode = f"{barcode_upc}_{count}"
        # Create a numbered product name
        numbered_product_name = f"({count+1}) {original_product_name}"

        cursor.execute(
            """
            INSERT INTO barcodes (
                barcode, product_name, description, image_url, price, more_details
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, (unique_barcode, numbered_product_name, "Temp Description", "image_url", "price", "product_date"))
    else:
        # This is the first instance of this product
        product_name = get_product_name(barcode_upc)
        cursor.execute(
            """
            INSERT INTO barcodes (
                barcode, product_name, description, image_url, price, more_details
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, (barcode_upc, f"(1) {product_name}", "Temp Description", "image_url", "price", "product_date"))

    print("add_barcode: ", barcode_upc)
    conn.commit()
    conn.close()

    return count > 0  # Return True if this was a duplicate


def get_all_barcodes():
    conn = sqlite3.connect("barcodes.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM barcodes")
    rows = cursor.fetchall()
    conn.close()
    return rows


def update_product_details(barcode_upc, product_name, description, expiration_date, more_details, storage_option):
    # Connect to the database
    conn = sqlite3.connect("barcodes.db")
    cursor = conn.cursor()

    # Update the product's details (including more_details and storage_option)
    cursor.execute("""
        UPDATE barcodes 
        SET product_name = ?, description = ?, expiration_date = ?, more_details = ?, storage_option = ? 
        WHERE barcode = ?
    """, (product_name, description, expiration_date, more_details, storage_option, barcode_upc))

    # Commit changes and close the connection
    conn.commit()
    conn.close()


def get_product_category(product_name):
    categories = {
        'Seasoning': ['spice', 'seasoning', 'salt', 'pepper'],
        'Snacks': ['popcorn', 'chips', 'crackers', 'snack'],
        'Fruits': ['apple', 'banana', 'orange', 'fruit', 'peach', 'pear', 'grape', 'berry', 'citrus', 'cherries'],
        'Vegetables': ['carrot', 'lettuce', 'vegetable'],
        'Beverages': ['drink', 'soda', 'juice', 'water'],
        'Dairy': ['milk', 'cheese', 'yogurt', 'whipped cream'],
        'Grains': ['rice', 'pasta', 'cereal'],
        'Meat': ['chicken', 'beef', 'pork', 'fish'],
        'Bakery': ['bread', 'muffin', 'cake', 'pie', 'pastry', 'bake']
    }

    product_name_lower = product_name.lower()
    for category, keywords in categories.items():
        if any(keyword in product_name_lower for keyword in keywords):
            return category
    return 'Other'

def generate_card(barcode_upc):
    product_name = barcode_upc[1]
    description = barcode_upc[2]
    upc_code = barcode_upc[0]
    category = get_product_category(product_name)

    # Check if product is expired
    more_details = barcode_upc[5]
    is_expired = False
    if more_details and "Days remaining:" in more_details:
        days_remaining = int(more_details.split("Days remaining: ")[1].rstrip(")"))
        is_expired = days_remaining <= 0

    # Extract the original barcode for display purposes (in case it has _1, _2, etc.)
    display_upc = upc_code.split('_')[0] if '_' in upc_code else upc_code

    expired_class = "expired" if is_expired else ""
    card_html = f"""
    <div class="card {expired_class}" data-category="{category}">
        <button onclick="deleteProductAndImage('{upc_code}')" class="delete-btn"><img src="/static/images/delete.svg" alt="Delete" class="delete-icon"></button>
        <a href="/productUPC/{ upc_code }">
        <small> {display_upc} </small>
            <h3>{product_name}</h3>
            <p>{description}</p>
            <p>Category: {category}</p>
            <p>Expiration Date: {more_details}</p>
        </a>
    </div>
    """
    return card_html


create_table()


def init_users_table():
    conn = sqlite3.connect("barcodes.db")
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password TEXT,
        join_date TEXT,
        profile_pic TEXT
    )''')
    
    # Add default users
    cursor.execute("INSERT OR IGNORE INTO users (username, password, join_date, profile_pic) VALUES (?, ?, ?, ?)",
                  ("User", "Pass", "2025-01-01", "/static/images/default_profile.png"))
    cursor.execute("INSERT OR IGNORE INTO users (username, password, join_date, profile_pic) VALUES (?, ?, ?, ?)",
                  ("Tester", "Test", "2025-01-01", "/static/images/default_profile.png"))
    conn.commit()
    conn.close()

def get_user_stats(username):
    conn = sqlite3.connect("barcodes.db")
    cursor = conn.cursor()
    
    if username == "User":
        total_scanned = 39
        cursor.execute("SELECT * FROM barcodes")
        all_products = cursor.fetchall()
        active_products = 24
    elif username == "Tester":
        total_scanned = 0
        all_products = []
        active_products = 0
    else:
        cursor.execute("SELECT COUNT(*) FROM barcodes WHERE added_by = ?", (username,))
        total_scanned = cursor.fetchone()[0]
        cursor.execute("SELECT * FROM barcodes WHERE added_by = ?", (username,))
        all_products = cursor.fetchall()
        active_products = len(all_products)
    
    # Products expiring within a week
    expiring_soon = 0
    categories = {}
    
    expiring_soon = 0
    categories = {}
    
    for product in all_products:
        if "Days remaining:" in product[5]:
            days = int(product[5].split("Days remaining: ")[1].rstrip(")"))
            if days <= 7:
                expiring_soon += 1
        
        category = get_product_category(product[1])
        categories[category] = categories.get(category, 0) + 1
    
    conn.close()
    return {
        'total_scanned': total_scanned,
        'active_products': active_products,
        'expiring_soon': expiring_soon,
        'categories': categories
    }
