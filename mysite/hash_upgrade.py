from django.contrib.auth.models import User

users = User.objects.filter(password__startswith='plain')
for user in users:
    password = user.password.split('$')[1]
    user.set_password(password)
    user.save()

''' This is what needs to be run in the Django shell.
with open('hash_upgrade.py') as file:
    exec(file.read())

'''
