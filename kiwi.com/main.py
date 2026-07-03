from DrissionPage import Chromium,ChromiumOptions

co = ChromiumOptions()
co.set_local_port(9111)
# co.set_user_data_path(r'C:\tmp\dp_airindia_real_profile')
co.set_argument('--disable-blink-features=AutomationControlled')
co.set_argument('--start-maximized')
co.set_argument('--no-sandbox')
co.set_load_mode('eager')

browser = Chromium(co)
tab = browser.latest_tab
tab.get("https://www.kiwi.com/")
tab.wait(1)
remove_btn = tab.ele('xpath://div[@data-test="PlacePickerInputPlace-close"]')
remove_btn.click()
tab.wait(1)
# get input
from_input = tab.ele('@data-test=SearchField-input')
# type Mumbai
from_input.input('Mumbai')
tab.wait(1)
tab.actions.key_down('ENTER')
tab.wait(1)
# click destination field
# click To box first
to_box = tab.ele('@data-test=SearchPlaceFieldItem-destination', timeout=10)
to_box.click()
tab.wait(1)

# # after popup opens, find real input again
# inputs = tab.eles('@data-test=SearchField-input')

# for i, inp in enumerate(inputs):
#     print(i, inp.tag, inp.attr('value'), inp.html[:150])
#     tab.wait(1)
# # find actual input after click
# to_input = tab.eles('@data-test=SearchField-input')[-1]
# to_input.click()
# to_input.input('Delhi')
# tab.wait(2)
# # click suggestion
# tab.ele('text:Delhi').click()