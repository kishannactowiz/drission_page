from DrissionPage import Chromium, ChromiumOptions

co = ChromiumOptions()
co.set_local_port(9115)
co.set_user_data_path(r'C:\tmp\dp_mmt_9115')
co.set_argument('--disable-blink-features=AutomationControlled')
co.set_argument('--start-maximized')
co.set_argument('--no-sandbox')
co.set_load_mode('eager')

browser = Chromium(co)
tab = browser.latest_tab

tab.listen.start()
tab.get("https://www.makemytrip.global/?cc=my")

print("Current URL:", tab.url)
print("Title:", tab.title)

# solve captcha manually, then do search manually
for packet in tab.listen.steps(timeout=30):
    print(packet.url)   