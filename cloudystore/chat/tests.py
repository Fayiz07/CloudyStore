import tempfile
from datetime import date, time
from django.contrib.auth.hashers import check_password
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connection
from django.test import Client, TestCase, override_settings
from chat.models import Chat
from File.models import File
from login.models import Login
from Recycle_bin.models import RecycleBin
from request.models import Request
from user.models import User


class ProjectFixesTests(TestCase):
    def setUp(self):
        with connection.cursor() as cursor:
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS login (
                    login_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL,
                    password TEXT NOT NULL,
                    type TEXT NOT NULL,
                    u_id INTEGER NOT NULL
                );
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age TEXT NOT NULL,
                    email TEXT NOT NULL,
                    phone_no TEXT NOT NULL,
                    address TEXT NOT NULL,
                    gender TEXT NOT NULL,
                    status TEXT NOT NULL,
                    password TEXT NOT NULL,
                    photo TEXT NOT NULL
                );
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS request (
                    req_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    status TEXT NOT NULL,
                    date TEXT NOT NULL,
                    time TEXT NOT NULL,
                    user_id INTEGER NOT NULL,
                    sender_id INTEGER NOT NULL,
                    receiver_id INTEGER NOT NULL
                );
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS file (
                    file_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_name TEXT NOT NULL,
                    type TEXT NOT NULL,
                    user_id INTEGER NOT NULL,
                    status TEXT NOT NULL DEFAULT ''
                );
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS recycle_bin (
                    bin_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    "bin name" TEXT NOT NULL,
                    date TEXT NOT NULL,
                    time TEXT NOT NULL,
                    user_id INTEGER NOT NULL DEFAULT 0,
                    file_type TEXT NOT NULL DEFAULT 'Personal'
                );
            ''')

        self.u1 = User.objects.create(
            name='Alice', age='22', email='alice@test.com', phone_no='1111111111',
            address='Calicut', gender='Female', status='approved', password='pass', photo='img/user.jpg'
        )
        self.u2 = User.objects.create(
            name='Bob', age='23', email='bob@test.com', phone_no='2222222222',
            address='Calicut', gender='Male', status='approved', password='pass', photo='img/user.jpg'
        )
        self.u3 = User.objects.create(
            name='Eve', age='24', email='eve@test.com', phone_no='3333333333',
            address='Calicut', gender='Female', status='approved', password='pass', photo='img/user.jpg'
        )

    def _client_for(self, user, csrf=False):
        c = Client(enforce_csrf_checks=csrf)
        s = c.session
        s['u_id'] = user.user_id
        s.save()
        return c

    def test_public_personal_files_and_recycle_bin(self):
        File.objects.create(file_name='alice_pub.txt', type='Public', user=self.u1, status='')
        f_alice_priv = File.objects.create(file_name='alice_priv.txt', type='Personal', user=self.u1, status='')
        File.objects.create(file_name='bob_pub.txt', type='public', user=self.u2, status='')

        c_bob = self._client_for(self.u2)
        pub_resp = c_bob.get('/File/public_file/')
        self.assertEqual(pub_resp.status_code, 200)
        self.assertContains(pub_resp, 'alice_pub.txt')
        self.assertContains(pub_resp, 'Alice')
        self.assertContains(pub_resp, 'bob_pub.txt')
        self.assertNotContains(pub_resp, 'alice_priv.txt')

        priv_resp = c_bob.get('/File/personal_fle/')
        self.assertNotContains(priv_resp, 'alice_priv.txt')

        # Alice deletes her Personal file -> Recycle Bin
        c_alice = self._client_for(self.u1)
        c_alice.get(f'/File/delete/{f_alice_priv.file_id}')
        self.assertFalse(File.objects.filter(file_id=f_alice_priv.file_id).exists())
        bin_item = RecycleBin.objects.get(bin_name='alice_priv.txt')
        self.assertEqual(bin_item.user_id, self.u1.user_id)
        self.assertEqual(bin_item.file_type, 'Personal')

        # Bob cannot see Alice's deleted file in Recycle Bin
        bob_bin = c_bob.get('/Recycle_bin/recycle/')
        self.assertNotContains(bob_bin, 'alice_priv.txt')

        # Alice restores it -> keeps original type 'Personal' and owner Alice
        c_alice.get(f'/Recycle_bin/re/{bin_item.bin_id}')
        restored = File.objects.get(file_name='alice_priv.txt')
        self.assertEqual(restored.user_id, self.u1.user_id)
        self.assertEqual(restored.type, 'Personal')

    def test_friends_list_shows_other_user_without_duplicates_or_self(self):
        c_alice = self._client_for(self.u1)
        c_bob = self._client_for(self.u2)

        # Alice sends request to Bob (and duplicate attempt is ignored, self-request ignored)
        c_alice.get(f'/request/req/{self.u2.user_id}')
        c_alice.get(f'/request/req/{self.u2.user_id}')
        c_alice.get(f'/request/req/{self.u1.user_id}')
        self.assertEqual(Request.objects.count(), 1)

        # Bob sees Alice in manage_request
        mr = c_bob.get('/request/manage_request/')
        self.assertContains(mr, 'Alice')
        self.assertNotContains(mr, 'Bob')

        req_obj = Request.objects.first()
        c_bob.get(f'/request/accept/{req_obj.req_id}')

        # Both Alice and Bob see the OTHER person's name in accepted_request
        ar_alice = c_alice.get('/request/accepted_request/')
        self.assertContains(ar_alice, 'Bob')
        self.assertNotContains(ar_alice, 'Alice')

        ar_bob = c_bob.get('/request/accepted_request/')
        self.assertContains(ar_bob, 'Alice')
        self.assertNotContains(ar_bob, 'Bob')

    def test_chat_and_polling_endpoint(self):
        Request.objects.create(
            status='friend', date=date.today(), time=time(12, 0),
            user=self.u1, sender_id=self.u2.user_id, receiver_id=1
        )
        c1 = self._client_for(self.u1, csrf=True)
        c2 = self._client_for(self.u2, csrf=True)
        c3 = self._client_for(self.u3)

        resp = c1.get(f'/chat/{self.u2.user_id}/')
        self.assertEqual(resp.status_code, 200)
        csrf1 = c1.cookies['csrftoken'].value
        c1.post(f'/chat/{self.u2.user_id}/', {'message': 'Msg 1', 'csrfmiddlewaretoken': csrf1})

        # Polling endpoint returns Msg 1 for Bob
        poll1 = c2.get(f'/chat/{self.u1.user_id}/messages/?after=0')
        self.assertEqual(poll1.status_code, 200)
        msgs1 = poll1.json()['messages']
        self.assertEqual(len(msgs1), 1)
        self.assertEqual(msgs1[0]['message'], 'Msg 1')
        last_id = msgs1[0]['id']

        # Alice sends Msg 2, Bob polls with after=last_id and gets only Msg 2
        c1.post(f'/chat/{self.u2.user_id}/', {'message': 'Msg 2', 'csrfmiddlewaretoken': csrf1})
        poll2 = c2.get(f'/chat/{self.u1.user_id}/messages/?after={last_id}')
        msgs2 = poll2.json()['messages']
        self.assertEqual(len(msgs2), 1)
        self.assertEqual(msgs2[0]['message'], 'Msg 2')

        # Stranger Eve gets 403 on polling endpoint
        eve_poll = c3.get(f'/chat/{self.u1.user_id}/messages/?after=0')
        self.assertEqual(eve_poll.status_code, 403)

    def test_add_friend_states_and_no_duplicates(self):
        c_alice = self._client_for(self.u1)
        c_bob = self._client_for(self.u2)

        # Own account never appears on Add Friend
        af_alice = c_alice.get('/user/add_frnd/')
        self.assertEqual(af_alice.status_code, 200)
        self.assertNotContains(af_alice, 'Alice')
        self.assertContains(af_alice, 'Bob')
        self.assertContains(af_alice, 'Add Friend')

        # Alice sends request to Bob
        c_alice.get(f'/request/req/{self.u2.user_id}')
        # Direct URL duplicate from Alice or reverse from Bob must not create duplicate
        c_alice.get(f'/request/req/{self.u2.user_id}')
        c_bob.get(f'/request/req/{self.u1.user_id}')
        self.assertEqual(Request.objects.count(), 1)

        # Alice sees "Request Sent" for Bob; Bob sees Accept & Reject for Alice
        af_alice2 = c_alice.get('/user/add_frnd/')
        self.assertContains(af_alice2, 'Request Sent')
        self.assertNotContains(af_alice2, f'/request/req/{self.u2.user_id}')

        af_bob = c_bob.get('/user/add_frnd/')
        self.assertContains(af_bob, 'Accept')
        self.assertContains(af_bob, 'Reject')

        # Bob accepts -> neither sees the other in Add Friend; both see each other in Friends & Chat
        req_obj = Request.objects.first()
        c_bob.get(f'/request/accept/{req_obj.req_id}?next=add_frnd')

        self.assertNotContains(c_alice.get('/user/add_frnd/'), 'Bob')
        self.assertNotContains(c_bob.get('/user/add_frnd/'), 'Alice')
        self.assertContains(c_alice.get('/request/accepted_request/'), 'Bob')
        self.assertContains(c_bob.get('/request/accepted_request/'), 'Alice')
        self.assertContains(c_alice.get('/chat/'), 'Bob')
        self.assertContains(c_bob.get('/chat/'), 'Alice')

        # Alice unfriends Bob -> Bob disappears from Friends & Chat, reappears in Add Friend
        c_alice.get(f'/request/unfriend/{req_obj.req_id}')
        self.assertNotContains(c_alice.get('/request/accepted_request/'), 'Bob')
        self.assertNotContains(c_alice.get('/chat/'), 'Bob')
        self.assertContains(c_alice.get('/user/add_frnd/'), 'Bob')

        # Re-requesting after unfriend reuses the same record (no duplicate row)
        c_alice.get(f'/request/req/{self.u2.user_id}')
        self.assertEqual(Request.objects.count(), 1)
        self.assertEqual(Request.objects.first().status, 'requested')

        # Bob rejects -> Alice can appear in Add Friend again
        c_bob.get(f'/request/reject/{req_obj.req_id}?next=add_frnd')
        self.assertContains(c_alice.get('/user/add_frnd/'), f'/request/req/{self.u2.user_id}')

    def test_signup_login_password_hashing_upload_and_media_permissions(self):
        with tempfile.TemporaryDirectory() as tmp_media:
            with override_settings(MEDIA_ROOT=tmp_media):
                c = Client(enforce_csrf_checks=True)
                signup_page = c.get('/temp/signup/')
                self.assertEqual(signup_page.status_code, 200)
                csrf = c.cookies['csrftoken'].value

                avatar = SimpleUploadedFile('avatar.png', b'PNGDATA', content_type='image/png')
                reg_resp = c.post('/temp/signup/', {
                    'nm': 'Charlie',
                    'age': '25',
                    'email': 'charlie@test.com',
                    'pn': '9876543210',
                    'pass': 'Secret123!',
                    'img': avatar,
                    'csrfmiddlewaretoken': csrf,
                })
                self.assertEqual(reg_resp.status_code, 302)

                charlie = User.objects.get(email='charlie@test.com')
                charlie_login = Login.objects.get(username='charlie@test.com')
                self.assertNotEqual(charlie.password, 'Secret123!')
                self.assertNotEqual(charlie_login.password, 'Secret123!')
                self.assertTrue(check_password('Secret123!', charlie_login.password))

                # Unauthenticated user cannot open private or admin pages
                self.assertEqual(c.get('/temp/user_home/').status_code, 302)
                self.assertEqual(c.get('/temp/admin_home/').status_code, 302)

                # Login as Charlie
                c.get('/login/login/')
                csrf_login = c.cookies['csrftoken'].value
                login_resp = c.post('/login/login/', {
                    'un': 'charlie@test.com',
                    'ps': 'Secret123!',
                    'csrfmiddlewaretoken': csrf_login,
                })
                self.assertEqual(login_resp.status_code, 302)
                self.assertEqual(login_resp.url, '/temp/user_home/')

                # Regular user cannot access admin page (403)
                self.assertEqual(c.get('/temp/admin_home/').status_code, 403)
                self.assertEqual(c.get('/user/manage_usr/').status_code, 403)

                # Charlie uploads a Personal file and a Public file
                c.get('/File/upload/')
                csrf_up = c.cookies['csrftoken'].value
                c.post('/File/upload/', {
                    'fn': SimpleUploadedFile('secret.txt', b'TOP SECRET', content_type='text/plain'),
                    'type': 'Personal',
                    'csrfmiddlewaretoken': csrf_up,
                })
                c.post('/File/upload/', {
                    'fn': SimpleUploadedFile('shared.txt', b'PUBLIC DATA', content_type='text/plain'),
                    'type': 'Public',
                    'csrfmiddlewaretoken': csrf_up,
                })

                # Charlie can access both /media/secret.txt and /media/shared.txt
                r1 = c.get('/media/secret.txt')
                self.assertEqual(r1.status_code, 200)
                r1.close()
                r2 = c.get('/media/shared.txt')
                self.assertEqual(r2.status_code, 200)
                r2.close()

                # Bob (another user) can access /media/shared.txt, but gets 403 on /media/secret.txt
                c_bob = self._client_for(self.u2)
                r3 = c_bob.get('/media/shared.txt')
                self.assertEqual(r3.status_code, 200)
                r3.close()
                self.assertEqual(c_bob.get('/media/secret.txt').status_code, 403)
