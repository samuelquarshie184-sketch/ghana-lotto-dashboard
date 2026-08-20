# 🚀 DEPLOY ON ORACLE CLOUD FREE TIER
## Complete Beginner's Step-by-Step Guide

**Oracle Cloud Free Tier gives you FOREVER:**
- ✅ 4 CPU cores (ARM Ampere A1)
- ✅ 24 GB RAM
- ✅ 200 GB storage
- ✅ Full Ubuntu server
- ✅ Never expires (not a trial!)

This is more powerful than most $50/month servers!

---

## 📋 STEP 0: WHAT YOU NEED

- [ ] Email address
- [ ] Credit/debit card (for verification — they WON'T charge you)
- [ ] Phone number
- [ ] 30 minutes of time

---

## 🔧 STEP 1: CREATE ORACLE CLOUD ACCOUNT

### 1.1 — Sign Up

1. Go to: **https://www.oracle.com/cloud/free/**
2. Click **"Start for free"**
3. Fill in:
   - Email
   - Password
   - First/Last name
   - Country: **Ghana**
   - Phone number
4. Click **Next**

### 1.2 — Home Address

1. Enter your address
2. Click **Next**

### 1.3 — Payment Verification

1. Enter your credit/debit card details
2. Oracle will make a small **temporary hold** ($1 or equivalent) to verify — it gets refunded within a few days
3. Click **Start my free tier**

### 1.4 — Wait for Activation

- Usually instant, but can take up to 10 minutes
- You'll get a confirmation email

---

## 🖥️ STEP 2: CREATE YOUR FREE SERVER

### 2.1 — Go to Compute Instances

1. In Oracle Cloud console, click the **☰ hamburger menu** (top-left)
2. Click **Compute** → **Instances**
3. Click **Create instance**

### 2.2 — Configure the Instance

**Name:**
- Image name: `ghana-lotto-server` (or whatever you like)

**Placement:**
- Leave default (Availability Domain)

**Image:**
- Click **Change image**
- Select: **Ubuntu**
- Version: **Ubuntu 22.04** (or 24.04)
- Click **Select image**

**Shape (IMPORTANT!):**
- Click **Change shape**
- Select **Ampere** (ARM)
- **Instance shape:** `VM.Standard.A1.Flex`
- **OCPU count:** `4` (max free)
- **Memory (GB):** `24` (max free)
- Click **Select shape**

**Networking:**
- Leave default (it creates a VCN for you)
- Make sure **"Assign a public IP address"** is ✅ checked

**SSH Keys:**
- Select **"Generate a key pair"**
- Click **"Save both keys"** — THIS IS IMPORTANT!
  - You'll download: `ssh-key-xxxx.date.key` (private) and `.pub` (public)
  - **Save these somewhere safe!** You need the private key to connect.

### 2.3 — Create It!

- Scroll down and click **Create**
- Wait ~1 minute for it to be "Running"
- **Copy the Public IP address** (e.g., `140.238.xxx.xxx`)

```
┌─────────────────────────────────────┐
│  Instance information               │
│                                     │
│  Public IP: 140.238.xxx.xxx  ← COPY THIS!
│                                     │
└─────────────────────────────────────┘
```

---

## 🔓 STEP 3: CONNECT TO YOUR SERVER

### 3.1 — Prepare Your SSH Key

The key file you downloaded needs restricted permissions.

**On your computer:**

**Mac/Linux Terminal:**
```bash
# Move the key to .ssh folder
mkdir -p ~/.ssh
mv ~/Downloads/ssh-key-*.key ~/.ssh/oracle-cloud.key

# Fix permissions (REQUIRED!)
chmod 600 ~/.ssh/oracle-cloud.key
```

**Windows PowerShell:**
```powershell
# Move the key
mkdir $env:USERPROFILE\.ssh -Force
Move-Item "$env:USERPROFILE\Downloads\ssh-key-*.key" "$env:USERPROFILE\.ssh\oracle-cloud.key"
```

**Windows PuTTY (Alternative):**
1. Download [PuTTYgen](https://puttygen.org)
2. Load the `.key` file
3. Save as `.ppk` format
4. Use PuTTY to connect with the `.ppk` file

### 3.2 — SSH Into Your Server

**Mac/Linux:**
```bash
ssh -i ~/.ssh/oracle-cloud.key ubuntu@YOUR_PUBLIC_IP
```

**Windows (PowerShell):**
```powershell
ssh -i $env:USERPROFILE\.ssh\oracle-cloud.key ubuntu@YOUR_PUBLIC_IP
```

First time connecting? Type `yes` when asked about fingerprint.

🎉 **You're now inside your server!**

---

## 📦 STEP 4: INSTALL EVERYTHING

Once connected, run these commands **one at a time** (copy-paste each line):

### 4.1 — Update the System
```bash
sudo apt update && sudo apt upgrade -y
```
⏱️ Takes 2-3 minutes. Press Enter if asked about config files.

### 4.2 — Install Python and Tools
```bash
sudo apt install python3 python3-pip python3-venv nginx git -y
```
⏱️ Takes 1-2 minutes. Press Y when asked.

### 4.3 — Verify Python
```bash
python3 --version
```
Should show Python 3.10+ ✅

---

## 📂 STEP 5: UPLOAD YOUR PROJECT

### Option A: Using Git (Recommended if on GitHub)

```bash
sudo mkdir -p /opt/ghana-lotto
cd /opt/ghana-lotto
# If your code is on GitHub:
# git clone https://github.com/YOUR_USERNAME/ghana-lotto-dashboard.git .
```

### Option B: Upload from Your Computer

**From your computer (NEW terminal):**
```bash
# Create a zip of your project on your computer first:
cd ~/ghana-lotto-dashboard
zip -r ../ghana-lotto.zip . -x "venv/*" "__pycache__/*" "*.db"

# Upload to server:
scp -i ~/.ssh/oracle-cloud.key ../ghana-lotto.zip ubuntu@YOUR_PUBLIC_IP:/tmp/
```

**Then on the server:**
```bash
sudo mkdir -p /opt/ghana-lotto
cd /opt/ghana-lotto
sudo unzip /tmp/ghana-lotto.zip
```

### Option C: Copy-Paste Method (No Git, No SCP)

If you can't upload files, create them directly on the server using `nano`:

```bash
sudo mkdir -p /opt/ghana-lotto
cd /opt/ghana-lotto

# Create each file manually:
sudo nano app.py
# Paste the content, Ctrl+O to save, Ctrl+X to exit
# Repeat for each file
```

---

## ⚙️ STEP 6: SET UP THE APPLICATION

### 6.1 — Install Python Dependencies

```bash
cd /opt/ghana-lotto

# Create app user (security!)
sudo useradd -m -s /bin/bash lottouser

# Give ownership
sudo chown -R lottouser:lottouser /opt/ghana-lotto

# Switch to app user
sudo su - lottouser
cd /opt/ghana-lotto

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install requirements
pip install -r requirements.txt

# Test it works
python app.py
# You should see "Running on..."
# Press Ctrl+C to stop

# Go back to root
exit
```

### 6.2 — Create the System Service

```bash
sudo nano /etc/systemd/system/ghana-lotto.service
```

Paste this:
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
Environment="FLASK_SECRET_KEY=my-secret-key-change-me-2024"
ExecStart=/opt/ghana-lotto/venv/bin/gunicorn --workers 4 --bind 127.0.0.1:5000 app:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Save (Ctrl+O, Enter) and exit (Ctrl+X).

### 6.3 — Start the App

```bash
# Reload services
sudo systemctl daemon-reload

# Enable on boot
sudo systemctl enable ghana-lotto

# Start NOW
sudo systemctl start ghana-lotto

# Check status
sudo systemctl status ghana-lotto
```

Should show **"active (running)"** in green ✅

---

## 🌐 STEP 7: CONFIGURE NGINX

### 7.1 — Create Nginx Config

```bash
sudo nano /etc/nginx/sites-available/ghana-lotto
```

Paste this:
```nginx
server {
    listen 80;
    server_name _;

    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;

    location /static/ {
        proxy_pass http://127.0.0.1:5000;
        expires 30d;
    }

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

Save and exit.

### 7.2 — Enable the Site

```bash
# Enable it
sudo ln -s /etc/nginx/sites-available/ghana-lotto /etc/nginx/sites-enabled/

# Remove default
sudo rm -f /etc/nginx/sites-enabled/default

# Test config
sudo nginx -t

# Restart nginx
sudo systemctl restart nginx
```

---

## 🔥 STEP 8: OPEN FIREWALL PORTS (IMPORTANT!)

Oracle has **TWO firewalls** — you must open BOTH!

### 8.1 — Oracle Cloud Console Firewall

1. Go back to Oracle Cloud web console
2. **Networking** → **Virtual Cloud Networks**
3. Click your VCN (named something like "vcn-2024...")
4. Click **Security Lists** on the left
5. Click **Default Security List**
6. Click **Add Ingress Rules**
7. Add these rules:

| Source | Protocol | Destination Port | Description |
|--------|----------|------------------|-------------|
| `0.0.0.0/0` | TCP | `80` | HTTP |
| `0.0.0.0/0` | TCP | `443` | HTTPS |
| `0.0.0.0/0` | TCP | `22` | SSH |

8. Click **Add Ingress Rules**

### 8.2 — Server iptables Firewall

Back on your server via SSH:

```bash
# Check if iptables is blocking port 80
sudo iptables -L -n | grep 80

# If blocked, open it:
sudo iptables -I INPUT -p tcp --dport 80 -j ACCEPT
sudo iptables -I INPUT -p tcp --dport 443 -j ACCEPT

# Make iptables rules permanent
sudo apt install iptables-persistent -y
sudo netfilter-persistent save
```

### 8.3 — Ubuntu UFW Firewall (if enabled)

```bash
# Check status
sudo ufw status

# If active, open ports:
sudo ufw allow 80
sudo ufw allow 443
sudo ufw allow 22
```

---

## 🧪 STEP 9: TEST YOUR DASHBOARD!

Open your browser and go to:

```
http://YOUR_PUBLIC_IP
```

Replace `YOUR_PUBLIC_IP` with the IP from Step 2.3

🎉 **If you see your dashboard — YOU DID IT!**

If not loading:
```bash
# Check app is running
sudo systemctl status ghana-lotto

# Check nginx
sudo systemctl status nginx

# Check logs
sudo journalctl -u ghana-lotto -n 50

# Check if port is listening
sudo ss -tlnp | grep 80
```

---

## 🤖 STEP 10: SET UP TELEGRAM BOT (Optional)

```bash
# Create telegram service
sudo nano /etc/systemd/system/ghana-telegram.service
```

Paste:
```ini
[Unit]
Description=Ghana Lotto Telegram Bot
After=network.target ghana-lotto.service

[Service]
User=lottouser
WorkingDirectory=/opt/ghana-lotto
Environment="PATH=/opt/ghana-lotto/venv/bin"
Environment="TELEGRAM_BOT_TOKEN=YOUR_BOT_TOKEN_HERE"
Environment="LOCAL_API_URL=http://127.0.0.1:5000"
ExecStart=/opt/ghana-lotto/venv/bin/python telegram_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Save and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now ghana-telegram
sudo systemctl status ghana-telegram
```

---

## 🔒 STEP 11: GET FREE SSL (HTTPS)

### Using a Free Domain + SSL

**Free domain options:**
- **DuckDNS** (free subdomain): `yourname.duckdns.org`
- **Free subdomains** from various providers

**Or buy a cheap domain** (~$10/year from Namecheap)

### Set Up DuckDNS (Free)

1. Go to **https://www.duckdns.org**
2. Sign in with Google/GitHub
3. Create a subdomain: `ghana-lotto` → points to your Oracle IP
4. You now have: `ghana-lotto.duckdns.org`

### Install SSL

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx -y

# Get certificate
sudo certbot --nginx -d ghana-lotto.duckdns.org

# Follow prompts:
# - Enter email
# - Agree to terms
# - Yes to redirect HTTP → HTTPS
```

✅ Now your site has `https://` with a padlock!

---

## 💾 STEP 12: SET UP AUTOMATIC BACKUPS

```bash
# Create backup folder
sudo mkdir -p /opt/backups

# Create backup script
sudo nano /opt/ghana-lotto/backup.sh
```

Paste:
```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
cp /opt/ghana-lotto/data/ghana_lotto.db /opt/backups/backup_$DATE.db
# Keep only last 7 days
find /opt/backups -name "*.db" -mtime +7 -delete
echo "Backup done: $DATE"
```

```bash
# Make it executable
sudo chmod +x /opt/ghana-lotto/backup.sh

# Run daily at 3am
sudo crontab -e
# Choose editor (1 for nano)
# Add this line at the bottom:
0 3 * * * /opt/ghana-lotto/backup.sh
```

---

## 📊 USEFUL COMMANDS CHEAT SHEET

| Task | Command |
|------|---------|
| **Check app status** | `sudo systemctl status ghana-lotto` |
| **Restart app** | `sudo systemctl restart ghana-lotto` |
| **View logs** | `sudo journalctl -u ghana-lotto -f` |
| **Check Telegram bot** | `sudo systemctl status ghana-telegram` |
| **Check disk space** | `df -h` |
| **Check RAM** | `free -h` |
| **Update code** (if using Git) | `cd /opt/ghana-lotto && sudo git pull && sudo systemctl restart ghana-lotto` |
| **Check what's on port 80** | `sudo ss -tlnp \| grep 80` |
| **Test nginx config** | `sudo nginx -t` |

---

## ❓ TROUBLESHOOTING

### "Site won't load"
```bash
# 1. Is the app running?
sudo systemctl status ghana-lotto

# 2. Is nginx running?
sudo systemctl status nginx

# 3. Is anything listening on port 80?
sudo ss -tlnp | grep 80

# 4. Check Oracle Cloud firewall (Step 8.1)
# 5. Check iptables (Step 8.2)
```

### "502 Bad Gateway"
App crashed — check logs:
```bash
sudo journalctl -u ghana-lotto -n 100
```

### "Connection refused"
Oracle Cloud firewall might not have port 80 open — go back to Step 8.1.

### "Server is slow to respond"
Oracle free ARM instances sometimes take 1-2 minutes to "wake up" if they've been idle. Just wait.

### "Out of memory" (very unlikely with 24GB!)
```bash
# Check what's using memory
htop

# Reduce gunicorn workers if needed
# Edit the service file and change --workers 4 to --workers 2
sudo systemctl restart ghana-lotto
```

---

## 🎉 CONGRATULATIONS!

Your dashboard is now:
- ✅ Running 24/7 on Oracle Cloud (FREE forever!)
- ✅ Using 4 CPUs and 24GB RAM
- ✅ Protected by Nginx + SSL
- ✅ Accessible from anywhere
- ✅ Backed up daily
- ✅ Connected to Telegram bot (if configured)

**Your URLs:**
- Main: `https://ghana-lotto.duckdns.org/`
- Advanced: `https://ghana-lotto.duckdns.org/advanced`
- Probability: `https://ghana-lotto.duckdns.org/probability`
- Visualize: `https://ghana-lotto.duckdns.org/visualize`
- Alerts: `https://ghana-lotto.duckdns.org/alerts`

---

## 💡 ORACLE CLOUD TIPS

1. **Your instance runs FOREVER** — Oracle never deletes free tier instances
2. **You can stop/start it** — If you stop it, it restarts with same IP
3. **Back up your SSH key** — If you lose it, you'll need Oracle console access to reset
4. **Monitor usage** — Go to Billing → Cost Analysis to verify you're in "Free" tier
5. **4 ARM CPUs is overkill** — Our app uses maybe 0.5 CPU. You could host many more apps!

**Need help?**
```bash
# Real-time logs
sudo journalctl -u ghana-lotto -f

# This shows everything happening in real-time — super useful for debugging!
```
