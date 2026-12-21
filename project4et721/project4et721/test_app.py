import unittest, uuid, io
from PIL import Image
from app import app, query, write

class AppTest(unittest.TestCase):
    def test_workflow(self):
        app.config.update(TESTING=True)
        a,b=app.test_client(),app.test_client()
        emails=[uuid.uuid4().hex+'@example.com' for _ in range(2)]
        def post(c,path,**data):
            with c.session_transaction() as s: token=s['csrf']
            return c.post(path,data=dict(data,csrf=token),follow_redirects=True)
        def register(c,email):
            c.get('/signup'); self.assertEqual(post(c,'/signup',name='Test Student',email=email,password='test-password-123').status_code,200)
            self.assertIn(b'Incorrect',post(c,'/login',email=email,password='wrong').data)
            self.assertIn(b'Welcome',post(c,'/login',email=email,password='test-password-123').data)
        def find(table,email):
            with app.app_context(): return query(f'SELECT t.* FROM {table} t JOIN users u ON t.user_id=u.id WHERE u.email=%s',(email,),one=True)
        try:
            self.assertEqual(a.get('/tasks').status_code,302)
            register(a,emails[0]); register(b,emails[1]); a.get('/')
            self.assertEqual(a.post('/tasks',data={'title':'No token'}).status_code,400)
            self.assertIn(b'Test task',post(a,'/tasks',title='Test task',category='Academic',due='').data)
            t=find('tasks',emails[0])['id']; self.assertEqual(b.get(f'/tasks/{t}/edit').status_code,404)
            post(a,f'/tasks/{t}/edit',title='Updated',category='Deadline',due='2027-01-01'); post(a,f'/tasks/{t}/toggle'); self.assertEqual(find('tasks',emails[0])['completed'],1)
            post(a,'/blogs',title='Test blog',body='Study tips'); p=find('posts',emails[0])['id']; self.assertIn(b'Study tips',b.get(f'/blogs/{p}').data)
            self.assertEqual(b.get(f'/blogs/{p}/edit').status_code,404)
            self.assertIn(b'Updated story',post(a,f'/blogs/{p}/edit',title='Updated blog',body='Updated story').data)
            self.assertIn(b'Enter a title',post(a,'/blogs',title='',body='').data)
            post(b,f'/blogs/{p}/comment',body='Nice work'); self.assertIn(b'Unlike',post(b,f'/blogs/{p}/like').data); self.assertIn(b'Like',post(b,f'/blogs/{p}/like').data)
            buf=io.BytesIO(); Image.new('RGB',(10,10)).save(buf,'PNG'); buf.seek(0)
            post(a,'/notes',title='Test note',subject='Math',image=(buf,'note.png')); n=find('notes',emails[0])['id']; self.assertEqual(b.get(f'/notes/{n}/image').status_code,404); self.assertIn('attachment',a.get(f'/notes/{n}/image?download=1').headers['Content-Disposition'])
            post(a,f'/notes/{n}/delete'); post(a,f'/tasks/{t}/delete'); post(a,f'/blogs/{p}/delete'); post(a,'/logout'); self.assertEqual(a.get('/tasks').status_code,302)
        finally:
            from pathlib import Path
            with app.app_context():
                for email in emails:
                    for note in query('SELECT n.filename FROM notes n JOIN users u ON n.user_id=u.id WHERE u.email=%s',(email,)):
                        (Path(app.config['UPLOADS'])/note['filename']).unlink(missing_ok=True)
                    write('DELETE FROM users WHERE email=%s',(email,))
