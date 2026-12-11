"""Read-only, allowlisted source tour with live classroom examples."""
import ast
from pathlib import Path
from accommodations import Rooms, Tents
from booking import Booking
from people import Visitor
from payment import BankTransfer, Cash
from exceptions import InvalidBookingInputError
ROOT=Path(__file__).resolve().parent
MODULES=['accommodations.py','booking.py','payment.py','people.py','services.py','exceptions.py','catalog.py','storage.py','app.py','menu.py','main.py','tour.py','static/app.js']

def extract(file, symbol):
    lines=(ROOT/file).read_text(encoding='utf-8').splitlines()
    if file.endswith('.js'):
        start=next(i for i,l in enumerate(lines) if l.startswith('function '+symbol+'('))
        end=next((i for i in range(start+1,len(lines)) if lines[i].startswith(('function ','async function ','const ','document.'))),len(lines))
        return {'file':file,'start':start+1,'end':end,'code':'\n'.join(lines[start:end])}
    tree=ast.parse('\n'.join(lines)); node=tree
    for part in symbol.split('.'):
        matches=[n for n in node.body if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==part]
        node=matches[0]
    start=min([node.lineno]+[d.lineno for d in getattr(node,'decorator_list',[])])
    end=node.end_lineno
    # Include a property's setter when it is declared immediately after its getter.
    if not isinstance(node,ast.ClassDef) and len(matches)>1:end=matches[-1].end_lineno
    return {'file':file,'start':start,'end':end,'code':'\n'.join(lines[start-1:end])}

SPEC=[
('Classes & objects','A class defines a blueprint; an object is an instance with its own state.','The booking flow creates Visitor, Rooms/Tents and Booking objects; catalog objects and Repository support the running website. CampActivities is a teaching example, not a selectable activity in checkout.','plan',[('people.py','Visitor'),('storage.py','Repository.create_booking'),('catalog.py','Stay')]),
('Constructors','A constructor initializes a new object; dataclasses generate __init__ and can validate in __post_init__.','Room constructors set the rate and capacity; Booking validates nights, guest count and reference.','plan',[('accommodations.py','Accommodation.__init__'),('booking.py','Booking.__post_init__')]),
('Encapsulation','Properties control access to internal attributes and validate changes.','Accommodation.price uses a setter; invalid rates are rejected before a calculation. The repository also protects stock through transactional writes.','stays',[('accommodations.py','Accommodation.price'),('people.py','Visitor.group_size')]),
('Abstraction','Abstract base classes specify required behaviour while subclasses implement the details.','Accommodation defines calculate_cost and prepare_unit; Payment defines process_payment.','stays',[('accommodations.py','Accommodation.calculate_cost'),('payment.py','Payment.process_payment')]),
('Inheritance','A subclass extends a parent class and reuses its implementation.','Rooms and Tents inherit Accommodation; Cash and BankTransfer inherit Payment.','stays',[('accommodations.py','Rooms'),('accommodations.py','Tents'),('payment.py','Cash')]),
('Polymorphism','The same method call can execute different implementations depending on the object.','The quote uses accommodation.calculate_cost; room and tent preparation differs. Payment confirmation invokes the appropriate payment subclass.','plan',[('accommodations.py','Rooms.prepare_unit'),('accommodations.py','Tents.prepare_unit'),('payment.py','BankTransfer.process_payment'),('payment.py','Cash.process_payment')]),
('Class & static methods','A class method receives cls and can construct instances; a static method does not require self or cls.','Booking.from_raw_input constructs a booking; validate_booking_id normalizes its reference.','plan',[('booking.py','Booking.from_raw_input'),('booking.py','Booking.validate_booking_id')]),
('Exception handling','Raise meaningful errors and catch them at the application boundary.','Invalid rates and duplicate ticket scans are rejected; the server returns a readable error instead of crashing.','staff',[('storage.py','Repository.redeem'),('app.py','Handler.do_POST')]),
('GUI & system mapping','User controls call backend routes which invoke Python objects and update the database.','The reservation form, QR page and staff scan workflow are connected to the same repository.','wallet',[('static/app.js','bookingData'),('app.py','Handler.handle_post')]),
('Code organisation','Separate responsibilities into modules, keeping business rules, storage and presentation distinct.','The notebook starts main.py; catalog, domain classes, repository, HTTP handlers and static assets each serve a different purpose.','home',[('storage.py','Repository.__init__'),('app.py','Handler.static')])]

def inventory():
    result=[]
    for file in MODULES:
        if not file.endswith('.py'):continue
        for n in ast.parse((ROOT/file).read_text(encoding='utf-8')).body:
            if isinstance(n,ast.ClassDef):
                result.append({'name':n.name,'file':file,'line':n.lineno,'bases':[ast.unparse(b) for b in n.bases],'kind':'exception' if n.name.endswith('Error') else 'infrastructure' if file in ('storage.py','app.py') else 'domain/catalog','methods':[m.name for m in n.body if isinstance(m,ast.FunctionDef)]})
    return result

def overview():
    classes=inventory()
    return {'classes':classes,'count':len(classes),'domain_count':sum(c['kind']=='domain/catalog' for c in classes),'requirements':[{'id':i+1,'title':s[0]} for i,s in enumerate(SPEC)],'modules':MODULES}

def demo(i):
    room=Rooms('R01','Room',160,2,True);tent=Tents('T01','Modern tent',60,2,'Modern');visitor=Visitor('V01','Demo Guest','','0123456789',2,'')
    if i==1:return f'{type(room).__name__} object: {room.base_name}; {type(visitor).__name__} object: {visitor.full_name}'
    if i==2:return f'Room ID = {room.unit_id}; price = RM {room.price:.2f}; capacity = {room.max_capacity}'
    if i==3:
        try:room.price=-1
        except InvalidBookingInputError as e:return f'Invalid update blocked: {e}\nStored rate remains RM {room.price:.2f}'
    if i==4:return f'Both implement calculate_cost(2): room RM {room.calculate_cost(2):.2f}, tent RM {tent.calculate_cost(2):.2f}'
    if i==5:return f'Rooms bases: {Rooms.__bases__[0].__name__}; Tents bases: {Tents.__bases__[0].__name__}'
    if i==6:return '\n'.join(x.prepare_unit() for x in (room,tent))+'\n'+str(BankTransfer('DEMO',10000,'SIM').process_payment())+'\n'+str(Cash('DEMO',10000,10000).process_payment())
    if i==7:
        b=Booking.from_raw_input(' sum-demo ',visitor,room,'2','2');return f'Normalized reference: {b.booking_id}; nights: {b.nights}; subtotal RM {b.calculate_subtotal():.2f}'
    if i==8:
        try:Booking.from_raw_input('DEMO',visitor,room,'abc','2')
        except InvalidBookingInputError as e:return f'Caught {type(e).__name__}: {e}'
    if i==9:return 'Live workflow: use the related page to submit a reservation, then open My QR Pass. No real reservation is made by this example.'
    return f'{len(inventory())} class declarations discovered across {len(MODULES)} allowlisted source files. See the inventory below.'

MAPPED_CLASSES=[
 ['Visitor','Booking','Rooms','Tents','Stay','Extra','Repository'],
 ['Accommodation','Rooms','Tents','Booking','Visitor'],
 ['Accommodation','Visitor','Payment','DiningOrder'],
 ['Accommodation','Payment'],
 ['Accommodation','Rooms','Tents','Payment','BankTransfer','Cash'],
 ['Rooms','Tents','BankTransfer','Cash'],
 ['Booking','Repository'],
 ['BookingError','SumiranG06Error','InvalidBookingInputError','BookingConflictError','Repository','Handler'],
 ['Handler','Repository','Booking','Visitor'],
 ['Handler','Repository','ClosingConnection','Stay','Extra','Booking']]

def lesson(i):
    title,definition,application,page,refs=SPEC[i-1]
    return {'id':i,'title':title,'definition':definition,'application':application,'page':page,'mapped_classes':MAPPED_CLASSES[i-1],'sources':[extract(*r) for r in refs],'output':demo(i)}
