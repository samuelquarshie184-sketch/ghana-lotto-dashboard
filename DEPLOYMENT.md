# 🚀 Deployment Guide

## Quick Start (Development)

```bash
cd ghana-lotto-dashboard
pip install -r requirements.txt
bash start.sh
# Opens at http://localhost:5000
```

---

## Docker Deployment (Recommended)

### Prerequisites
- Docker 20.10+
- Docker Compose v2+

### Build & Run

```bash
# Build and start all services
docker compose up -d --build

# Check status
docker compose ps

# View logs
docker compose logs -f web

# Stop
docker compose down
```

The app will be available at `http://localhost:80` (nginx) or `http://localhost:5000` (direct).

### Production Docker Setup

1. **Set environment variables:**
```bash
export FLASK_SECRET_KEY="your-secret-key-here"
export GUNICORN_WORKERS=4
```

2. **Build for production:**
```bash
docker compose -f docker-compose.yml up -d --build
```

3. **Monitor:**
```bash
docker compose logs -f
docker stats
```

---

## Production Server Deployment

### 1. System Requirements
- Ubuntu 22.04+ / Debian 12+ / CentOS 9+
- 2GB RAM minimum (4GB recommended)
- 10GB disk space
- Python 3.11+
- Nginx

### 2. Initial Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3 python3-pip python3-venv nginx

# Create app user
sudo useradd -m -s /bin/bash lottouser
```

### 3. Application Setup

```bash
# Clone/copy app
sudo mkdir -p /opt/ghana-lotto
sudo chown lottouser:lottouser /opt/ghana-lotto
cd /opt/ghana-lotto

# Create virtual environment
sudo -u lottouser python3 -m venv venv
sudo -u lottouser ./venv/bin/pip install -r requirements.txt
```

### 4. Systemd Service

Create `/etc/systemd/system/ghana-lotto.service`:

```ini
[Unit]
Description=Ghana Lotto Analytics Dashboard
After=network.target

[Service]
User=lottouser
Group=lottouser
WorkingDirectory=/opt/ghana-lotto
Environment="PATH=/opt/ghana-lotto/venv/bin"
Environment="FLASK_ENV=production"
Environment="FLASK_SECRET_KEY=change-this-to-random-string"
ExecStart=/opt/ghana-lotto/venv/bin/gunicorn \
    --config /opt/ghana-lotto/gunicorn.conf.py \
    --bind 127.0.0.1:5000 \
    app:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable ghana-lotto
sudo systemctl start ghana-lotto
sudo systemctl status ghana-lotto
```

### 5. Nginx Configuration

Copy and adapt `nginx.conf`:
```bash
sudo cp nginx.conf /etc/nginx/sites-available/ghana-lotto
sudo ln -s /etc/nginx/sites-available/ghana-lotto /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 6. SSL (Let's Encrypt)

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `FLASK_ENV` | `production` | Flask environment |
| `FLASK_SECRET_KEY` | `change-me` | Session secret key |
| `GUNICORN_WORKERS` | `CPU*2+1` | Number of worker processes |
| `GUNICORN_TIMEOUT` | `120` | Worker timeout in seconds |
| `LOG_LEVEL` | `info` | Logging level |

---

## Security Checklist

- [ ] Change `FLASK_SECRET_KEY` to a strong random string
- [ ] Enable HTTPS/SSL
- [ ] Set up firewall (UFW/iptables)
- [ ] Disable root SSH access
- [ ] Set up automated backups of `data/ghana_lotto.db`
- [ ] Configure log rotation
- [ ] Enable fail2ban
- [ ] Regular security updates

### Firewall Setup
```bash
sudo ufw allow 22/tcp   # SSH
sudo ufw allow 80/tcp   # HTTP
sudo ufw allow 443/tcp  # HTTPS
sudo ufw enable
```

---

## Backup & Recovery

### Automated Backup Script
```bash
#!/bin/bash
# /opt/ghana-lotto/backup.sh
BACKUP_DIR="/opt/backups/ghana-lotto"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR
sqlite3 /opt/ghana-lotto/data/ghana_lotto.db ".backup '$BACKUP_DIR/ghana_lotto_$DATE.db'"
# Keep only last 30 days
find $BACKUP_DIR -name "*.db" -mtime +30 -delete
echo "Backup completed: $BACKUP_DIR/ghana_lotto_$DATE.db"
```

Add to crontab:
```bash
0 2 * * * /opt/ghana-lotto/backup.sh
```

---

## Monitoring

### Log Locations
- Application: `journalctl -u ghana-lotto -f`
- Nginx access: `/var/log/nginx/access.log`
- Nginx error: `/var/log/nginx/error.log`

### Health Checks
```bash
curl http://localhost:5000/api/summary
curl http://localhost/health
```

---

## Scaling

For high-traffic deployments:
- Increase `GUNICORN_WORKERS` (formula: `2 * CPU_CORES + 1`)
- Use Redis for caching
- Add a CDN for static assets
- Consider PostgreSQL instead of SQLite for very large datasets
- Use multiple app servers behind a load balancer
