import os
from threading import Timer
import webbrowser

from app import create_app

app = create_app()


def should_open_browser():
    return os.getenv('OPEN_BROWSER', 'true').lower() not in {'0', 'false', 'no', 'off'}


def open_browser(host, port):
    browser_host = '127.0.0.1' if host in {'0.0.0.0', '::'} else host
    webbrowser.open(f'http://{browser_host}:{port}/')


if __name__ == '__main__':
    host = app.config['HOST']
    port = app.config['PORT']
    if should_open_browser():
        Timer(1.0, open_browser, args=(host, port)).start()

    app.run(host=host, port=port, debug=True, threaded=True, use_reloader=False)
