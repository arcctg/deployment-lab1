#!/bin/bash

# Laboratory Work №1 Verification Script
# Variant: N=9 (Notes Service, PostgreSQL, Port 5000, Config file)

RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}=== Starting Lab #1 Verification ===${NC}"

# 1. Check Network & API
echo -e "\n${BLUE}[1/4] Checking API & Nginx...${NC}"

check_endpoint() {
    local url=$1
    local accept=$2
    local expected_status=$3
    local description=$4

    status=$(curl -s -o /dev/null -w "%{http_code}" -H "Accept: $accept" "$url")
    if [ "$status" -eq "$expected_status" ]; then
        echo -e "${GREEN}[OK]${NC} $description ($status)"
    else
        echo -e "${RED}[FAIL]${NC} $description (Expected $expected_status, got $status)"
    fi
}

check_endpoint "http://localhost/" "text/html" 200 "Root endpoint (HTML)"
check_endpoint "http://localhost/health/alive" "*/*" 200 "Health Alive"
check_endpoint "http://localhost/health/ready" "*/*" 200 "Health Ready (DB connection)"
check_endpoint "http://localhost/notes" "application/json" 200 "Business logic (JSON)"
check_endpoint "http://localhost/notes" "text/html" 200 "Business logic (HTML)"

# 2. Check System Users
echo -e "\n${BLUE}[2/4] Checking System Users...${NC}"

for user in student teacher operator app; do
    if getent passwd "$user" > /dev/null; then
        echo -e "${GREEN}[OK]${NC} User '$user' exists"
    else
        echo -e "${RED}[FAIL]${NC} User '$user' is missing"
    fi
done

# 3. Check Systemd & Services
echo -e "\n${BLUE}[3/4] Checking Systemd Units...${NC}"

check_unit() {
    if systemctl is-active --quiet "$1"; then
        echo -e "${GREEN}[OK]${NC} Service '$1' is active"
    else
        echo -e "${RED}[FAIL]${NC} Service '$1' is NOT active"
    fi
}

check_unit "nginx"
check_unit "postgresql"
check_unit "mywebapp.socket"
# Note: mywebapp.service might be inactive until first request if using socket activation

# 4. Check Lab Specifics
echo -e "\n${BLUE}[4/4] Checking Lab Requirements...${NC}"

# Check gradebook file
if [ -f /home/student/gradebook ] && [ "$(cat /home/student/gradebook)" == "9" ]; then
    echo -e "${GREEN}[OK]${NC} Gradebook file exists and contains correct N=9"
else
    echo -e "${RED}[FAIL]${NC} Gradebook file is incorrect or missing"
fi

# Check operator sudo permissions
if sudo -l -U operator | grep -q "systemctl restart mywebapp.service"; then
    echo -e "${GREEN}[OK]${NC} Operator has correct sudo permissions"
else
    echo -e "${RED}[FAIL]${NC} Operator sudo permissions are missing"
fi

# Check if config file exists
if [ -f /etc/mywebapp/config.yaml ]; then
    echo -e "${GREEN}[OK]${NC} Configuration file exists at /etc/mywebapp/config.yaml"
else
    echo -e "${RED}[FAIL]${NC} Configuration file is missing"
fi

echo -e "\n${BLUE}=== Verification Complete ===${NC}"
