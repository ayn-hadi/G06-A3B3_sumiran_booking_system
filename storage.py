"""SQLite reservation, stock, counter-payment and QR gate service.
Payments are simulated; no real money is processed by the application.
"""
import os, sqlite3, hashlib, hmac, secrets, json, time
from pathlib import Path
from datetime import date, timedelta
from catalog import STAYS, RENTALS, MEALS, BookingError, quote

class ClosingConnection(sqlite3.Connection):
    # sqlite context managers commit/rollback but normally do NOT close.
    def __exit__(self, exc_type, exc_value, traceback):
        try:
            return super().__exit__(exc_type, exc_value, traceback)
        finally:
            self.close()

class Repository:
    def __init__(self, path):
        self.path=Path(path)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        self.init()
    def conn(self):
        conn=sqlite3.connect(str(self.path), timeout=20,isolation_level=None,factory=ClosingConnection)
        conn.row_factory=sqlite3.Row
        conn.execute('PRAGMA busy_timeout=20000')
        conn.execute('PRAGMA foreign_keys=ON')
        return conn
    def init(self):
        with self.conn() as c:
            c.execute('PRAGMA journal_mode=WAL')
            c.executescript('''
                CREATE TABLE IF NOT EXISTS users(
                    id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL,
                    salt TEXT NOT NULL, password_hash TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('staff','admin'))
                );
                CREATE TABLE IF NOT EXISTS bookings(
                    id INTEGER PRIMARY KEY, reference TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL, phone TEXT NOT NULL,
                    checkin TEXT NOT NULL, checkout TEXT NOT NULL,
                    stay_id TEXT NOT NULL, units INTEGER NOT NULL, guests INTEGER NOT NULL,
                    rentals_json TEXT NOT NULL, meals_json TEXT NOT NULL,
                    total_sen INTEGER NOT NULL, payment_mode TEXT NOT NULL,
                    status TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS tickets(
                    id INTEGER PRIMARY KEY, booking_id INTEGER NOT NULL REFERENCES bookings(id),
                    secret TEXT UNIQUE NOT NULL, guest_no INTEGER NOT NULL, used_at TEXT,
                    used_by TEXT, UNIQUE(booking_id,guest_no)
                );
                CREATE TABLE IF NOT EXISTS audits(
                    id INTEGER PRIMARY KEY, kind TEXT NOT NULL, reference TEXT NOT NULL,
                    username TEXT, detail TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );
            ''')
    @staticmethod
    def _hash(password, salt):
        return hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),320000).hex()
    def setup_user(self, username, password, role):
        if role not in ('staff','admin'): raise BookingError('Invalid staff role')
        if not (3<=len(username)<=50 and username.replace('_','').isalnum()): raise BookingError('Username must contain 3–50 letters, numbers or underscores.')
        if len(password)<12: raise BookingError('Password must be at least 12 characters.')
        salt=secrets.token_hex(16);digest=self._hash(password,salt)
        with self.conn() as c:
            c.execute('INSERT INTO users(username,salt,password_hash,role) VALUES(?,?,?,?) ON CONFLICT(username) DO UPDATE SET salt=excluded.salt,password_hash=excluded.password_hash,role=excluded.role', (username,salt,digest,role))
    def seed_demo_accounts(self):
        # Reserved classroom identities always match the displayed credentials.
        # Other accounts, bookings, tickets and audit records are preserved.
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE')
            for username,role in [('admin','admin'),('staff','staff')]:
                existing=c.execute('SELECT salt,password_hash,role FROM users WHERE username=?',(username,)).fetchone()
                if existing and existing['role']==role:
                    try:
                        if hmac.compare_digest(self._hash('1234',existing['salt']),existing['password_hash']):continue
                    except (ValueError,TypeError):pass
                salt=secrets.token_hex(16)
                c.execute('INSERT INTO users(username,salt,password_hash,role) VALUES(?,?,?,?) ON CONFLICT(username) DO UPDATE SET salt=excluded.salt,password_hash=excluded.password_hash,role=excluded.role',(username,salt,self._hash('1234',salt),role))
    def login(self,username,password):
        username=username.strip()
        if username.lower() in ('admin','staff'):
            username=username.lower()
            password=password.strip()
        with self.conn() as c:
            r=c.execute('SELECT * FROM users WHERE username=?',(username,)).fetchone()
        if not r:return None
        if not hmac.compare_digest(self._hash(password,r['salt']),r['password_hash']):return None
        return {'username':r['username'],'role':r['role']}
    def booking_report(self):
        # One record per reservation, without the dashboard's 150-row cap.
        with self.conn() as c:
            return [dict(r) for r in c.execute("""SELECT b.reference,b.name,b.phone,b.checkin,b.checkout,b.stay_id,b.units,b.guests,b.total_sen,b.status,b.created_at,
                (SELECT COUNT(*) FROM tickets t WHERE t.booking_id=b.id AND t.used_at IS NOT NULL) AS admitted
                FROM bookings b ORDER BY b.checkin DESC,b.id DESC""")]
    def availability(self,start,end):
        # Report the minimum remaining stock across *each* night in the visit.
        from catalog import check_dates
        a,b,nights=check_dates(start,end)
        with self.conn() as c:
            rows=c.execute("SELECT stay_id,units,rentals_json,checkin,checkout FROM bookings WHERE status!='CANCELLED' AND checkin<? AND checkout>?",(end,start)).fetchall()
        totals={key:STAYS[key].inventory for key in STAYS}
        gear={key:RENTALS[key].inventory for key in RENTALS}
        for i in range(nights):
            night=(a+timedelta(days=i)).isoformat()
            counts={key:0 for key in STAYS};used={key:0 for key in RENTALS}
            for r in rows:
                if r['checkin']<=night<r['checkout']:
                    counts[r['stay_id']]+=r['units']
                    for key,n in json.loads(r['rentals_json']).items():used[key]+=n
            for key in STAYS:totals[key]=min(totals[key],max(0,STAYS[key].inventory-counts[key]))
            for key in RENTALS:gear[key]=min(gear[key],max(0,RENTALS[key].inventory-used[key]))
        return {'stays':totals,'rentals':gear}
    def create_booking(self,payload):
        name=str(payload.get('name','')).strip();phone=str(payload.get('phone','')).strip()
        if not 2<=len(name)<=90:raise BookingError('Enter the guest name (2–90 characters).')
        if not (7<=len(phone)<=24 and all(v in '+- ()0123456789' for v in phone) and sum(ch.isdigit() for ch in phone)>=7):raise BookingError('Enter a valid contact number.')
        pay=payload.get('payment_mode')
        if pay not in ('digital_demo','counter'):raise BookingError('Choose digital demo or pay at counter.')
        sid=payload.get('stay_id');units=payload.get('units');guests=payload.get('guests')
        start=payload.get('checkin');end=payload.get('checkout')
        price=quote(sid,units,guests,start,end,payload.get('rentals',{}),payload.get('meals',{}))
        reference='SUM-'+secrets.token_hex(5).upper()
        from people import Visitor
        from accommodations import Rooms,Tents
        from booking import Booking
        item=STAYS[sid]
        accommodation=Rooms(sid,item.name,item.price_sen/100,item.capacity,True) if sid in ('glamp','room','hostel') else Tents(sid,item.name,item.price_sen/100,item.capacity,item.tag)
        visitor=Visitor(reference,name,'',phone,guests,'')
        booking=Booking(reference,visitor,accommodation,price['nights'],guests)
        visitor.place_booking(booking)
        reference=booking.booking_id;name=booking.visitor.full_name
        status='AWAITING_DEMO_PAYMENT' if pay=='digital_demo' else 'AWAITING_COUNTER_PAYMENT'
        c=self.conn()
        try:
            c.execute('BEGIN IMMEDIATE')
            # availability inside write transaction => concurrent requests cannot both overbook
            # Evaluate each night in the booking separately; different nights do not
            # compete for the same capacity (and a write lock prevents races).
            a=date.fromisoformat(start)
            active=c.execute("SELECT stay_id,units,rentals_json,checkin,checkout FROM bookings WHERE status!='CANCELLED' AND checkin<? AND checkout>?",(end,start)).fetchall()
            for i in range(price['nights']):
                day=(a+timedelta(days=i)).isoformat()
                relevant=[r for r in active if r['checkin']<=day<r['checkout']]
                reserved=sum(r['units'] for r in relevant if r['stay_id']==sid)
                if reserved+units>STAYS[sid].inventory:
                    raise BookingError('This stay type is fully reserved for the selected dates. Choose another option.')
                for key,n in price['rentals'].items():
                    already=sum(json.loads(r['rentals_json']).get(key,0) for r in relevant)
                    if already+n>RENTALS[key].inventory:
                        raise BookingError('Not enough '+RENTALS[key].name+' for the selected nights.')
            cur=c.execute('''INSERT INTO bookings(reference,name,phone,checkin,checkout,stay_id,units,guests,rentals_json,meals_json,total_sen,payment_mode,status)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)''',(reference,name,phone,start,end,sid,units,guests,json.dumps(price['rentals']),json.dumps(price['meals']),price['total_sen'],pay,status))
            for i in range(1,guests+1):
                c.execute('INSERT INTO tickets(booking_id,secret,guest_no) VALUES(?,?,?)',(cur.lastrowid,secrets.token_urlsafe(22),i))
            c.execute('INSERT INTO audits(kind,reference,detail) VALUES(?,?,?)',('BOOKED',reference,status))
            c.commit()
            return {'reference':reference,'status':status,'total_sen':price['total_sen'],'nights':price['nights'],'guests':guests}
        except Exception:
            c.rollback();raise
        finally:c.close()
    def booking(self,reference,include_tickets=False):
        with self.conn() as c:
            r=c.execute('SELECT * FROM bookings WHERE reference=?',(reference,)).fetchone()
            if r is None:return None
            d={key:r[key] for key in r.keys()};d['rentals']=json.loads(d.pop('rentals_json'));d['meals']=json.loads(d.pop('meals_json'))
            if include_tickets:
                d['tickets']=[dict(t) for t in c.execute('SELECT secret,guest_no,used_at FROM tickets WHERE booking_id=? ORDER BY guest_no',(r['id'],))]
            return d
    def lookup(self,reference,last4):
        b=self.booking(reference,True)
        if not b or ''.join(c for c in b['phone'] if c.isdigit())[-4:]!=str(last4):raise BookingError('Booking reference and last four phone digits do not match.')
        return b
    def _set_paid(self,reference,required,final,actor):
        c=self.conn()
        try:
            c.execute('BEGIN IMMEDIATE')
            b=c.execute('SELECT * FROM bookings WHERE reference=?',(reference,)).fetchone()
            if not b:raise BookingError('Booking reference not found.')
            if b['status']!=required:raise BookingError('This booking is not awaiting the selected payment method.')
            from payment import BankTransfer,Cash
            payment=BankTransfer(reference,b['total_sen'],'DEMO-'+reference) if final=='PAID_DIGITAL_DEMO' else Cash(reference,b['total_sen'],b['total_sen'])
            receipt=payment.process_payment()
            c.execute('UPDATE bookings SET status=?,updated_at=CURRENT_TIMESTAMP WHERE id=?',(final,b['id']))
            c.execute('INSERT INTO audits(kind,reference,username,detail) VALUES(?,?,?,?)',('PAID_DEMO',reference,actor,json.dumps(receipt)))
            c.commit()
        except Exception:c.rollback();raise
        finally:c.close()
        return self.booking(reference,True)
    def demo_pay(self,reference):return self._set_paid(reference,'AWAITING_DEMO_PAYMENT','PAID_DIGITAL_DEMO','visitor-demo')
    def counter_pay(self,reference,staff):return self._set_paid(reference,'AWAITING_COUNTER_PAYMENT','PAID_COUNTER_DEMO',staff)
    def ticket(self,secret):
        with self.conn() as c:
            t=c.execute('SELECT t.secret,t.guest_no,t.used_at,t.used_by,b.reference,b.name,b.checkin,b.checkout,b.stay_id,b.status,b.payment_mode,b.guests,b.total_sen FROM tickets t JOIN bookings b ON b.id=t.booking_id WHERE t.secret=?',(secret,)).fetchone()
            if not t:return None
            d=dict(t)
            # Visitor-safe summary; no phone details or internal IDs
            d['validity']=self._validity(d)
            return d
    @staticmethod
    def _validity(t):
        if t['status'] in ('AWAITING_COUNTER_PAYMENT','AWAITING_DEMO_PAYMENT'):return 'PAYMENT_REQUIRED'
        if t['status']=='CANCELLED':return 'CANCELLED'
        if t['used_at']:return 'ALREADY_USED'
        if date.today().isoformat()<t['checkin']:return 'UPCOMING'
        if date.today().isoformat()>=t['checkout']:return 'EXPIRED'
        return 'VALID_TODAY'
    def redeem(self,secret,staff):
        c=self.conn()
        try:
            c.execute('BEGIN IMMEDIATE')
            t=c.execute('SELECT t.id,t.guest_no,b.reference,b.checkin,b.checkout,b.status,t.used_at FROM tickets t JOIN bookings b ON b.id=t.booking_id WHERE t.secret=?',(secret,)).fetchone()
            if not t:raise BookingError('Unknown ticket QR code.')
            if t['status'] not in ('PAID_DIGITAL_DEMO','PAID_COUNTER_DEMO'):raise BookingError('Payment has not been confirmed.')
            if t['used_at']:raise BookingError('ALREADY_USED: this admission has been redeemed.')
            if not t['checkin']<=date.today().isoformat()<t['checkout']:raise BookingError('This ticket is not valid for today.')
            cur=c.execute('UPDATE tickets SET used_at=CURRENT_TIMESTAMP,used_by=? WHERE id=? AND used_at IS NULL',(staff,t['id']))
            if cur.rowcount!=1:raise BookingError('ALREADY_USED: admission was just redeemed.')
            c.execute('INSERT INTO audits(kind,reference,username,detail) VALUES(?,?,?,?)',('REDEEMED',t['reference'],staff,'Guest '+str(t['guest_no'])))
            c.commit()
            return {'status':'REDEEMED','reference':t['reference'],'staff':staff,'guest_no':t['guest_no']}
        except Exception:c.rollback();raise
        finally:c.close()
    def cancel(self,reference,staff):
        with self.conn() as c:
            cur=c.execute("UPDATE bookings SET status='CANCELLED',updated_at=CURRENT_TIMESTAMP WHERE reference=? AND status!='CANCELLED'",(reference,))
            if not cur.rowcount:raise BookingError('Booking not found or already cancelled.')
            c.execute('INSERT INTO audits(kind,reference,username) VALUES(?,?,?)',('CANCELLED',reference,staff))
    def dashboard(self):
        with self.conn() as c:
            rs=c.execute('SELECT reference,name,checkin,checkout,stay_id,units,guests,total_sen,status,created_at FROM bookings ORDER BY id DESC LIMIT 150').fetchall()
            stats=c.execute('SELECT COUNT(*) total, COALESCE(SUM(guests),0) guests FROM bookings WHERE status != "CANCELLED"').fetchone()
            used=c.execute('SELECT COUNT(*) AS n FROM tickets WHERE used_at IS NOT NULL').fetchone()['n']
            audits=[dict(x) for x in c.execute('SELECT kind,reference,username,detail,created_at FROM audits ORDER BY id DESC LIMIT 25')]
            scans=[dict(x) for x in c.execute('SELECT b.reference,b.name,t.guest_no,b.guests,t.used_at,t.used_by,t.secret FROM tickets t JOIN bookings b ON b.id=t.booking_id WHERE t.used_at IS NOT NULL ORDER BY t.used_at DESC,t.id DESC LIMIT 150')]
            return {'bookings':[dict(x) for x in rs],'stats':dict(stats),'redeemed':used,'audit':audits,'scans':scans}
