# 🚀 COMPLETE BEGINNER'S DEPLOYMENT GUIDE
## Ghana Lotto Analytics Dashboard

This guide walks you through deploying the dashboard step-by-step.
No prior experience needed — just follow along!

---

## 📋 WHAT YOU'LL NEED

Before we start, make sure you have:

1. **A computer** (Windows, Mac, or Linux)
2. **Internet connection**
3. **A domain name** (optional — you can use the server's IP address)
   - Buy from: Namecheap (~$10/year), Google Domains, or GoDaddy
4. **A server** (where the website will live)
   - Recommended: [DigitalOcean](https://digitalocean.com) ($6/month), [Hetzner](https://hetzner.com) (€4/month), or [Vultr](https://vultr.com) ($6/month)
   - Any Ubuntu 22.04 or 24.04 server will work

---

## 🏠 OPTION A: RUN ON YOUR OWN COMPUTER (Easiest)

### Step 1: Install Python

**Windows:**
1. Go to https://python.org/downloads
2. Click "Download Python 3.11" (or latest)
3. **IMPORTANT**: Check "Add Python to PATH" during installation
4. Click "Install Now"
5. Verify: Open Command Prompt, type `python --version`

**Mac:**
1. Open Terminal
2. Type: `brew install python` (if you have Homebrew)
3. OR download from https://python.org/downloads

**Linux (Ubuntu):**
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv -y
```

### Step 2: Download the Project

```bash
# Create a folder for your projects
mkdir ~/projects
cd ~/projects

# Copy the ghana-lotto-dashboard folder here
# (or use git clone if you have it in a repository)
```

### Step 3: Install Dependencies

```bash
cd ghana-lotto-dashboard

# Create a virtual environment (keeps things clean)
python3 -m venv venv

# Activate it:
# On Mac/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### Step 4: Run It!

```bash
python app.py
```

Open your browser to: **http://localhost:5000**

🎉 **That's it! Your dashboard is running!**

---

## 🌐 OPTION B: DEPLOY TO A SERVER (Recommended for 24/7 access)

### Step 1: Get a Server

1. Go to [DigitalOcean](https://digitalocean.com) (or similar)
2. Create an account
3. Click "Create" → "Droplets"
4. Choose:
   - **OS**: Ubuntu 24.04 LTS
   - **Plan**: Basic — $6/month (1GB RAM is enough)
   - **Region**: Choose closest to you (or closest to your users)
5. Add your SSH key (or create a password)
6. Click "Create Droplet"
7. **Save the IP address** (e.g., `143.198.xxx.xxx`)

### Step 2: Connect to Your Server

**Mac/Linux Terminal:**
```bash
ssh root@YOUR_SERVER_IP
```

**Windows (PowerShell or PuTTY):**
```powershell
ssh root@YOUR_SERVER_IP
```

First time? It will ask to fingerprint — type `yes`.
Enter your password when prompted.

### Step 3: Prepare the Server

Once logged in, run these commands one by one:

```bash
# Update everything (this may take a minute)
apt update && apt upgrade -y

# Install required software
apt install python3 python3-pip python3-venv nginx git ufw -y

# Create a user for the app (never run apps as root!)
adduser --disabled-password --gecos "" lottouser
```

### Step 4: Upload Your Project

**Method A — Using Git (Recommended):**
```bash
# If your code is on GitHub/GitLab:
cd /opt
git clone YOUR_REPO_URL ghana-lotto
cd ghana-lotto
```

**Method B — Using SCP (from your local computer):**
```bash
# On YOUR computer (not the server):
scp -r ghana-lotto-dashboard root@YOUR_SERVER_IP:/opt/ghana-lotto
```

**Method C — Using SFTP with FileZilla:**
1. Download [FileZilla](https://filezilla-project.org)
2. Connect to your server's IP with SFTP
3. Upload the entire `ghana-lotto-dashboard` folder to `/opt/`
4. Rename it to `ghana-lotto`

### Step 5: Set Up the Application

```bash
# Go to the project directory
cd /opt/ghana-lotto

# Set correct ownership
chown -R lottouser:lottouser /opt/ghana-lotto

# Switch to the app user
su - lottouser
cd /opt/ghana-lotto

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Test that it works
python app.py
# (Press Ctrl+C to stop after you see "Running on...")

# Go back to root
exit
```

### Step 6: Create a System Service (keeps it running forever)

```bash
# Create the service file
nano /etc/systemd/system/ghana-lotto.service
```

Paste this (copy from the project's `ghana-lotto.service` file):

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
Environment="FLASK_SECRET_KEY=CHANGE_THIS_TO_ANY_RANDOM_STRING_LIKE_abc123xyz"
ExecStart=/opt/ghana-lotto/venv/bin/gunicorn \
    --config /opt/ghana-lotto/gunicorn.conf.py \
    --bind 127.0.0.1:5000 \
    app:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Save (Ctrl+O, Enter) and exit (Ctrl+X).

Then enable and start:

```bash
# Reload systemd to see the new service
systemctl daemon-reload

# Enable it to start on boot
systemctl enable ghana-lotto

# Start it NOW
systemctl start ghana-lotto

# Check if it's running
systemctl status ghana-lotto
```

You should see **"active (running)"** in green. ✅

### Step 7: Configure Nginx (the web server)

```bash
# Create nginx config
nano /etc/nginx/sites-available/ghana-lotto
```

Paste this:

```nginx
server {
    listen 80;
    server_name YOUR_DOMAIN_OR_IP;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;

    # Static files (fast)
    location /static/ {
        proxy_pass http://127.0.0.1:5000;
        expires 30d;
    }

    # Everything else
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

Replace `YOUR_DOMAIN_OR_IP` with your domain or server IP.

Save and exit, then:

```bash
# Enable the site
ln -s /etc/nginx/sites-available/ghana-lotto /etc/nginx/sites-enabled/

# Remove default site
rm /etc/nginx/sites-enabled/default

# Test nginx config
nginx -t

# Restart nginx
systemctl restart nginx
```

### Step 8: Open the Firewall

```bash
# Allow SSH (so you can still connect!)
ufw allow 22

# Allow HTTP (web traffic)
ufw allow 80

# Allow HTTPS (for SSL)
ufw allow 443

# Enable firewall
ufw enable

# Check status
ufw status
```

### Step 9: Test It!

Open your browser and go to:
- **http://YOUR_SERVER_IP** (if using IP)
- **http://yourdomain.com** (if using a domain)

🎉 **Your dashboard is live on the internet!**

### Step 10: Add SSL (HTTPS) — FREE!

```bash
# Install Certbot
apt install certbot python3-certbot-nginx -y

# Get SSL certificate
certbot --nginx -d yourdomain.com

# It will ask for your email and to agree to terms
# Say yes to redirect HTTP to HTTPS
```

Now your site has a 🔒 padlock! And it's free!

To auto-renew (certificates expire every 90 days):
```bash
certbot renew --dry-run
```

---

## 🤖 BONUS: SET UP TELEGRAM BOT

### Step 1: Create Your Bot

1. Open Telegram
2. Search for **@BotFather**
3. Send `/newbot`
4. Choose a name: `Ghana Lotto Stats`
5. Choose a username: `ghana_lotto_stats_bot` (must end in "bot")
6. **Copy the token** BotFather gives you (looks like: `7123456789:AAE...`)

### Step 2: Configure the Bot

```bash
# On your server, edit the service file
nano /etc/systemd/system/ghana-lotto.service
```

Add this line under `[Service]`:
```ini
Environment="TELEGRAM_BOT_TOKEN=YOUR_TOKEN_HERE"
```

Save and restart:
```bash
systemctl daemon-reload
systemctl restart ghana-lotto
```

### Step 3: Run the Telegram Bot

```bash
# Switch to app user
su - lottouser
cd /opt/ghana-lotto
source venv/bin/activate

# Run the bot
python telegram_bot.py
```

To keep it running forever, create another service:
```bash
exit  # back to root
nano /etc/systemd/system/ghana-telegram.service
```

```ini
[Unit]
Description=Ghana Lotto Telegram Bot
After=network.target

[Service]
User=lottouser
WorkingDirectory=/opt/ghana-lotto
Environment="PATH=/opt/ghana-lotto/venv/bin"
Environment="TELEGRAM_BOT_TOKEN=YOUR_TOKEN_HERE"
Environment="LOCAL_API_URL=http://127.0.0.1:5000"
ExecStart=/opt/ghana-lotto/venv/bin/python telegram_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload
systemctl enable --now ghana-telegram
```

### Step 4: Use Your Bot!

1. Open Telegram
2. Search for your bot username
3. Send `/start`
4. Try commands: `/hot`, `/cold`, `/overdue`, `/random`, etc.

---

## 🔧 COMMON COMMANDS CHEAT SHEET

| What you want to do | Command |
|---|---|
| Check if app is running | `systemctl status ghana-lotto` |
| Restart app | `systemctl restart ghana-lotto` |
| Stop app | `systemctl stop ghana-lotto` |
| View app logs | `journalctl -u ghana-lotto -f` |
| Check nginx status | `systemctl status nginx` |
| Restart nginx | `systemctl restart nginx` |
| View nginx logs | `tail -f /var/log/nginx/error.log` |
| Check disk space | `df -h` |
| Check memory | `free -h` |
| Update the app | `cd /opt/ghana-lotto && git pull` then `systemctl restart ghana-lotto` |

---

## 🚨 TROUBLESHOOTING

### "Site not loading"
```bash
# Check if app is running
systemctl status ghana-lotto

# Check if nginx is running
systemctl status nginx

# Check if port 80 is open
ufw status

# Check nginx config for errors
nginx -t

# Check app logs
journalctl -u ghana-lotto -n 50
```

### "502 Bad Gateway"
The app crashed. Check logs:
```bash
journalctl -u ghana-lotto -n 100
```

### "Permission denied"
```bash
chown -R lottouser:lottouser /opt/ghana-lotto
```

### "Can't connect to server"
- Make sure you're using the right IP address
- Check firewall: `ufw status`
- Make sure SSH port 22 is allowed

---

## 📊 BACKUP YOUR DATA

```bash
# Create backup directory
mkdir -p /opt/backups

# Backup the database
cp /opt/ghana-lotto/data/ghana_lotto.db /opt/backups/backup_$(date +%Y%m%d).db

# Automate with cron (daily at 2am)
crontab -e
# Add: 0 2 * * * cp /opt/ghana-lotto/data/ghana_lotto.db /opt/backups/backup_$(date +\%Y\%m\%d).db
```

---

## 🎉 YOU'RE DONE!

Your dashboard is:
- ✅ Running 24/7 as a system service
- ✅ Served by Nginx with security headers
- ✅ Protected by SSL (HTTPS)
- ✅ Behind a firewall
- ✅ Accessible from anywhere
- ✅ Connected to a Telegram bot

**Your URLs:**
- Dashboard: `https://yourdomain.com`
- Advanced: `https://yourdomain.com/advanced`
- Probability Lab: `https://yourdomain.com/probability`
- Visualizations: `https://yourdomain.com/visualize`
- Alert Center: `https://yourdomain.com/alerts`

---

**Need help?** Check the logs first — they tell you everything!
```bash
journalctl -u ghana-lotto -f   # Watch logs in real-time
```
