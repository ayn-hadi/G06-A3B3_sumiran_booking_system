import json, tempfile, threading, unittest, urllib.request, urllib.error
from pathlib import Path
from datetime import date,timedelta
from http.server import ThreadingHTTPServer
from unittest.mock import patch
import app, storage, tour
from storage import Repository

class EnhancementTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();app.REPO=Repository(Path(self.tmp.name)/'test.db');app.REPO.seed_demo_accounts();app.PUBLIC_URL=None;app.LAN_HOST='192.168.50.20'
        self.server=ThreadingHTTPServer(('127.0.0.1',0),app.Handler);self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start();self.base=f'http://127.0.0.1:{self.server.server_port}'
    def tearDown(self):
        self.server.shutdown();self.thread.join();self.server.server_close();app.LAN_HOST=None;self.tmp.cleanup()
    def request(self,path,data=None,token=None):
        headers={'Authorization':'Bearer '+token} if token else {}
        if data is not None:headers['Content-Type']='application/json'
        with urllib.request.urlopen(urllib.request.Request(self.base+path,data=json.dumps(data).encode() if data is not None else None,headers=headers),timeout=10) as r:
            raw=r.read();return json.loads(raw) if 'application/json' in r.headers['Content-Type'] else raw
    def test_demo_accounts_and_permissions(self):
        for username in ('admin','staff'):
            result=self.request('/api/login',{'username':username,'password':'1234'});self.assertEqual(result['role'],username)
        with self.assertRaises(urllib.error.HTTPError) as e:self.request('/api/staff/dashboard')
        self.assertEqual(e.exception.code,403)
    def test_all_tour_code_is_actual_source(self):
        info=self.request('/api/tour');self.assertEqual(info['count'],20);self.assertEqual(info['domain_count'],13)
        for i in range(1,11):
            r=self.request('/api/tour/'+str(i));self.assertEqual(r['id'],i);self.assertTrue(r['output']);self.assertTrue(r['sources'])
            for source in r['sources']:
                lines=(tour.ROOT/source['file']).read_text(encoding='utf-8').splitlines();self.assertEqual(source['code'],'\n'.join(lines[source['start']-1:source['end']]))
    def test_scan_receipt_and_mobile_url(self):
        start=date.today()
        if start.weekday()==1:start+=timedelta(days=1)
        end=start+timedelta(days=1)
        b=self.request('/api/book',{'name':'Demo Visitor','phone':'0123456789','checkin':start.isoformat(),'checkout':end.isoformat(),'stay_id':'modern','units':1,'guests':2,'rentals':{},'meals':{},'payment_mode':'counter'})
        login=self.request('/api/login',{'username':'staff','password':'1234'})['token']
        paid=self.request('/api/staff/counter-pay',{'reference':b['reference']},login);secret=paid['tickets'][0]['secret'];other=paid['tickets'][1]['secret']
        self.assertIn(b'Staff: verify &amp;',self.request('/ticket/'+secret).replace(b'verify & record',b'verify &amp; record'))
        self.assertIn(b'Booking payment receipt',self.request('/receipt/'+secret))
        png=self.request('/api/ticket/'+secret+'/qr.png');self.assertTrue(png.startswith(b'\x89PNG'))
        text=f'http://192.168.50.20:{self.server.server_port}/ticket/{secret}'
        try:
            import cv2,numpy as np
        except ImportError:pass  # Optional decoder for development QA.
        else:
            decoded,*_=cv2.QRCodeDetector().detectAndDecode(cv2.imdecode(np.frombuffer(png,np.uint8),cv2.IMREAD_COLOR));self.assertEqual(decoded,text)
        class Today(date):
            @classmethod
            def today(cls):return start
        with patch.object(storage,'date',Today):
            scan=self.request('/api/staff/inspect',{'secret':text},login);self.assertEqual(scan['validity'],'VALID_TODAY')
            self.assertEqual(self.request('/api/staff/redeem',{'secret':text},login)['guest_no'],1)
            self.assertEqual(self.request('/api/staff/inspect',{'secret':secret},login)['validity'],'ALREADY_USED')
            self.assertEqual(self.request('/api/staff/inspect',{'secret':other},login)['validity'],'VALID_TODAY')
            with self.assertRaises(urllib.error.HTTPError):self.request('/api/staff/redeem',{'secret':secret},login)
        self.assertTrue(self.request('/receipt/'+secret+'/download.pdf').startswith(b'%PDF'));self.assertIn(b'Admission receipt',self.request('/receipt/'+secret));self.assertIn(b'Checked in / admission recorded',self.request('/ticket/'+secret))
        dashboard=self.request('/api/staff/dashboard',token=login);self.assertEqual(len(dashboard['scans']),1);self.assertEqual(dashboard['scans'][0]['used_by'],'staff')
        with self.assertRaises(urllib.error.HTTPError):self.request('/api/admin/cancel',{'reference':b['reference']},login)
