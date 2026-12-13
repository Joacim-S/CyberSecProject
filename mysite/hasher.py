from django.contrib.auth.hashers import BasePasswordHasher

class FastestHasher(BasePasswordHasher):
    algorithm = "plain"

    def salt(self):
        return ''

    def encode(self, password, salt):
        return f'plain${password}'

    def verify(self, password, encoded):
        return password == encoded.split('$')[1]

    def safe_summary(self, encoded):
        return {
            'algorithm': 'plain'
        }
