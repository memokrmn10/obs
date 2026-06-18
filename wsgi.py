# Vercel WSGI entry point
from app import app

# Vercel bu dosyayi bulamazsa app.py'deki 'app' nesnesini kullanir
application = app

if __name__ == '__main__':
    app.run()
