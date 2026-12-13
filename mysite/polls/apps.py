from django.apps import AppConfig


class PollsConfig(AppConfig):
    name = 'polls'

    #This loads the failed login logger.
    '''
    def ready(self):
        from . import signals
    '''
    