"""Catalog and policy for the independent Sumiran Eco Camp classroom prototype.
Published accommodation rates are reference examples, not a live booking feed.
Equipment, meals, capacities and unit codes include illustrative demo data.
"""
from dataclasses import dataclass, asdict
from datetime import date, timedelta
from pathlib import Path

@dataclass(frozen=True)
class Stay:
    id: str
    name: str
    price_sen: int
    capacity: int
    inventory: int
    tag: str
    detail: str
    image: str
    published: bool = True

@dataclass(frozen=True)
class Extra:
    id: str
    name: str
    price_sen: int
    inventory: int
    unit: str
    detail: str

STAYS = {
 'glamp': Stay('glamp','Air-Conditioned Glamping',25000,2,12,'Signature stay','A-frame glamping with attached bathroom and air conditioning.','glamping'),
 'modern': Stay('modern','Modern Tent',6000,2,39,'Simple & cosy','Compact furnished tent with shared bathroom facilities.','modern'),
 'arabian': Stay('arabian','Arabian Tent',15000,4,6,'Groups','Canvas-style tent for small groups; shared bathroom.','arabian'),
 'cocoon': Stay('cocoon_tent','Cocoon Tent',15000,3,18,'Sturdy and privacy','Spacious and cozy—ideal for couples seeking privacy, comfort, and a peaceful escape in nature.','cocoon'),
 'camel': Stay('camel_tent','Camel Tent',15000,4,14,'Quick and easy setup','A practical and comfortable choice for small groups, fitting up to 4 people. Its simple setup makes it perfect for those seeking a hassle-free camping experience, whether you\'re planning a quick weekend escape or a relaxed adventure in nature.','camel'),
 'mansion': Stay('mansion_tent','Mansion Tent',15000,16,10,'Perfect for families','Fits up to 6 people—perfect for families and can be added to glamping for extra space and comfort.','mansion'),
 'hostel': Stay('hostel','Hostel Darmi',18000,6,9,'Group dormitory','Longhouse-style hostel with shared bathroom. Subject to enquiry.','hostel'),
 'room': Stay('room','Air-Conditioned Room',16000,2,2,'Indoor comfort','Indoor accommodation for two; larger group rooms are quotation-based.','room'),
}
# Non-published stock/price in this demo MUST NOT be mistaken for official supply/rates.
RENTALS = {
 'lantern': Extra('lantern','LED camping lantern',800,30,'per night','Portable light for your stay.'),
 'mat': Extra('mat','Sleeping mat',1200,30,'per night','Extra insulated sleeping mat.'),
 'chair': Extra('chair','Foldable camping chair',600,40,'per night','Additional chair for your campsite.'),
 'picnic': Extra('picnic','Picnic mat',1000,25,'per night','A simple outdoor dining mat.'),
 'shade': Extra('shade','Rain shade / tarp',1800,12,'per night','Extra weather cover for a reserved site.'),
}
MEALS = {
 'mi_jawa': Extra('mi_jawa','Mi Jawa Sumiran',1400,999,'per serving','Sample pre-order amount; price not official.'),
 'nasi_ayam': Extra('nasi_ayam','Nasi Ayam Penyet',1800,999,'per serving','Sample pre-order amount; price not official.'),
 'steamboat': Extra('steamboat','RIMBA Steamboat set',3800,999,'per serving','Sample pre-order; availability requires confirmation.'),
 'drink': Extra('drink','Refreshing drink',500,999,'per serving','Sample beverage pre-order.')
}
MEDIA = {
 'glamping': {'src': 'https://sumiranecocamp.biz.my/__static/ebc259161a02fe95ceb9620c815874ba/dsc02423.jpg', 'credit':'Sumiran Eco Park & Resort official website', 'source':'https://sumiranecocamp.biz.my/'},
 'modern': {'src': 'https://rest.edit.site/filestorage-api-service/fc289ebb45c70524b2302f9c09ef09ec/suf03507.jpg', 'credit':'Sumiran Eco Park & Resort official website', 'source':'https://sumiranecocamp.biz.my/'},
 'arabian': {'src': 'https://escabee.com/storage/roomtypes/oWO5AzgZwDEDu76L7gfDkTrfHdXlx0hNfmyrqV7t.jpg', 'credit':'Escabee, Sumiran Eco Park & Resort listing', 'source':'https://escabee.com/campsites/sumiran-eco-park-resort'},
 'cocoon': {'src': 'https://escabee.com/storage/roomtypes/pZuC2FvhHrxoBuL5bPu7YmSV12gfrxsz3FMiiLun.jpg', 'credit':'Escabee, Sumiran Eco Park & Resort listing', 'source':'https://escabee.com/campsites/sumiran-eco-park-resort'},
 'camel':{'src': 'https://rest.edit.site/filestorage-api-service/1781ab101e9f4ee2f3fb2047f43416c8/20240302_133504.jpg','credit':'Escabee, Sumiran Eco Park & Resort listing','source':'https://escabee.com/campsites/sumiran-eco-park-resort'},
 'mansion':{'src': 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQFTg1nwiwEWep6ApKTIJcOdonOipR23EBv80sLA8ovtdOjlA9UGhmNez4&s=10.jpg','credit':'Escabee, Sumiran Eco Park & Resort listing','source':'https://escabee.com/campsites/sumiran-eco-park-resort'},
 'hostel': {'src': 'https://sumiranecocamp.biz.my/__static/0a108670f64977d1c6da7eb127fcd5f5/whatsapp-image-2023-11-06-at-10-19-51_-5-a8bbc10.jpg', 'credit':'Sumiran official site; glamping photo used as campsite context, not hostel interior', 'source':'https://sumiranecocamp.biz.my/'},
 'room': {'src': 'https://q-xx.bstatic.com/xdata/images/hotel/max500/680079592.jpg?k=249a7534138118a345961810bfe28441bd339aaf51ecf6cf40f1aa3305999b70&o=.jpg', 'credit':'Agoda listing for Sumiran Eco Park & Resort; example A-frame interior, not verified room type', 'source':'https://www.agoda.com/sumiran-eco-park-resort/hotel/kuching-my.html'},
 'interior': {'src': 'https://lbcdn.airpaz.com/hotelimages/3275749/glamping-kuching-6c1e7ec91b33efcc70ac18c5846dae54.jpg', 'credit':'Airpaz Sumiran Eco Park & Resort listing; A-frame glamping interior', 'source':'https://www.airpaz.com/en/hotel/glamping-kuching.3275749'},
 'night_glamping': {'src': 'https://static.airpaz.com/h001/650/MzUwMDM2OTg5LmpwZw%3D%3D/az05YzM4MDVhYzBiNmU1ZGQ5N2YzZDk1NDRmNDc3MmNhNmYxNzNjMWQxMjhkNDczN2Y0MjVkOTc0MzMyZjQ4Y2ZhJm89.png?hotelId=3275749', 'credit':'Airpaz listing for Glamping Sumiran Eco Park & Resort; outdoor night photo', 'source':'https://www.airpaz.com/en/hotel/glamping-kuching.3275749'},
 'pavilion': {'src': 'https://rest.edit.site/filestorage-api-service/50805426217dab25e3cbd8496c0e86ed/2959f-0-a7-a-762-4733-8-f7e-ccc-050-cb-37-eb.JPG', 'credit':'Sumiran official facilities page', 'source':'https://sumiranecocamp.biz.my/facilities-activities/facilities/'},
 'forest': {'src': 'https://sumiranecocamp.biz.my/__static/8eff062ddab16c9e4bba8cc51217ea64/dsc00174%283%29.jpg', 'credit':'Sumiran official facilities page', 'source':'https://sumiranecocamp.biz.my/facilities-activities/facilities/'},
}

class BookingError(ValueError): pass

def check_dates(start, end):
    try:
        a, b = date.fromisoformat(start), date.fromisoformat(end)
    except (TypeError, ValueError):
        raise BookingError('Enter valid check-in and check-out dates.')
    if a < date.today(): raise BookingError('Check-in cannot be in the past.')
    if (a-date.today()).days > 366: raise BookingError('The demo supports reservations up to one year ahead.')
    nights=(b-a).days
    if not 1 <= nights <= 14: raise BookingError('Choose 1 to 14 nights.')
    if any((a+timedelta(days=i)).weekday()==1 for i in range(nights)):
        raise BookingError('The camp is closed on Tuesdays; choose dates that do not include Tuesday.')
    return a,b,nights

def parse_quantities(value, collection, limit):
    if not isinstance(value,dict): raise BookingError('Extras must be a selection of item quantities.')
    result={}
    for key, raw in value.items():
        if key not in collection: raise BookingError('Unknown item: '+str(key))
        if type(raw) is not int or not 0 <= raw <= limit: raise BookingError('Choose a valid quantity (0–'+str(limit)+').')
        if raw: result[key]=raw
    return result

def quote(stay_id, units, guests, start, end, rentals, meals):
    if stay_id not in STAYS: raise BookingError('Select one of the available accommodation types.')
    if type(units) is not int or not 1 <= units <= 10: raise BookingError('Choose 1–10 accommodation units.')
    stay=STAYS[stay_id]
    if type(guests) is not int or not 1 <= guests <= stay.capacity*units: raise BookingError('Guest count exceeds the selected accommodation capacity.')
    _,_,nights=check_dates(start,end)
    rent=parse_quantities(rentals, RENTALS, 20)
    food=parse_quantities(meals, MEALS, 50)
    stay_cost=stay.price_sen*units*nights
    gear_cost=sum(RENTALS[k].price_sen*q*nights for k,q in rent.items())
    meal_cost=sum(MEALS[k].price_sen*q for k,q in food.items())
    return {'nights':nights,'stay_sen':stay_cost,'gear_sen':gear_cost,'meal_sen':meal_cost,'total_sen':stay_cost+gear_cost+meal_cost,'rentals':rent,'meals':food}

def photo_catalog():
    """Verified Sumiran image sources; use local originals only if supplied with permission."""
    picture_dir = Path(__file__).resolve().parent / 'static' / 'assets' / 'pictures'
    result = {}
    for key, record in MEDIA.items():
        item = dict(record)
        item['original_src'] = item['src']
        for extension in ('.jpg','.jpeg','.png','.webp'):
            local = picture_dir / (key + extension)
            if local.is_file() and local.stat().st_size > 0:
                item['src'] = '/static/assets/pictures/' + local.name
                item['is_local'] = True
                break
        else:
            item['is_local'] = False
        result[key] = item
    return result

def catalog():
    return {'stays':[asdict(x) for x in STAYS.values()], 'rentals':[asdict(x) for x in RENTALS.values()], 'meals':[asdict(x) for x in MEALS.values()], 'media':photo_catalog(),
            'notice':'Published accommodation prices are references from the Sumiran website; these are not live rates. Rental/menu rates and demo stock are illustrative. Actual booking and payment must be confirmed directly with the operator.',
            'location':'Jalan Rantau Panjang Off Jalan Batu Kawa, Matang Land District, 93250 Kuching, Sarawak, Malaysia', 'closed_day':'Tuesday'}
