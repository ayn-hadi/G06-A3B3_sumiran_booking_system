import io, json, tempfile, threading, unittest, urllib.request, urllib.error
from pathlib import Path
from http.server import ThreadingHTTPServer
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from unittest.mock import patch
import app, storage
from storage import Repository

class ReceptionV4(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.repo=Repository(Path(self.temp.name)/'test.sqlite3')
        self.repo.setup_user('admin','previous admin password','staff')
        self.repo.setup_user('staff','previous staff password','admin')
        self.repo.setup_user('custom','custom secure password','staff')
        start=date.today()
        while start.weekday()==1: start+=timedelta(days=1)
        self.booking=self.repo.create_booking(dict(name='Demo Customer',phone='0123456789',checkin=start.isoformat(),checkout=(start+timedelta(days=1)).isoformat(),stay_id='modern',units=1,guests=2,rentals={},meals={},payment_mode='counter'))
        self.repo.counter_pay(self.booking['reference'],'staff')
        self.repo.seed_demo_accounts()
        app.REPO=self.repo
        self.server=ThreadingHTTPServer(('127.0.0.1',0),app.Handler)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.addCleanup(self.server.server_close);self.addCleanup(self.server.shutdown)
        self.base=f'http://127.0.0.1:{self.server.server_port}'
    def request(self,path,data=None,token=None):
        headers={}
        if token:headers['Authorization']='Bearer '+token
        if data is not None:headers['Content-Type']='application/json'
        req=urllib.request.Request(self.base+path,data=None if data is None else json.dumps(data).encode(),headers=headers)
        try:
            with urllib.request.urlopen(req,timeout=20) as r:return r.status,r.read(),r.headers
        except urllib.error.HTTPError as e:return e.code,e.read(),e.headers
    def login(self,user,password='1234'):
        code,body,_=self.request('/api/login',dict(username=user,password=password));self.assertEqual(code,200);return json.loads(body)
    def test_old_password_recovery_and_repeated_login(self):
        self.assertEqual(self.repo.login('custom','custom secure password')['role'],'staff')
        self.assertEqual(self.repo.booking(self.booking['reference'])['name'],'Demo Customer')
        self.assertEqual(self.request('/api/login',dict(username='admin',password='previous admin password'))[0],401)
        self.assertEqual(self.request('/api/login',dict(username='staff',password='4321'))[0],401)
        self.repo.seed_demo_accounts()
        with ThreadPoolExecutor(max_workers=4) as pool:
            users=['admin','staff',' ADMIN ',' Staff ']*4
            results=list(pool.map(lambda u:self.login(u,' 1234 '),users))
        self.assertEqual([r['role'] for r in results],[u.strip().lower() for u in users])
        self.assertEqual(len({r['token'] for r in results}),16)
    def test_pdf_both_roles_and_auth(self):
        self.assertEqual(self.request('/api/staff/bookings.pdf')[0],403)
        self.assertEqual(self.request('/api/staff/bookings.pdf',token='expired')[0],403)
        for username in ('admin','staff'):
            token=self.login(username)['token'];code,body,headers=self.request('/api/staff/bookings.pdf',token=token)
            self.assertEqual(code,200);self.assertTrue(body.startswith(b'%PDF'));self.assertIn('attachment',headers['Content-Disposition'])
            self.assertIn('no-store',headers['Cache-Control'])
        staff=self.login('staff')['token'];self.assertEqual(self.request('/api/admin/cancel',{'reference':self.booking['reference']},staff)[0],403)
    def test_report_all_rows_and_empty(self):
        self.assertTrue(app.booking_list_pdf([],{'username':'admin','role':'admin'}).startswith(b'%PDF'))
        with self.repo.conn() as c:
            for i in range(160):
                c.execute('''INSERT INTO bookings(reference,name,phone,checkin,checkout,stay_id,units,guests,rentals_json,meals_json,total_sen,payment_mode,status) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)''',(f'DEMO-{i:04}',f'Customer {i}','0123456789','2027-01-01','2027-01-02','modern',1,2,'{}','{}',6000,'counter','AWAITING_COUNTER_PAYMENT'))
        rows=self.repo.booking_report();self.assertEqual(len(rows),161)
        self.assertEqual(len(self.repo.dashboard()['bookings']),150)
        self.assertTrue(app.booking_list_pdf(rows,{'username':'staff','role':'staff'}).startswith(b'%PDF'))
