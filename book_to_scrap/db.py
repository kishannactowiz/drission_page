import pymysql

connection = pymysql.connect(
    host="localhost",
    user="root",
    password="actowiz",
    database="books_db",
    charset="utf8mb4"
)

cursor = connection.cursor()


def create_table():
    query = """
    CREATE TABLE IF NOT EXISTS books_products_dression (
        id INT AUTO_INCREMENT PRIMARY KEY,
        category_name VARCHAR(255),
        category_url TEXT,
        product_name VARCHAR(500),
        product_price VARCHAR(50),
        product_url TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """

    cursor.execute(query)
    connection.commit()

    print("Table Created Successfully")


def insert_data(
    category_name,
    category_url,
    product_name,
    product_price,
    product_url
):
    query = """
    INSERT INTO books_products_dression
    (
        category_name,
        category_url,
        product_name,
        product_price,
        product_url
    )
    VALUES
    (
        %s,
        %s,
        %s,
        %s,
        %s
    )
    """

    cursor.execute(
        query,
        (
            category_name,
            category_url,
            product_name,
            product_price,
            product_url
        )
    )

    connection.commit()

def close_connection():
    cursor.close()
    connection.close()