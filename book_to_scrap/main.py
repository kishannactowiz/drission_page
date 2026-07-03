from DrissionPage import Chromium
from urllib.parse import urljoin
from db import create_table, insert_data, close_connection

create_table()

browser = Chromium()

tab = browser.latest_tab

base_url = "https://books.toscrape.com/"

tab.get(base_url)

categories = tab.eles('xpath://div[@class="side_categories"]//ul/li/ul/li/a')

category_data = []

for cat in categories:
    category_name = cat.text.strip()    
    category_url = urljoin(base_url, cat.attr('href'))

    category_data.append({
        "category_name": category_name,
        "category_url": category_url
    })

print("Total Categories:", len(category_data))
for category in category_data:

    category_name = category["category_name"]
    category_url = category["category_url"]

    print(category_name)
    print(category_url)

    tab.get(category_url)

    while True:

        books = tab.eles('.product_pod')

        for book in books:

            product_name = (book.ele('tag:h3').ele('tag:a').attr('title'))

            product_price = (book.ele('.price_color').text)

            product_url = (book.ele('tag:h3').ele('tag:a').attr('href'))

            product_url = urljoin(tab.url,product_url)
            insert_data(category_name,category_url,product_name,product_price,product_url
)

            print(product_name)
        next_btn = tab.ele('.next')

        if not next_btn:
            break

        next_link = next_btn.ele('tag:a').attr('href')
        next_url = urljoin(tab.url,next_link)
        tab.get(next_url)

close_connection()

print("Scraping Completed")