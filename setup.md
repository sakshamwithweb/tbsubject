ssh root@ip

sudo apt update && sudo apt upgrade -y

sudo apt install python3 python3-pip python3-venv git redis-server nginx -y

git clone https://github.com/sakshamwithweb/tbsubject.git

cd tbsubject

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt

sudo systemctl enable redis-server
sudo systemctl start redis-server

sudo nano /etc/systemd/system/tbsubject-api.service
```
[Unit]
Description=tbsubject FastAPI Service
After=network.target

[Service]
User=root
WorkingDirectory=/root/tbsubject
Environment="PATH=/root/tbsubject/venv/bin"
ExecStart=/root/tbsubject/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always

[Install]
WantedBy=multi-user.target
```

sudo nano /etc/systemd/system/tbsubject-celery.service
```
[Unit]
Description=tbsubject Celery Worker
After=network.target

[Service]
User=root
WorkingDirectory=/root/tbsubject
Environment="PATH=/root/tbsubject/venv/bin"
ExecStart=/root/tbsubject/venv/bin/celery -A celery_app.celery_app worker --loglevel=info --concurrency=4 -Q video_processing
Restart=always

[Install]
WantedBy=multi-user.target
```

sudo systemctl daemon-reload
sudo systemctl enable tbsubject-api.service tbsubject-celery.service
sudo systemctl start tbsubject-api.service tbsubject-celery.service

sudo nano /etc/nginx/sites-available/tbsubject
```
server {
    listen 80 default_server;
    listen [::]:80 default_server;

    client_max_body_size 5G;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;

        proxy_set_header Host $host;
        proxy_set_header Connection "";
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        proxy_buffering off;
    }
}
```

sudo ln -s /etc/nginx/sites-available/tbsubject /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx