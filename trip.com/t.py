from DrissionPage import ChromiumPage, ChromiumOptions
import json
import time
from datetime import datetime, timedelta
from curl_cffi import requests


def extract_bedroom_data(raw, hotel_url):
    payload = raw.get("data", raw)
    physic_map = payload.get("physicRoomMap", {})
    sale_map   = payload.get("saleRoomMap",   {})

    physical_rooms: dict[str, dict] = {}
    for pid, pr in physic_map.items():
        pics= [p.get("url", "") for p in pr.get("pictureInfo", []) if p.get("url")]
        facilities = [f.get("title", "") for f in pr.get("physicalFacilityList", []) if f.get("title")]
        physical_rooms[str(pid)] = {
            "physical_room_id": pr.get("id"),
            "name":pr.get("name"),
            "bed_type":         pr.get("bedInfo",    {}).get("title"),
            "area":             pr.get("areaInfo",   {}).get("title") if pr.get("areaInfo") else None,
            "view":             pr.get("windowInfo", {}).get("title"),
            "smoking_policy":   pr.get("smokeInfo",  {}).get("title"),
            "wifi":             pr.get("wifiInfo",   {}).get("title"),
            "facilities":       [f for f in facilities if f],
            "images":           pics,
        }

    rates: list[dict] = []
    for rate_key, sr in sale_map.items():
        pid      = str(sr.get("physicalRoomId", ""))
        meal     = sr.get("mealInfo",          {})
        cancel   = sr.get("cancelInfo",        {})
        booking  = sr.get("bookingStatusInfo", {})
        payment  = sr.get("paymentInfo",       {})
        confirm  = sr.get("confirmInfo",       {})
        guests   = sr.get("guestCountInfo",    {})
        title    = sr.get("titleInfo",         {})
        price_info = sr.get("priceDetail", {}).get("priceInfo", {}).get("paymentPlan", [])

        prices = []
        for p in price_info:
            for d in p.get("details", []):
                prices.append({
                    "title":     d.get("title"),
                    "content":   d.get("content"),
                    "meta_info": {
                        child.get("title"): child.get("content")
                        for child in d.get("children", [])
                        if d.get("children")
                    } or None,
                })

        rates.append({
            "rate_key":            rate_key,
            "room_code":           sr.get("roomCode"),
            "physical_room_id":    pid,
            "physical_room_name":  physical_rooms.get(pid, {}).get("name"),
            "price_INR":           payment.get("guranteeAmount"),
            "payment_method":      payment.get("paymentTitleNew") or payment.get("subTitle"),
            "meal_included":       bool(meal),
            "meal_description":    meal.get("title") if meal else "Room only",
            "guest_count":         guests.get("guestCount"),
            "child_count":         guests.get("childCount", 0),
            "cancellation_policy": cancel.get("simpleDesc") or cancel.get("title"),
            "free_cancellation":   cancel.get("type") == 3,
            "confirmation_type":   confirm.get("title"),
            "available":           booking.get("isBooking", False),
            "rooms_remaining":     booking.get("remainRoomQuantity"),
            "sold_out":            booking.get("isFullRoom", False),
            "offer_label":         title.get("title"),
            "price_meta_info":     prices,
        })

    rates.sort(key=lambda r: r["price_INR"] or float("inf"))

    for pr in physical_rooms.values():
        pid = str(pr["physical_room_id"])
        pr["rates"] = [r for r in rates if r["physical_room_id"] == pid]
        if pr["rates"]:
            pr["cheapest_price_INR"] = pr["rates"][0]["price_INR"]
            pr["cheapest_offer"]     = pr["rates"][0]["offer_label"]
        else:
            pr["cheapest_price_INR"] = None
            pr["cheapest_offer"]     = None

    sorted_rooms = sorted(
        physical_rooms.values(),
        key=lambda r: physic_map.get(str(r["physical_room_id"]), {}).get("physicRank", 99),
    )
    search = payload.get("searchBoxInfo", {})
    meta = {
        "check_in":              search.get("checkIn"),
        "check_out":             search.get("checkOut"),
        "adults":                search.get("adult"),
        "rooms_queried":         search.get("roomQuantity"),
        "total_rooms_available": payload.get("roomCount"),
    }
    return {
        "url":            hotel_url,
        "search_details": meta,
        "rooms":          list(sorted_rooms),
        "total_rates":    len(rates),
    }


def _print_summary(data: dict):
    sep = "=" * 60
    print(f"\n{sep}\n  ROOM SUMMARY\n{sep}")
    meta = data["search_details"]
    print(f"  Check-in  : {meta['check_in']}   Check-out : {meta['check_out']}")
    print(f"  Adults    : {meta['adults']}   Total rooms available: {meta['total_rooms_available']}\n")
    for i, room in enumerate(data["rooms"], 1):
        fac   = ", ".join(room["facilities"][:4]) or "—"
        price = f"₹{room['cheapest_price_INR']:,.0f}" if room["cheapest_price_INR"] else "N/A"
        print(f"  [{i}] {room['name']}")
        print(f"       Bed       : {room['bed_type']}   Area: {room['area'] or 'N/A'}")
        print(f"       View      : {room['view']}   Smoking: {room['smoking_policy']}")
        print(f"       Wifi      : {room['wifi']}")
        print(f"       Facilities: {fac}")
        print(f"       From      : {price}  ({room['cheapest_offer']})")
        print(f"       Rates     : {len(room['rates'])} options")
        print(f"       Images    : {len(room['images'])} photo(s)\n")
    print(sep)


def get_city_detailes(city):
    json_data = {
        "code": 0, "codeType": "", "keyWord": city,
        "searchType": "D", "scenicCode": 0, "cityCodeOfUser": 0,
        "searchConditions": [
            {"type": "D_PROVINCE",         "value": "T"},
            {"type": "SupportNormalSearch", "value": "T"},
            {"type": "DisplayTagIcon",      "value": "F"},
        ],
        "head": {
            "platform": "PC", "clientId": "1780044424753.a709Z3UkocAu",
            "bu": "ibu", "group": "TRIP",
            "aid": "", "sid": "", "ouid": "",
            "currency": "INR", "region": "IN", "locale": "en-IN",
            "timeZone": "5.5", "device": "PC", "deviceID": "PC",
            "clientVersion": "0",
            "frontend": {"vid": "1780044424753.a709Z3UkocAu", "sessionID": "4", "pvid": "8"},
            "extension": [
                {"name": "cityId",   "value": ""},
                {"name": "checkIn",  "value": ""},
                {"name": "checkOut", "value": ""},
            ],
            "cid": "1780044424753.a709Z3UkocAu",
            "hotelExtension": {"webpSupport": True},
            "traceLogID": "a30cc3810ebf18", "ticket": "",
            "hasAidInUrl": "false", "href": "https://in.trip.com/?locale=en-in",
        },
    }
    headers = {
        "accept": "application/json",
        "content-type": "application/json",
        "origin": "https://in.trip.com",
        "referer": "https://in.trip.com/?locale=en-in",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
    }
    response = requests.post(
        "https://in.trip.com/htls/getKeywordSearch",
        headers=headers, json=json_data, impersonate="chrome120"
    )
    if not response:
        return None

    firstresult     = response.json().get("keyWordSearchResults")[0]
    search_values   = firstresult.get("item").get("data")
    coordinateInfos = firstresult.get("coordinateInfos")

    return {
        "city":        firstresult.get("city").get("geoCode"),
        "cityName":    firstresult.get("city").get("enusName"),
        "provinceId":  firstresult.get("province").get("geoCode"),
        "countryId":   firstresult.get("country").get("geoCode"),
        "lat":         coordinateInfos[0].get("latitude"),
        "lon":         coordinateInfos[0].get("longitude"),
        "districtId":  0, "barCurr": "INR",
        "searchType":  firstresult.get("resultType"),
        "searchWord":  firstresult.get("resultWord"),
        "searchValue": f"{search_values.get('filterID')}*{search_values.get('type')}*{search_values.get('value')}*{search_values.get('subType')}",
        "searchCoordinate": (
            f"BAIDU_{coordinateInfos[0].get('latitude')}_{coordinateInfos[0].get('longitude')}_0"
            f"|GAODE_{coordinateInfos[1].get('latitude')}_{coordinateInfos[1].get('longitude')}_0"
            f"|GOOGLE_{coordinateInfos[2].get('latitude')}_{coordinateInfos[2].get('longitude')}_0"
            f"|NORMAL_{coordinateInfos[3].get('latitude')}_{coordinateInfos[3].get('longitude')}_0"
        ),
        "crn": 1, "searchBoxArg": "t", "ctm_ref": "ix_sb_dl",
        "travelPurpose": 0, "domestic": False,
    }


# ─────────────────────────────────────────────────────────────
# BUILD URL WITH DATES  ← this was the missing piece
# ─────────────────────────────────────────────────────────────
def build_hotel_url(hotel_id: str, check_in: str, check_out: str, adults: int = 2) -> str:
    """
    check_in / check_out format: 'YYYY-MM-DD'
    Produces a URL that directly triggers the room-list API.
    """
    return (
        f"https://in.trip.com/hotels/detail/?hotelId={hotel_id}"
        f"&checkIn={check_in}&checkOut={check_out}"
        f"&adult={adults}&children=0&crn=1"
        f"&curr=INR&locale=en-IN"
    )


# ─────────────────────────────────────────────────────────────
# MAIN SCRAPER
# ─────────────────────────────────────────────────────────────
def scrape_hotel_rooms(hotel_url: str, headless: bool = False) -> dict:
    options = ChromiumOptions()
    if headless:
        options.headless()

    page = ChromiumPage(addr_or_opts=options)

    try:
        # Listen BEFORE navigating — catch the very first API call
        page.listen.start("getHotelRoomListOversea")

        print(f"[*] Opening: {hotel_url}")
        page.get(hotel_url)

        # Give the page a moment to settle then scroll to trigger rooms
        time.sleep(3)
        page.scroll.to_bottom()
        time.sleep(2)
        page.scroll.to_top()

        print("[*] Waiting for API response ...")

        packet   = None
        deadline = time.time() + 40          # 40-second total timeout

        while time.time() < deadline:
            pkt = page.listen.wait(timeout=3)

            # skip bool / None results from older DrissionPage builds
            if not pkt or isinstance(pkt, bool):
                continue

            if hasattr(pkt, "url") and "getHotelRoomListOversea" in pkt.url:
                packet = pkt
                break

        if packet is None:
            print("[WARN] API packet not received within timeout.")
            return {}

        print("\n================ API FOUND ================")
        print(f"URL    : {packet.url}")
        print(f"STATUS : {packet.response.status}")

        raw = packet.response.body
        if isinstance(raw, str):
            raw = json.loads(raw)

        clean = extract_bedroom_data(raw, hotel_url)

        with open("hotel_rooms_clean.json", "w", encoding="utf-8") as f:
            json.dump(clean, f, indent=4, ensure_ascii=False)
        print("[*] Data saved → hotel_rooms_clean.json")

        _print_summary(clean)
        return clean

    except Exception as e:
        print(f"[ERROR] {e}")
        import traceback; traceback.print_exc()
        return {}

    finally:
        page.quit()


# ─────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Auto-generate tomorrow / day-after as default dates
    today     = datetime.now()
    check_in  = (today + timedelta(days=1)).strftime("%Y-%m-%d")
    check_out = (today + timedelta(days=2)).strftime("%Y-%m-%d")

    HOTEL_ID  = "112421210"

    # ── Step 1: optional city lookup ──
    city_params = get_city_detailes("Mumbai")
    print("[City Params]", json.dumps(city_params, indent=2))

    # ── Step 2: build URL with dates, then scrape ──
    hotel_url = build_hotel_url(HOTEL_ID, check_in, check_out, adults=2)
    print(f"\n[*] Hotel URL: {hotel_url}\n")

    result = scrape_hotel_rooms(hotel_url, headless=False)