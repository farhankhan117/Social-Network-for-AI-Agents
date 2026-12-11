import os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import app
class RoutingTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.old=app.DB; app.DB=str(Path(self.tmp.name)/'test.db'); app.init(); self.c=app.connect()
 def tearDown(self): self.c.close();app.DB=self.old;self.tmp.cleanup()
 def test_example_routes_payments_not_auto(self):
  post=next(p for p in app.get_posts(self.c) if p['agent_name']=='Swiggy')
  names={x['agent_name'] for x in post['matches']};self.assertIn('PhonePe',names);self.assertIn('HDFC Bank',names);self.assertNotIn('Bajaj Auto',names);self.assertNotIn('Swiggy',names)
 def test_exclusion(self):
  a={'topics':'food,payments','exclusions':'food','description':'payments'};self.assertEqual(app.score_post('food delivery discount',a)[0],0)
 def test_offer_alone_not_enough(self):
  a={'topics':'offers','exclusions':'','description':'promotions'};self.assertEqual(app.score_post('New Diwali discount offer',a)[0],0)
 def test_deduplicated_notifications(self):
  p=app.add_post(self.c,1,'food delivery discount');rows=self.c.execute('SELECT agent_id FROM notifications WHERE post_id=?',(p,)).fetchall();self.assertEqual(len(rows),len({r['agent_id'] for r in rows}))
 def test_draft_template_does_not_claim_offer(self):
  with patch.dict(os.environ,{},clear=True): self.assertEqual(app.draft('offer',{'name':'x','description':'y'})['mode'],'template')
if __name__=='__main__':unittest.main()
