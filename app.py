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
from exceptions import SumiranG06Error
import tour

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
LAN_HOST=None


def lan_ip():
    if LAN_HOST:return LAN_HOST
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
    if host.startswith('127.') or host.startswith('localhost'):
        raise BookingError('No reachable LAN address detected. Connect to Wi-Fi and restart with --lan --lan-host YOUR_LAPTOP_IP.')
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

def scan_token(value):
    value=str(value).strip()
    if '/ticket/' in value:value=value.rsplit('/ticket/',1)[-1].split('?')[0].split('#')[0].strip('/')
    if not re.fullmatch(r'[A-Za-z0-9_-]{10,100}',value):raise BookingError('Enter a valid ticket link or scan token.')
    return value

STATUS_LABELS={'PAID_DIGITAL_DEMO':'Paid · digital simulation','PAID_COUNTER_DEMO':'Paid · counter simulation','AWAITING_COUNTER_PAYMENT':'Awaiting counter payment','AWAITING_DEMO_PAYMENT':'Awaiting digital payment','CANCELLED':'Cancelled','VALID_TODAY':'Valid for entry today','UPCOMING':'Upcoming stay','EXPIRED':'Expired','ALREADY_USED':'Checked in / admission recorded','PAYMENT_REQUIRED':'Payment required'}

def pass_layout(title,body):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)} | Sumiran</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#e9eee6;color:#18382e;font-family:system-ui,Arial,sans-serif;padding:24px 14px}}main{{max-width:540px;margin:auto;background:#fffdf7;border:1px solid #d3dcd0;border-radius:24px;overflow:hidden;box-shadow:0 12px 36px #18382e18}}header{{background:#173d31;color:#fff;padding:26px}}header small{{display:block;color:#e8ce91;letter-spacing:2px;font-size:11px}}header strong{{font-size:24px}}section{{padding:24px}}h1{{font:700 30px/1.1 Georgia,serif;margin:0 0 12px}}p{{line-height:1.6}}.state{{background:#e8efe1;border:1px solid #cad8c4;border-radius:12px;padding:13px;font-weight:700}}.row{{display:grid;grid-template-columns:minmax(92px,.8fr) minmax(0,1.2fr);gap:12px;border-bottom:1px solid #e1e5db;padding:11px 0;font-size:14px}}.row b{{text-align:right;overflow-wrap:anywhere}}.qr{{display:block;width:min(100%,240px);margin:18px auto;border:10px solid white}}.actions{{display:grid;gap:10px;margin-top:22px}}a,button{{font:700 15px system-ui;text-align:center;display:block;background:#173d31;color:white;border:0;padding:14px;border-radius:12px;text-decoration:none;cursor:pointer}}.secondary{{background:#eef1e9;color:#18382e;border:1px solid #c7d5c5}}.fine{{font-size:12px;color:#5e7064}}@media print{{body{{padding:0;background:white}}main{{box-shadow:none;border:0}}.actions{{display:none}}}} </style></head><body><main><header><small>NATURESTAY · CLASSROOM DEMO</small><strong>SUMIRAN / Guest services</strong></header><section>{body}<p class="fine">Independent student prototype. No real payment or official admission. Local QR links require the running laptop and phone to share a reachable Wi-Fi network.</p></section></main></body></html>'''

def ticket_rows(d):
    safe=lambda v:html.escape(str(v))
    rows=[('Booking',d['reference']),('Visitor',d['name']),('Guest pass',f"{d['guest_no']} of {d['guests']}"),('Accommodation',STAYS[d['stay_id']].name),('Check-in',d['checkin']),('Check-out',d['checkout']),('Payment',STATUS_LABELS.get(d['status'],d['status'])),('Booking total',f"RM {d['total_sen']/100:.2f}")]
    if d.get('used_at'):rows.extend([('Admission recorded (UTC)',d['used_at']),('Recorded by',d['used_by'])])
    return ''.join(f'<div class="row"><span>{safe(k)}</span><b>{safe(v)}</b></div>' for k,v in rows)

def public_ticket(d):
    token=html.escape(d['secret']);paid=d['status'] in ('PAID_DIGITAL_DEMO','PAID_COUNTER_DEMO')
    qr=f'<img class="qr" src="/api/ticket/{token}/qr.png" alt="Guest pass QR code">' if paid else '<p>QR available after payment confirmation.</p>'
    receipt=f'<a class="secondary" href="/receipt/{token}">View / print receipt</a>' if paid else ''
    return pass_layout('Guest pass',f'<h1>Digital guest pass</h1><div class="state">{html.escape(STATUS_LABELS.get(d["validity"],d["validity"]))}</div>{qr}{ticket_rows(d)}<div class="actions"><a href="/?scan={token}">Staff: verify & record admission</a>{receipt}<button class="secondary" onclick="location.reload()">Refresh live status</button><a class="secondary" href="/">Return to booking website</a></div>')

def receipt_page(d):
    heading='Admission receipt' if d.get('used_at') else 'Booking payment receipt'
    return pass_layout(heading,f'<h1>{heading}</h1><div class="state">{html.escape(STATUS_LABELS.get(d["validity"],d["validity"]))}</div><p>Booking total is for the whole reservation, not an additional charge for this guest.</p>{ticket_rows(d)}<div class="actions"><a href="/receipt/{html.escape(d["secret"])}/download.pdf">Download receipt PDF</a><button class="secondary" onclick="window.print()">Print receipt</button><a class="secondary" href="/ticket/{html.escape(d["secret"])}">Return to guest pass</a></div>')

def receipt_pdf(d, origin):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A5
    buffer=io.BytesIO(); forest=colors.HexColor('#173d31'); gold=colors.HexColor('#e9cc8c')
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='ReceiptTitle',fontName='Helvetica-Bold',fontSize=24,leading=27,textColor=forest,spaceAfter=10))
    styles.add(ParagraphStyle(name='ReceiptBody',fontName='Helvetica',fontSize=10,leading=14,textColor=forest))
    styles.add(ParagraphStyle(name='ReceiptSmall',fontName='Helvetica',fontSize=8,leading=11,textColor=forest))
    body=styles['ReceiptBody']; small=styles['ReceiptSmall']
    def p(v,style=body):return Paragraph(html.escape(str(v)),style)
    header=Table([[p('SUMIRAN / NATURESTAY',ParagraphStyle('Brand',fontName='Helvetica-Bold',fontSize=14,leading=18,textColor=colors.white)),p('DEMO',ParagraphStyle('Tag',fontName='Helvetica-Bold',fontSize=10,leading=14,textColor=gold))]],colWidths=[270,65]);header.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),forest),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),13),('BOTTOMPADDING',(0,0),(-1,-1),13)]))
    title='Admission receipt' if d.get('used_at') else 'Booking payment receipt'
    rows=[('Reference',d['reference']),('Visitor',d['name']),('Guest pass',f"{d['guest_no']} of {d['guests']}"),('Accommodation',STAYS[d['stay_id']].name),('Check-in / out',f"{d['checkin']} / {d['checkout']}"),('Payment',STATUS_LABELS.get(d['status'],d['status'])),('Booking total',f"RM {d['total_sen']/100:.2f}"),('Pass status',STATUS_LABELS.get(d['validity'],d['validity']))]
    if d.get('used_at'):rows += [('Recorded (UTC)',d['used_at']),('Staff',d['used_by'])]
    table=Table([[p(k,small),p(v)] for k,v in rows],colWidths=[105,230]);table.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,-1),.5,colors.HexColor('#d6dfd1')),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
    qr=io.BytesIO();qrcode.make(origin+'/ticket/'+d['secret']).save(qr,'PNG');qr.seek(0)
    story=[header,Spacer(1,14),p(title,styles['ReceiptTitle']),table,Spacer(1,10),Image(qr,width=94,height=94),p('Scan to verify the live guest pass on the same reachable Wi-Fi.',small),Spacer(1,7),p('Booking total is for the entire reservation. Classroom simulation only; no real payment or official admission.',small)]
    SimpleDocTemplate(buffer,pagesize=A5,leftMargin=42,rightMargin=42,topMargin=28,bottomMargin=28,title=title).build(story)
    return buffer.getvalue()

def booking_list_pdf(rows, actor):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, LongTable
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from datetime import datetime, timezone
    buffer=io.BytesIO(); forest=colors.HexColor('#173d31'); muted=colors.HexColor('#53665d')
    page=landscape(A4); width=page[0]-72
    normal=ParagraphStyle('ReportCell',fontName='Helvetica',fontSize=8.5,leading=11,textColor=forest,splitLongWords=True)
    small=ParagraphStyle('ReportSmall',parent=normal,fontSize=9,leading=13,textColor=muted)
    head=ParagraphStyle('ReportHead',parent=normal,fontName='Helvetica-Bold',textColor=colors.white)
    title=ParagraphStyle('ReportTitle',fontName='Helvetica-Bold',fontSize=25,leading=30,textColor=forest)
    brand=ParagraphStyle('ReportBrand',parent=head,fontSize=13,leading=17)
    def p(value,style=normal):return Paragraph(html.escape(str(value)),style)
    stamp=datetime.now(timezone(timedelta(hours=8))).strftime('%d %b %Y, %H:%M MYT')
    banner=Table([[p('SUMIRAN  /  NATURESTAY',brand),p('RECEPTION RECORDS',head)]],colWidths=[width*.72,width*.28])
    banner.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),forest),('TOPPADDING',(0,0),(-1,-1),11),('BOTTOMPADDING',(0,0),(-1,-1),11)]))
    paid=sum(r['total_sen'] for r in rows if r['status'].startswith('PAID_'))
    active=[r for r in rows if r['status']!='CANCELLED']
    story=[banner,Spacer(1,14),p('Customer booking list',title),Spacer(1,5),p(f'Exported {stamp} | By {actor["username"]} ({actor["role"]}) | All reservations, including cancelled and unpaid.',small),Spacer(1,10)]
    summary=Table([[p(f'{len(rows)} reservations'),p(f'{len(active)} active bookings'),p(f'{sum(r["admitted"] for r in rows)} admissions recorded'),p(f'RM {paid/100:,.2f} paid (demo)')]],colWidths=[width/4]*4)
    summary.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#edf2e9')),('TOPPADDING',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),10)]));story.extend([summary,Spacer(1,13)])
    headings=['Reference','Customer / contact','Check-in / out','Accommodation','Units / guests','Admitted','Total (RM)','Booking / payment status']
    data=[[p(v,head) for v in headings]]
    for r in rows:
        stay=STAYS.get(r['stay_id']);name=stay.name if stay else r['stay_id']
        data.append([p(r['reference']),Paragraph(html.escape(r['name'])+'<br/>'+html.escape(r['phone']),normal),Paragraph(html.escape(r['checkin'])+'<br/>'+html.escape(r['checkout']),normal),p(name),p(f'{r["units"]} / {r["guests"]}'),p(f'{r["admitted"]} / {r["guests"]}'),p(f'{r["total_sen"]/100:,.2f}'),p(STATUS_LABELS.get(r['status'],r['status']))])
    if not rows:data.append([p('No customer bookings found.')]+[p('') for _ in range(7)])
    fractions=[.135,.175,.125,.15,.09,.075,.09,.16]
    table=LongTable(data,colWidths=[width*x for x in fractions],repeatRows=1,hAlign='LEFT',splitByRow=1)
    table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),forest),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f3f6f1')]),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,0),(-1,0),1,forest)]))
    story.append(table)
    def footer(c,doc):
        c.setStrokeColor(colors.HexColor('#d8dfd4'));c.line(36,30,page[0]-36,30);c.setFont('Helvetica',8);c.setFillColor(muted);c.drawString(36,18,'Internal reception record | Classroom simulation | Contains customer contact details');c.drawRightString(page[0]-36,18,f'Page {doc.page}')
    SimpleDocTemplate(buffer,pagesize=page,leftMargin=30,rightMargin=30,topMargin=32,bottomMargin=44,title='Sumiran customer booking list').build(story,onFirstPage=footer,onLaterPages=footer)
    return buffer.getvalue()

class Handler(BaseHTTPRequestHandler):
    server_version='SumiranNatureStayDemo/1.0'
    def log_message(self, fmt, *args):pass
    def send_bytes(self,data,mime='application/octet-stream',status=200,cache=False,filename=None):
        self.send_response(status);self.send_header('Content-Type',mime)
        self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Cache-Control','private, max-age=60' if cache else 'no-store')
        if filename:self.send_header('Content-Disposition',f'attachment; filename="{filename}"')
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
        except (BookingError, SumiranG06Error) as e:self.error(str(e))
        except PermissionError as e:self.error(str(e),403)
        except Exception as e:self.error('The server could not complete your request.',500)
    def handle_get(self):
        url=urllib.parse.urlsplit(self.path);path=urllib.parse.unquote(url.path)
        if path in ('/','/index.html'):return self.static('index.html')
        if path.startswith('/static/'):return self.static(path[len('/static/'):])
        if path=='/api/catalog':return self.response(catalog())
        if path=='/api/oop-classes':return self.response(oop_classes_summary())
        if path=='/api/tour':return self.response(tour.overview())
        match=re.fullmatch(r'/api/tour/(10|[1-9])',path)
        if match:return self.response(tour.lesson(int(match.group(1))))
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
        m=re.fullmatch(r'/receipt/([A-Za-z0-9_-]+)/download.pdf',path)
        if m:
            d=REPO.ticket(m.group(1))
            if not d:return self.error('Ticket not found.',404)
            if d['status'] not in ('PAID_DIGITAL_DEMO','PAID_COUNTER_DEMO'):return self.error('Payment has not been confirmed.',403)
            return self.send_bytes(receipt_pdf(d,public_origin(self)),'application/pdf')
        m=re.fullmatch(r'/receipt/([A-Za-z0-9_-]+)',path)
        if m:
            d=REPO.ticket(m.group(1))
            if not d:return self.error('Ticket not found.',404)
            if d['status'] not in ('PAID_DIGITAL_DEMO','PAID_COUNTER_DEMO'):return self.error('Payment has not been confirmed.',403)
            return self.send_bytes(receipt_page(d).encode(),'text/html; charset=utf-8')
        if path=='/api/staff/bookings.pdf':
            user=self.auth()
            return self.send_bytes(booking_list_pdf(REPO.booking_report(),user),'application/pdf',filename='Sumiran_Customer_Bookings.pdf')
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
        except (BookingError, SumiranG06Error) as e:self.error(str(e))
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
        if path=='/api/staff/inspect':
            self.auth();secret=scan_token(data.get('secret',''));d=REPO.ticket(secret)
            if not d:return self.error('Unknown ticket QR code.',404)
            return self.response(d)
        if path=='/api/staff/redeem':
            user=self.auth();secret=scan_token(data.get('secret',''))
            return self.response(REPO.redeem(secret,user['username']))
        if path=='/api/admin/cancel':
            user=self.auth(admin=True);REPO.cancel(str(data.get('reference','')),user['username']);return self.response({'status':'CANCELLED'})
        return self.error('Unknown action.',404)

def main():
    import sqlite3
    global REPO,PUBLIC_URL,LAN_HOST
    parser=argparse.ArgumentParser(description='Sumiran NatureStay classroom booking demo')
    parser.add_argument('--lan',action='store_true',help='Listen on local Wi-Fi')
    parser.add_argument('--no-browser',action='store_true',help='Do not automatically open the browser (useful for Jupyter)')
    parser.add_argument('--port',type=int,default=8732)
    parser.add_argument('--lan-host',help='Override detected LAN IPv4 address, e.g. 192.168.1.20')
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
    if args.lan_host:
        import ipaddress
        try:
            ip=ipaddress.IPv4Address(args.lan_host)
            if ip.is_loopback or ip.is_unspecified:raise ValueError()
        except ValueError:parser.error('--lan-host must be a reachable LAN IPv4 address')
        LAN_HOST=str(ip)
    REPO.seed_demo_accounts()
    addr='0.0.0.0' if args.lan else '127.0.0.1'
    server=ThreadingHTTPServer((addr,args.port),Handler)
    print('SUMIRAN NatureStay • Educational booking and simulated payments')
    print(f'Computer: http://127.0.0.1:{server.server_port}')
    if args.lan:print(f'Phone on the same trusted Wi-Fi: http://{lan_ip()}:{server.server_port}')
    print('Classroom accounts: admin / 1234, staff / 1234. Trusted Wi-Fi only.')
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
