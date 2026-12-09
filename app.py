"""Sumiran NatureStay independent educational prototype web service.
Start: python main.py --lan; payment simulations DO NOT charge real funds.
"""
import argparse, getpass, io, json, mimetypes, os, re, secrets, socket, threading, time, html, urllib.parse, sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from datetime import date, timedelta
from http.cookies import SimpleCookie
import qrcode
from catalog import catalog, quote, STAYS, BookingError
from storage import Repository

try:
    from accommodations import Rooms, Tents
    from booking import Booking
    from payment import BankTransfer, Cash
    from people import Staff, Visitor
    from services import CampActivities, DiningOrder
    _OOP_CLASSES_AVAILABLE = True
except ImportError:
    _OOP_CLASSES_AVAILABLE = False

ROOT=Path(__file__).resolve().parent
DB_FILE=Path(os.environ.get('SUMIRAN_DB',ROOT/'data'/'sumiran.sqlite3'))
REPO=None
SESSIONS={}
SESS_LOCK=threading.Lock()
PUBLIC_URL=None


def lan_ip():
    s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    try:
        s.connect(('1.1.1.1',80))
        return s.getsockname()[0]
    except OSError:return '127.0.0.1'
    finally:s.close()

def public_origin(handler):
    if PUBLIC_URL:return PUBLIC_URL.rstrip('/')
    scheme='https' if handler.headers.get('X-Forwarded-Proto')=='https' else 'http'
    host=handler.headers.get('Host','127.0.0.1:8732')
    if 'localhost' in host or '127.0.0.1' in host or '0.0.0.0' in host:
        host=f'{lan_ip()}:{handler.server.server_port}'
    return f'{scheme}://{host}'

def oop_classes_summary():
    if not _OOP_CLASSES_AVAILABLE:
        return {
            'dna': 'G06-A3B3',
            'connected': False,
            'message': 'One or more OOP modules could not be imported.',
        }

    visitor = Visitor('V001', 'Aiman Hakim', 'aiman.demo@example.com', '0123456789', 2, 'Near trail')
    staff = Staff('S001', 'camp_staff', '1234')
    room = Rooms('R01', 'Air-Conditioned Glamping', 250.0, 2, True)
    tent = Tents('T01', 'Modern Tent', 60.0, 2, 'Modern')
    activity = CampActivities('A01', 'Guided Forest Walk', 25.0, pax_count=2)
    meal = DiningOrder('M01', 'Dinner Set', 'Mi Jawa Sumiran', 14.0, True, pax_count=2)

    booking = Booking(
        booking_id='SUM-OOP01',
        visitor=visitor,
        accommodation=room,
        nights=2,
        guests=2,
        services=[activity, meal],
        rating=5,
        status='CONFIRMED',
    )
    visitor.place_booking(booking)

    subtotal_sen = int(round(booking.calculate_subtotal() * 100))
    transfer = BankTransfer('SUM-OOP01', subtotal_sen, 'TXN998877', rating=5)
    cash = Cash('SUM-OOP02', 12000, 15000, rating=4)

    return {
        'dna': 'G06-A3B3',
        'connected': True,
        'booking_id': booking.booking_id,
        'visitor_name': booking.visitor.full_name,
        'staff_username': staff.username,
        'subtotal_rm': booking.calculate_subtotal(),
        'room_facilities': room.get_facilities(),
        'tent_prep': tent.prepare_unit(),
        'activity_cost_rm': activity.calculate_cost(),
        'meal_cost_rm': meal.calculate_cost(),
        'payments': [transfer.process_payment(), cash.process_payment()],
    }

def public_ticket(d):
    safe=lambda v:html.escape(str(v))
    paid=d['status'] in ('PAID_DIGITAL_DEMO','PAID_COUNTER_DEMO')
    color=('#2D6A4F' if d['validity'] in ('UPCOMING','VALID_TODAY') else '#9B4728')
    image=f'<img class="qr" alt="Booking QR" src="/api/ticket/{safe(d["secret"])}/qr.png">' if paid else '<div class="pending">QR becomes available after demo payment confirmation.</div>'
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Sumiran guest pass</title>
    <style>body{{margin:0;padding:34px 16px;font-family:system-ui;background:linear-gradient(145deg,#0d2b25,#244838);color:#183b30}}article{{max-width:470px;margin:auto;background:#fbf7e9;border-radius:26px;padding:30px;box-shadow:0 18px 58px #0004}}header{{font-family:Georgia,serif;font-size:28px;font-weight:bold}}h1{{font-family:Georgia,serif;margin:22px 0 2px}}p{{line-height:1.5}}.qr{{width:min(100%,300px);display:block;margin:14px auto;border:15px solid white;box-sizing:border-box;border-radius:15px}}.status{{font-weight:800;color:{color};letter-spacing:1px}}.row{{padding:10px 0;border-bottom:1px solid #d7dfd3;display:flex;justify-content:space-between;gap:20px}}.row b{{text-align:right}}.sub{{font-size:13px;color:#60766e}}.pending{{background:#fff0d3;padding:25px;border-radius:15px}}a{{color:#175844}}button{{background:#164d3d;color:white;padding:12px 18px;border:0;border-radius:12px;cursor:pointer}}</style>
    <article><header>🌿 SUMIRAN <span style="font-size:12px;letter-spacing:2px;display:block">NATURESTAY • DEMO GUEST PASS</span></header>
    <h1>Welcome to the outdoors</h1><p>This is a classroom prototype, not an official resort ticket.</p><div class="status">{safe(d['validity'].replace('_',' '))}</div>{image}
    <div class="row"><span>Reference</span><b>{safe(d['reference'])}</b></div><div class="row"><span>Visitor</span><b>{safe(d['name'])}</b></div>
    <div class="row"><span>Ticket</span><b>Guest {d['guest_no']} of {d['guests']}</b></div><div class="row"><span>Stay</span><b>{safe(STAYS[d['stay_id']].name)}</b></div>
    <div class="row"><span>Check-in</span><b>{safe(d['checkin'])}</b></div><div class="row"><span>Check-out</span><b>{safe(d['checkout'])}</b></div>
    <div class="row"><span>Payment</span><b>{safe(d['status'])}</b></div><p class="sub">Staff must sign in to redeem this pass. A screenshot can be used for a booked visitor when the QR link is reachable. A local server requires the phone and computer on the same trusted Wi-Fi.</p>
    <button onclick="window.print()">Print / Save</button> <a href="/">Return to camp site</a></article></html>'''

class Handler(BaseHTTPRequestHandler):
    server_version='SumiranNatureStayDemo/1.0'
    def log_message(self, fmt, *args):pass
    def send_bytes(self,data,mime='application/octet-stream',status=200,cache=False):
        self.send_response(status);self.send_header('Content-Type',mime)
        self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Cache-Control','private, max-age=60' if cache else 'no-store')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        if self.command!='HEAD':self.wfile.write(data)
    def response(self,obj,status=200):self.send_bytes(json.dumps(obj,ensure_ascii=False).encode(),'application/json; charset=utf-8',status)
    def error(self,message,status=400):self.response({'error':message},status)
    def payload(self):
        size=self.headers.get('Content-Length','0')
        if not size.isdigit() or int(size)>65000:raise BookingError('Invalid request size.')
        try:
            data=json.loads(self.rfile.read(int(size)))
            if not isinstance(data,dict):raise ValueError()
            return data
        except (json.JSONDecodeError,ValueError):raise BookingError('Send valid JSON data.')
    def auth(self,admin=False):
        raw=self.headers.get('Authorization','')
        token=raw.removeprefix('Bearer ').strip()
        with SESS_LOCK:
            entry=SESSIONS.get(token)
            if entry and entry['expires']<time.time():
                del SESSIONS[token];entry=None
        if not entry or (admin and entry['role']!='admin'):
            raise PermissionError('Staff access required.' if not admin else 'Administrator access required.')
        return entry
    def do_GET(self):
        try:self.handle_get()
        except BookingError as e:self.error(str(e))
        except PermissionError as e:self.error(str(e),403)
        except Exception as e:self.error('The server could not complete your request.',500)
    def handle_get(self):
        url=urllib.parse.urlsplit(self.path);path=urllib.parse.unquote(url.path)
        if path in ('/','/index.html'):return self.static('index.html')
        if path.startswith('/static/'):return self.static(path[len('/static/'):])
        if path=='/api/catalog':return self.response(catalog())
        if path=='/api/oop-classes':return self.response(oop_classes_summary())
        if path=='/api/connect':return self.response({'url':public_origin(self),'lan_ip':lan_ip(),'note':'A phone must reach this running server on the same trusted Wi-Fi or via public HTTPS.'})
        if path=='/api/connect/qr.png':
            img=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=12,border=4)
            img.add_data(public_origin(self)+'/');img.make(fit=True)
            buffer=io.BytesIO();img.make_image(fill_color='black',back_color='white').save(buffer,'PNG')
            return self.send_bytes(buffer.getvalue(),'image/png')
        if path=='/api/availability':
            qs=urllib.parse.parse_qs(url.query)
            return self.response(REPO.availability(qs.get('checkin',[''])[0],qs.get('checkout',[''])[0]))
        if path.startswith('/ticket/'):
            secret=path[len('/ticket/'):]
            if '/' in secret:return self.error('Unknown ticket.',404)
            d=REPO.ticket(secret)
            if not d:return self.error('Ticket not found.',404)
            return self.send_bytes(public_ticket(d).encode(),'text/html; charset=utf-8')
        m=re.fullmatch(r'/api/ticket/([A-Za-z0-9_-]+)/qr.png',path)
        if m:
            d=REPO.ticket(m.group(1))
            if not d:return self.error('Ticket not found.',404)
            if d['status'] not in ('PAID_DIGITAL_DEMO','PAID_COUNTER_DEMO'):return self.error('Confirm payment before a QR is issued.',403)
            img=qrcode.QRCode(version=None,error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=12,border=4)
            img.add_data(public_origin(self)+'/ticket/'+m.group(1));img.make(fit=True)
            buffer=io.BytesIO();img.make_image(fill_color='black',back_color='white').save(buffer,'PNG')
            return self.send_bytes(buffer.getvalue(),'image/png')
        m=re.fullmatch(r'/api/ticket/([A-Za-z0-9_-]+)',path)
        if m:
            d=REPO.ticket(m.group(1))
            if not d:return self.error('Ticket not found.',404)
            d.pop('secret',None);return self.response(d)
        if path=='/api/staff/dashboard':
            self.auth()
            return self.response(REPO.dashboard())
        return self.error('Page not found.',404)
    def static(self,relative):
        clean=Path(relative)
        root=ROOT/'static';target=(root/clean).resolve()
        if not target.is_relative_to(root.resolve()) or not target.is_file():return self.error('File not found.',404)
        mime,_=mimetypes.guess_type(str(target))
        return self.send_bytes(target.read_bytes(),mime or 'application/octet-stream',cache=True)
    def do_POST(self):
        try:self.handle_post()
        except BookingError as e:self.error(str(e))
        except PermissionError as e:self.error(str(e),403)
        except sqlite3.OperationalError:self.error('The booking server is busy. Try again.',503)
        except Exception as e:self.error('The server could not complete the request.',500)
    def handle_post(self):
        path=urllib.parse.urlsplit(self.path).path;data=self.payload()
        if path=='/api/quote':
            res=quote(data.get('stay_id'),data.get('units'),data.get('guests'),data.get('checkin'),data.get('checkout'),data.get('rentals',{}),data.get('meals',{}))
            return self.response(res)
        if path=='/api/book':return self.response(REPO.create_booking(data),201)
        if path=='/api/pay-demo':return self.response(REPO.demo_pay(str(data.get('reference',''))))
        if path=='/api/lookup':
            b=REPO.lookup(str(data.get('reference','')).strip().upper(),str(data.get('last4','')).strip())
            b.pop('phone',None);return self.response(b)
        if path=='/api/login':
            user=REPO.login(str(data.get('username','')),str(data.get('password','')))
            if not user:return self.error('Invalid username or password.',401)
            token=secrets.token_urlsafe(32)
            with SESS_LOCK:SESSIONS[token]={**user,'expires':time.time()+8*3600}
            return self.response({'token':token,**user})
        if path=='/api/staff/counter-pay':
            user=self.auth();return self.response(REPO.counter_pay(str(data.get('reference','')),user['username']))
        if path=='/api/staff/redeem':
            user=self.auth();secret=str(data.get('secret','')).strip()
            if '/ticket/' in secret:secret=secret.rsplit('/ticket/',1)[-1].split('?')[0].split('/')[0]
            return self.response(REPO.redeem(secret,user['username']))
        if path=='/api/admin/cancel':
            user=self.auth(admin=True);REPO.cancel(str(data.get('reference','')),user['username']);return self.response({'status':'CANCELLED'})
        return self.error('Unknown action.',404)

def main():
    import sqlite3
    global REPO,PUBLIC_URL
    parser=argparse.ArgumentParser(description='Sumiran NatureStay classroom booking demo')
    parser.add_argument('--lan',action='store_true',help='Listen on local Wi-Fi')
    parser.add_argument('--no-browser',action='store_true',help='Do not automatically open the browser (useful for Jupyter)')
    parser.add_argument('--port',type=int,default=8732)
    parser.add_argument('--public-url',help='Public HTTPS origin for hosted QR links')
    parser.add_argument('--setup-admin',action='store_true')
    parser.add_argument('--setup-staff',action='store_true')
    args=parser.parse_args()
    REPO=Repository(DB_FILE)
    if args.setup_admin or args.setup_staff:
        role='admin' if args.setup_admin else 'staff'
        username=input(f'Choose {role} username: ').strip()
        pw=getpass.getpass('Password (at least 12 characters): ')
        REPO.setup_user(username,pw,role)
        print('Credential saved locally; do not commit the database to source control.')
        return
    if args.public_url and not args.public_url.startswith('https://'):
        parser.error('--public-url should be a public HTTPS address')
    PUBLIC_URL=args.public_url
    addr='0.0.0.0' if args.lan else '127.0.0.1'
    server=ThreadingHTTPServer((addr,args.port),Handler)
    print('SUMIRAN NatureStay • Educational booking and simulated payments')
    print(f'Computer: http://127.0.0.1:{server.server_port}')
    if args.lan:print(f'Phone on the same trusted Wi-Fi: http://{lan_ip()}:{server.server_port}')
    print('Press Ctrl+C to stop')
    if not args.no_browser:
        def open_local_browser():
            import webbrowser, shutil, subprocess
            url=f'http://127.0.0.1:{server.server_port}'
            # Prefer Chrome when installed; use the system default browser otherwise.
            paths=[]
            if os.name=='nt':
                for env in ('PROGRAMFILES','PROGRAMFILES(X86)','LOCALAPPDATA'):
                    root=os.environ.get(env,'')
                    if root:paths.append(Path(root)/'Google'/'Chrome'/'Application'/'chrome.exe')
            elif os.name=='posix':
                paths.append(Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'))
                for command in ('google-chrome','google-chrome-stable','chromium','chromium-browser'):
                    found=shutil.which(command)
                    if found:paths.append(Path(found))
            for exe in paths:
                if exe.is_file():
                    try:
                        subprocess.Popen([str(exe),url],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                        return
                    except OSError:pass
            try:webbrowser.open(url,new=2)
            except Exception:pass
        launcher=threading.Timer(0.8,open_local_browser);launcher.daemon=True;launcher.start()
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()

if __name__=='__main__':
    import sqlite3
    main()
