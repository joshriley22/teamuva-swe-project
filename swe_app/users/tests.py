import unittest
from django.test import TestCase, Client
from django.contrib.auth import get_user_model

User = get_user_model()

#Quickly run with python manage.py test users.tests --settings=swe_app.settings.local
class AuthTestCase(TestCase):

    def test_member_directed(self):
        from roles.models import CIO
        cio = CIO.objects.create(name='Test CIO')
        member = User.objects.create_user(username='test_name1', password='pass')
        member.status = 'member'
        member.cio = cio
        member.is_approved = True
        member.save()
        self.client.force_login(member)
        response = self.client.get("/account/dashboard/")
        self.assertTemplateUsed(response, "users/dashboard/member.html")

    def test_officer_directed(self):
        officer = User.objects.create_user(username='test_name', password='pass')
        officer.status = 'officer'
        officer.save()
        self.client.force_login(officer)
        response = self.client.get("/account/dashboard/")
        self.assertTemplateUsed(response, "users/dashboard/officer.html")


if __name__ == '__main__':
    unittest.main()