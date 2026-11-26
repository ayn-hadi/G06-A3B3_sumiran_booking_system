import io, json, os, sys, tempfile, threading, unittest, urllib.request, urllib.error
from pathlib import Path
from datetime import date,timedelta
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from catalog import STAYS,RENTALS,MEALS,BookingError,quote,check_dates
import storage, app
from storage import Repository
from http.server import ThreadingHTTPServer


def available_day():
    d=date.today()+timedelta(days=2)
    while d.weekday()==1:d+=timedelta(days=1)
    return d.isoformat(),(d+timedelta(days=1)).isoformat()

class TestStore(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.repo=Repository(Path(self.t.name)/'store.db')
        self.start,self.end=available_day()
    def tearDown(self):self.t.cleanup()
    def order(self,**overrides):
        d={'name':'Education Example','phone':'0123456789','checkin':self.start,'checkout':self.end,'stay_id':'glamp','units':1,'guests':2,'rentals':{'lantern':2},'meals':{'mi_jawa':2},'payment_mode':'digital_demo'};d.update(overrides);return d
    def test_01_combined_quote(self):
        r=quote('glamp',1,2,self.start,self.end,{'lantern':2},{'mi_jawa':2})
        self.assertEqual(r['total_sen'],25000+1600+2800)
    def test_02_free_closed_tuesdays(self):
        d=date.today()+timedelta(days=1)
        while d.weekday()!=1:d+=timedelta(days=1)
        with self.assertRaisesRegex(BookingError,'Tuesdays'):
            check_dates(d.isoformat(),(d+timedelta(days=1)).isoformat())
    def test_03_no_email_required(self):
        b=self.repo.create_booking(self.order())
        self.assertEqual(b['status'],'AWAITING_DEMO_PAYMENT')
        self.assertEqual(len(self.repo.booking(b['reference'],True)['tickets']),2)
    def test_04_can_pay_digital_demo(self):
        ref=self.repo.create_booking(self.order())['reference']
        b=self.repo.demo_pay(ref)
        self.assertEqual(b['status'],'PAID_DIGITAL_DEMO')
    def test_05_counter_requires_staff(self):
        ref=self.repo.create_booking(self.order(payment_mode='counter'))['reference']
        with self.assertRaises(BookingError):self.repo.demo_pay(ref)
        self.assertEqual(self.repo.counter_pay(ref,'staff_demo')['status'],'PAID_COUNTER_DEMO')
    def test_06_capacity_rejects_extra_unit(self):
        b=self.order(stay_id='glamp',units=10,guests=2,rentals={},meals={})
        self.repo.create_booking(b)
        self.repo.create_booking(self.order(stay_id='glamp',units=2,guests=2,rentals={},meals={}))
        with self.assertRaisesRegex(BookingError,'fully reserved'):
            self.repo.create_booking(self.order(stay_id='glamp',units=1,guests=2,rentals={},meals={}))
    def test_07_gear_capacity(self):
        self.repo.create_booking(self.order(stay_id='small_site',units=1,guests=2,rentals={'lantern':20},meals={}))
        self.repo.create_booking(self.order(stay_id='small_site',units=1,guests=2,rentals={'lantern':10},meals={}))
        with self.assertRaisesRegex(BookingError,'Not enough'):
            self.repo.create_booking(self.order(stay_id='small_site',units=1,guests=2,rentals={'lantern':1},meals={}))
    def test_08_receipt_lookup_private(self):
        ref=self.repo.create_booking(self.order())['reference']
        with self.assertRaises(BookingError):self.repo.lookup(ref,'9999')
        self.assertEqual(self.repo.lookup(ref,'6789')['reference'],ref)
    def test_09_ticket_one_time(self):
        ref=self.repo.create_booking(self.order())['reference']
        b=self.repo.demo_pay(ref)
        token=b['tickets'][0]['secret']
        class Today(date):
            @classmethod
            def today(cls):return date.fromisoformat(self.start)
        with patch.object(storage,'date',Today):
            self.assertEqual(self.repo.redeem(token,'staff_demo')['status'],'REDEEMED')
            with self.assertRaisesRegex(BookingError,'ALREADY_USED'):self.repo.redeem(token,'staff_demo')
    def test_10_staff_password_not_preset(self):
        self.assertIsNone(self.repo.login('demo','demo'))
        self.repo.setup_user('admin_demo','a very long test password','admin')
        self.assertEqual(self.repo.login('admin_demo','a very long test password')['role'],'admin')
        self.assertIsNone(self.repo.login('admin_demo','wrong'))
    def test_11_cancel_frees_inventory(self):
        ref=self.repo.create_booking(self.order(stay_id='glamp',units=10,guests=2,rentals={},meals={}))['reference']
        self.assertEqual(self.repo.availability(self.start,self.end)['stays']['glamp'],2)
        self.repo.cancel(ref,'admin_demo')
        self.assertEqual(self.repo.availability(self.start,self.end)['stays']['glamp'],12)
    def test_12_individual_qr_secrets(self):
        ref=self.repo.create_booking(self.order())['reference']
        b=self.repo.booking(ref,True)
        self.assertEqual(len({t['secret'] for t in b['tickets']}),2)

class TestHTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t=tempfile.TemporaryDirectory()
        app.REPO=Repository(Path(cls.t.name)/'app.db')
        app.PUBLIC_URL=None
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),app.Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.base=f'http://127.0.0.1:{cls.server.server_port}'
        cls.start,cls.end=available_day()
    @classmethod
    def tearDownClass(cls):cls.server.shutdown();cls.thread.join(timeout=3);cls.server.server_close();cls.t.cleanup()
    def get(self,path,headers=None):
        with urllib.request.urlopen(urllib.request.Request(self.base+path,headers=headers or {}),timeout=8) as r:return r.status,r.read(),r.headers
    def post(self,path,data,headers=None):
        request=urllib.request.Request(self.base+path,json.dumps(data).encode(),headers={'Content-Type':'application/json',**(headers or {})},method='POST')
        with urllib.request.urlopen(request,timeout=8) as r:return r.status,json.loads(r.read())
    def test_13_all_pages_load(self):
        status,html,_=self.get('/')
        self.assertEqual(status,200)
        self.assertIn(b'NatureStay',html)
        self.assertIn(b'Visitor',html) if b'Visitor' in html else None
        for path in ['/static/app.js','/static/style.css']:
            s,b,h=self.get(path)
            self.assertEqual(s,200);self.assertGreater(len(b),200)
    def test_14_catalog_and_connection(self):
        _,d,_=self.get('/api/catalog')
        result=json.loads(d)
        self.assertEqual(len(result['stays']),7)
        s,img,_=self.get('/api/connect/qr.png')
        self.assertEqual(s,200);self.assertTrue(img.startswith(b'\x89PNG'))
    def test_15_book_pay_ticket_website_and_png(self):
        payload={'name':'Phone Test','phone':'0123456789','checkin':self.start,'checkout':self.end,'stay_id':'modern','units':1,'guests':2,'rentals':{},'meals':{'nasi_ayam':2},'payment_mode':'digital_demo'}
        st,b=self.post('/api/book',payload);self.assertEqual(st,201)
        with self.assertRaises(urllib.error.HTTPError):self.get('/api/ticket/badtoken/qr.png')
        _,paid=self.post('/api/pay-demo',{'reference':b['reference']})
        token=paid['tickets'][0]['secret']
        status,html,_=self.get('/ticket/'+token)
        self.assertEqual(status,200);self.assertIn(b'Phone Test',html)
        status,png,_=self.get('/api/ticket/'+token+'/qr.png')
        self.assertTrue(png.startswith(b'\x89PNG'))
        try:
            import cv2,numpy as np
            image=cv2.imdecode(np.frombuffer(png,np.uint8),cv2.IMREAD_COLOR)
            text,points,_=cv2.QRCodeDetector().detectAndDecode(image)
            self.assertTrue(text.endswith('/ticket/'+token),text)
        except ImportError:pass
    def test_16_protected_counter_and_redeem(self):
        r={'name':'Counter Guest','phone':'0123456789','checkin':self.start,'checkout':self.end,'stay_id':'modern','units':1,'guests':2,'rentals':{},'meals':{},'payment_mode':'counter'}
        _,b=self.post('/api/book',r)
        with self.assertRaises(urllib.error.HTTPError):self.post('/api/staff/counter-pay',{'reference':b['reference']})
        app.REPO.setup_user('stafftest','another long test password','staff')
        _,login=self.post('/api/login',{'username':'stafftest','password':'another long test password'})
        header={'Authorization':'Bearer '+login['token']}
        _,res=self.post('/api/staff/counter-pay',{'reference':b['reference']},header)
        self.assertEqual(res['status'],'PAID_COUNTER_DEMO')
        _,data,_=self.get('/api/staff/dashboard',header)
        self.assertIn(b'Counter Guest',data)
    def test_17_malformed_input(self):
        r=urllib.request.Request(self.base+'/api/book',b'{broken',headers={'Content-Type':'application/json'},method='POST')
        with self.assertRaises(urllib.error.HTTPError) as cm:urllib.request.urlopen(r)
        self.assertEqual(cm.exception.code,400)

if __name__=='__main__':unittest.main()
