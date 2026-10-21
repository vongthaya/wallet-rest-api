# Wallet API
A REST API for a simulated Lao Kip (LAK) wallet. It manages users, wallets, and balances. The project does not connect to real banks. This is a learning/portfolio project, work in progress.

## Tech stack
+ Python 3.10+
+ Django 5.2
+ SQLite (for now; moving to PostgreSQL 18 in Docker)
+ Django test framework

## How to run (Run step by step)
```bash
python3 -m venv venv          # Python 3.10 or newer (Django 5.2 does not support 3.9)
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# To generate SECRET_KEY run these commands
python manage.py shell
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key()) # Copy and paste to .env
# End
python manage.py migrate
python manage.py test
python manage.py runserver
```

## Endpoints
+ `GET /health/` returns `{"status": "ok"}`.
+ `GET /wallets/<id>/` returns `{"id", "owner", "balance", "currency"}`. It returns 404 when the wallet does not exist and 405 for any method other than GET.

## Design decisions
+ **One wallet per user.** `owner` is a `OneToOneField`, so the database has a `UNIQUE` constraint on `owner_id`. It stops a user from having two wallets.
+ **Don't delete a user who has a wallet.** `on_delete=PROTECT` stops Django from deleting a user who still has a wallet. Without it, the wallet would be silently removed.
+ **Balance is sent as a string.** JavaScript reads JSON numbers as floating point, so large amounts would be rounded on the client.

## Roadmap
+ Move the database to PostgreSQL in Docker.
+ Add a `CHECK` constraint so the balance cannot be negative.
+ Run both updates of a transfer in a transaction. If the debit fails, the transaction will roll back.
