import os

c = get_config()  # noqa: F821 - provided by Jupyter
c.ServerApp.ip = '0.0.0.0'
c.ServerApp.port = 8888
c.ServerApp.open_browser = False
c.ServerApp.root_dir = '/workspace'
c.IdentityProvider.token = os.environ.get('JUPYTER_TOKEN', 'tp-microservices-local')
