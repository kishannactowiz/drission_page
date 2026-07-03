from DrissionPage import Chromium, ChromiumOptions

co = ChromiumOptions()
co.set_local_port(9116)
co.set_user_data_path(r'C:\tmp\dp_airindia_real_profile')
# co.set_argument('--disable-blink-features=AutomationControlled')
co.set_argument('--start-maximized')
# co.set_argument('--no-sandbox')
co.set_load_mode('eager')


browser = Chromium(co)
tab = browser.latest_tab

# tab.listen.start()
tab.get("https://www.airindia.com/")

#wait for page load
tab.wait(3)
inputs = tab.eles('xpath://input[contains(@class,"ai-autocomplete-input")]')

print("Total autocomplete inputs:", len(inputs))

from_input = inputs[0]   # From
to_input = inputs[1]     # To

from_input.click()
tab.wait(3)
from_input.input('Mumbai')
tab.wait(3)
# click Mumbai suggestion
tab.ele('xpath://mat-option[contains(.,"Mumbai")]').click()
tab.wait(3)
to_input.input('Delhi')
tab.wait(3)
tab.ele('xpath://mat-option[contains(.,"Delhi")]').click()

# click departure date field
tab.ele('xpath://*[contains(text(),"Departure")]').click()
tab.wait(3)

# select departure date
tab.ele('xpath://button[contains(@aria-label,"6/25/2026")]').click()
tab.wait(3)

# select return date
tab.ele('xpath://button[contains(@aria-label,"6/30/2026")]').click()
tab.wait(3)
tab.ele('xpath://button[contains(@aria-label,"Confirm")]').click()

# Open passenger popup
tab.ele('xpath://*[contains(text(),"Passenger(s)")]').click()
tab.wait(3)

# # click passenger field
# tab.ele('xpath://*[contains(text(),"1 Adult")]').click()
# tab.wait(1)

# click Adult + button
tab.ele('xpath://button[@aria-label="Increase Adults"]').click()
tab.wait(3)
# # Open class dropdown
# tab.ele('xpath://*[contains(text(),"Economy")]').click()

# tab.wait(2)
# Open class dropdown
tab.ele('xpath://*[contains(text(),"Economy")]').click()

tab.wait(3)
# select Premium Economy
tab.ele('xpath://*[normalize-space()="Premium Economy"]').click()
tab.wait(3)

# # Open class dropdown
# tab.ele('xpath://*[contains(text(),"None")]').click()
# tab.wait(2)
# tab.ele('xpath://*[normalize-space()="Student"]').click()
# tab.listen.start('api-des.airindia.com')

# tab.listen.start()
tab.ele('xpath://button[@aria-label="Search"]').click()
tab.wait(3)

# packet = tab.listen.wait()
# print("url",packet.request.url)
# print("method",packet.request.method)
# print("header",packet.request.headers)
# print("payload",packet.request.postData)

packet = tab.listen.wait()
print(packet.url)
