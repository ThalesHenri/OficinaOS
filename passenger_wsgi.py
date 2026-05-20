import os
import sys

# 1. Ajuste de caminhos
PROJECT_ROOT = '/home1/thale123/OficinaOs/src'
sys.path.insert(0, PROJECT_ROOT)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'siteDjango.settings')

from django.core.wsgi import get_wsgi_application
from wsgiref.handlers import CGIHandler

# 2. A Magia do Tradutor: 
# Criamos uma função que "limpa" a URL antes de entregar ao Django
def application(environ, start_response):
    # Garante que o Django saiba qual página foi pedida
    # Se o PATH_INFO vier vazio, ele tenta pegar da REQUEST_URI
    if 'PATH_INFO' not in environ or not environ['PATH_INFO']:
        environ['PATH_INFO'] = environ.get('REQUEST_URI', '/').split('?')[0]
    
    _app = get_wsgi_application()
    return _app(environ, start_response)

if __name__ == '__main__':
    # Usamos a nossa função 'application' que agora sabe ler caminhos
    CGIHandler().run(application)