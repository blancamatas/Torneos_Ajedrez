#!/usr/bin/env bash

set -o errexit  # exit on error

pip install -r requirements.txt

python3 manage.py collectstatic --no-input
python3 manage.py migrate

python3 manage.py shell <<EOF 
from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
User = get_user_model()
if not User.objects.filter(username='alumnodb').exists():
    User.objects.create_superuser(
        username='alumnodb',
        password='alumnodb'
    )
print('Superuser has been created.')
EOF