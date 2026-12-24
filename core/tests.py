from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.db import IntegrityError, transaction, connection
from django.db.models import F

from .models import Wallet


class HealthTests(SimpleTestCase):
    def test_health(self):
        response = self.client.get('/health/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'status': 'ok'})


class WalletDetailTest(TestCase):
    def setUp(self):
        # setup user
        User = get_user_model()
        self.user = User.objects.create_user(username='kou', password='1234')

        # setup wallet
        self.wallet = Wallet.objects.create(owner=self.user, balance=100000)

    def test_wallet_detail_returns_200(self):
        response = self.client.get(reverse('wallet-detail', args=[self.wallet.pk]))
        self.assertEqual(response.status_code, 200)
        expected_data = {
            'id': self.wallet.pk,
            'owner': self.user.username,
            'balance': '100000',
            'currency': 'LAK',
        }
        self.assertEqual(response.json(), expected_data)

    def test_wallet_detail_returns_404_when_missing(self):
        response = self.client.get(reverse('wallet-detail', args=[self.wallet.pk + 1]))
        self.assertEqual(response.status_code, 404)

    def test_wallet_detail_rejects_post(self):
        response = self.client.post(reverse('wallet-detail', args=[self.wallet.pk]))
        self.assertEqual(response.status_code, 405)


class WalletConstraintTest(TestCase):
    def test_reject_negative_balance(self):
        User = get_user_model()
        kou = User.objects.create_user(username="kou", password="1234")

        with self.assertRaisesMessage(IntegrityError, "chk_core_wallet_balance_non_negative"):
            with transaction.atomic():
                Wallet.objects.create(balance=-500, owner=kou)

    def test_reject_thb_currency(self):
        User = get_user_model()
        u = User.objects.create_user(username="User", password="1234")

        with self.assertRaisesMessage(IntegrityError, "chk_core_wallet_currency_lak"):
            with transaction.atomic():
                Wallet.objects.create(owner=u, currency="THB")


class WalletDatabaseDefaultTest(TestCase):
    def test_db_default_balance(self):
        User = get_user_model()
        kou = User.objects.create_user(username="kou", password="1234")

        with connection.cursor() as cursor:
            cursor.execute("INSERT INTO core_wallet (owner_id) VALUES (%s) RETURNING balance", [kou.pk])
            row = cursor.fetchone()

        self.assertEqual(row[0], 0)

    def test_db_default_created_dt(self):
        User = get_user_model()
        kou = User.objects.create_user(username="kou", password="1234")

        with connection.cursor() as cursor:
            cursor.execute("INSERT INTO core_wallet (owner_id) VALUES (%s) RETURNING created_dt, now(), statement_timestamp()", [kou.pk])
            row = cursor.fetchone()

        self.assertGreater(row[0], row[1])
        self.assertLessEqual(row[0], row[2])


class WalletTriggerTest(TestCase):
    def test_set_wallet_updated_dt(self):
        User = get_user_model()
        u = User.objects.create_user(username="kou", password="1234")

        w = Wallet.objects.create(owner=u)
        before = w.updated_dt

        Wallet.objects.filter(id=w.pk).update(balance=F("balance") + 100)
        w.refresh_from_db()
        after = w.updated_dt

        self.assertGreater(after, before)
