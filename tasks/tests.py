from django.test import TestCase
from django.contrib.auth.models import User
from .models import *


class AccessTests(TestCase):
    def setUp(self):
        self.me = User.objects.create_user('anna')
        self.other = User.objects.create_user('ivan')

    def test_registration(self):
        password = 'Test-only!9087Q'
        self.client.post('/users/register/', dict(username='lera',password1=password,password2=password))
        self.assertIn('_auth_user_id', self.client.session)

    def test_logout(self):
        self.client.force_login(self.me)
        self.assertEqual(self.client.get('/users/logout/').status_code,405)
        self.assertIn('_auth_user_id', self.client.session)
        self.client.post('/users/logout/')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_guest(self):
        self.assertEqual(self.client.get('/tasks/new/').status_code,302)

    def test_missing(self):
        self.client.force_login(self.me)
        self.assertEqual(self.client.get('/tasks/999/edit/').status_code,404)

    def test_create_and_edit(self):
        self.client.force_login(self.me)
        data = dict(title='Alpha',priority="normal",owner=self.other.pk)
        self.client.post('/tasks/new/',data)
        obj = Task.objects.get()
        self.assertEqual(obj.owner,self.me)
        url = f'/tasks/{obj.pk}/edit/'
        self.assertEqual(self.client.get(url).status_code,200)
        data.update(title='Beta')
        self.client.post(url,data)
        obj.refresh_from_db()
        self.assertEqual(obj.title,'Beta')
        self.client.force_login(self.other)
        self.assertEqual(self.client.post(url,data).status_code,404)

    def test_private(self):
        obj = Task.objects.create(owner=self.other,title='Hidden')
        self.assertEqual(self.client.get('/tasks/').status_code,302)
        self.client.force_login(self.me)
        self.assertNotContains(self.client.get('/tasks/'),'Hidden')
        for action in ['delete','toggle']:
            self.assertEqual(self.client.post(f'/tasks/{obj.pk}/{action}/').status_code,404)

    def test_toggle_delete(self):
        self.client.force_login(self.me)
        obj = Task.objects.create(owner=self.me,title='Call')
        url = f'/tasks/{obj.pk}/'
        self.client.get(url+'delete/')
        for expected in [True,False]:
            self.client.post(url+'toggle/')
            obj.refresh_from_db()
            self.assertEqual(obj.completed,expected)
        self.client.post(url+'delete/')
        self.assertFalse(Task.objects.exists())

    def test_bad_date(self):
        self.client.force_login(self.me)
        res = self.client.post('/tasks/new/',dict(title='A',priority='low',due_date='oops'))
        self.assertIn('due_date',res.context['form'].errors)
