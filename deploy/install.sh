#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
INSTALL_DIR="/opt/mywebapp"
DB_PASSWORD="${MYWEBAPP_DB_PASSWORD:-changeme}"

apt-get update
apt-get install -y python3 python3-venv python3-pip postgresql nginx

useradd -r -s /bin/false app 2>/dev/null || true
useradd -m -s /bin/bash -G sudo student 2>/dev/null || true
echo "student:12345678" | chpasswd
chage -d 0 student
useradd -m -s /bin/bash -G sudo teacher 2>/dev/null || true
echo "teacher:12345678" | chpasswd
chage -d 0 teacher

useradd -m -s /bin/bash operator 2>/dev/null || true
usermod -aG adm operator
echo "operator:12345678" | chpasswd
chage -d 0 operator

echo "operator ALL=(ALL) NOPASSWD: /bin/systemctl start mywebapp.service, /bin/systemctl stop mywebapp.service, /bin/systemctl restart mywebapp.service, /bin/systemctl status mywebapp.service, /usr/sbin/nginx -s reload" > /etc/sudoers.d/operator
chmod 440 /etc/sudoers.d/operator

sudo -u postgres psql -c "CREATE USER app WITH PASSWORD '$DB_PASSWORD';" 2>/dev/null || true
sudo -u postgres psql -c "CREATE DATABASE mywebapp OWNER app;" 2>/dev/null || true

mkdir -p /etc/mywebapp
mkdir -p "$INSTALL_DIR"
cp -r "$REPO_ROOT/app" "$INSTALL_DIR/"
cp -r "$REPO_ROOT/migrations" "$INSTALL_DIR/"
cp "$REPO_ROOT/app/requirements.txt" "$INSTALL_DIR/"

python3 -m venv "$INSTALL_DIR/venv"
"$INSTALL_DIR/venv/bin/pip" install -r "$INSTALL_DIR/requirements.txt"

cat > /etc/mywebapp/config.yaml << EOF
host: 127.0.0.1
port: 5000

database:
  host: 127.0.0.1
  port: 5432
  name: mywebapp
  user: app
  password: "$DB_PASSWORD"
EOF

chown -R app:app "$INSTALL_DIR"
chown -R app:app /etc/mywebapp

cp "$SCRIPT_DIR/configs/mywebapp.service" /etc/systemd/system/
cp "$SCRIPT_DIR/configs/mywebapp.socket" /etc/systemd/system/
systemctl daemon-reload
systemctl enable mywebapp.socket
systemctl start mywebapp.socket

cp "$SCRIPT_DIR/configs/nginx.conf" /etc/nginx/sites-available/mywebapp
rm -f /etc/nginx/sites-enabled/default
ln -sf /etc/nginx/sites-available/mywebapp /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx

echo "9" > /home/student/gradebook
chown student:student /home/student/gradebook

DEFAULT_USER=$(getent passwd | awk -F: '$3 >= 1000 && $1 != "student" && $1 != "teacher" && $1 != "operator" {print $1; exit}')
if [ -n "$DEFAULT_USER" ]; then
  usermod -L "$DEFAULT_USER"
fi
