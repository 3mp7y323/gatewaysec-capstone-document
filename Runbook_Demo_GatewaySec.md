# RUNBOOK DEMO KĨ THUẬT — GatewaySec
# Hướng dẫn từng bước + Lệnh thực thi chính xác (Ground Truth Verified)

**Cách dùng:** Thực hiện lần lượt theo các mục từ §0 đến §8. Các lệnh trong block mã nguồn đã được tối ưu thành 1 dòng, KHÔNG chứa comment inline để đảm bảo copy-paste trực tiếp trên Linux Terminal.

**Thông số cấu hình Ground Truth (Node may1):**
- **VIP Gateway:** `192.168.0.210`
- **Tên miền ứng dụng (Domain Vhosts):** `juice.gwsec.local`, `hospital.gwsec.local`, `ecom.gwsec.local`, `qlkho.gwsec.local`, `laptop.gwsec.local`, `anhhung.gwsec.local` (Port 8080)
- **Node may1 (Master) IP ens33:** `192.168.0.141`
- **Node may1-backup (Backup) IP ens33:** `192.168.0.148` (ZeroTier: `192.168.140.227`)
- **Node wazuhelk (SIEM / AI):** `192.168.140.103`
- **Node Thông (XAI / Ollama):** `192.168.140.88` (Port 11434)
- **WAF Directory:** `/home/sang/waf` (Container: `gatewaysec-waf`, Service: `waf`)
- **Vhosts Config:** `/home/sang/waf/gwsec-vhosts.conf`
- **NFQUEUE Queue:** `0` (Suricata IPS `-q 0`)

---

## §0. PRE-FLIGHT — KIỂM TRA TRƯỚC KHI QUAY (Thực hiện 1 lần)

### 0.1. Cấu hình File `/etc/hosts` trên may1, máy Khách & Kali Attacker
Đảm bảo **tất cả các máy** (bao gồm `may1`, máy client/quay phim và Kali) phân giải đúng tên miền về VIP `192.168.0.210` (tránh lỗi curl trả mã `000` do không phân giải được host):

```bash
echo "192.168.0.210 juice.gwsec.local hospital.gwsec.local ecom.gwsec.local qlkho.gwsec.local laptop.gwsec.local anhhung.gwsec.local" | sudo tee -a /etc/hosts
```

*Nếu test nhanh trên `may1` mà chưa sửa `/etc/hosts`, dùng Host header:*
```bash
curl -sk -o /dev/null -w "%{http_code}\n" -H "Host: juice.gwsec.local:8080" http://192.168.0.210:8080
```

### 0.2. Kiểm tra trên may1 (Gateway Master)
Xác nhận IP ens33 và VIP `192.168.0.210`:
```bash
ip -4 addr show ens33
```
Xác nhận 4 lớp phòng thủ và các dịch vụ cốt lõi đang hoạt động:
```bash
suricata -V && sudo systemctl is-active suricata && cd /home/sang/waf && docker compose ps && sudo iptables -L INPUT -n --line-numbers | grep -i nfqueue
```
Kỳ vọng: Suricata 8.0.5 active, `gatewaysec-waf` container Up (healthy), iptables có rule NFQUEUE queue 0.

Gỡ block cũ cho IP Kali/Attacker (nếu có):
```bash
sudo iptables -D INPUT -s <ATTACKER_IP> -j DROP 2>/dev/null || true
```

### 0.3. Cấu hình Nginx Multi-App Vhosts Routing (`gwsec-vhosts.conf`)
Cập nhật `server_name` bao gồm cả tên miền dạng CÓ port `:8080` (`domain domain:8080`) để tránh Nginx nhảy về default_server khi truy cập qua Browser:

```bash
sudo tee /home/sang/waf/gwsec-vhosts.conf >/dev/null <<'EOF'
upstream be_anhhung  { server 192.168.140.221:8081; }
upstream be_laptop   { server 192.168.140.221:8084; }
upstream be_ecom     { server 192.168.140.221:8083; }
upstream be_qlkho    { server 192.168.140.221:8085; }
upstream be_hospital { server 192.168.140.221:8086; }
upstream be_juice    { server 192.168.140.221:8082; }

map $http_upgrade $connection_upgrade { default upgrade; "" close; }

server {
    listen 8080; server_name laptop.gwsec.local laptop.gwsec.local:8080;
    location / {
        proxy_pass http://be_laptop; proxy_set_header Host laptop.gwsec.local:8080;
        proxy_set_header Accept-Encoding ""; proxy_http_version 1.1;
        sub_filter "192.168.140.221:8084" "laptop.gwsec.local:8080"; sub_filter_once off; sub_filter_types *;
    }
}
server {
    listen 8080; server_name anhhung.gwsec.local anhhung.gwsec.local:8080;
    location / {
        proxy_pass http://be_anhhung; proxy_set_header Host anhhung.gwsec.local:8080;
        proxy_set_header Upgrade $http_upgrade; proxy_set_header Connection $connection_upgrade;
        proxy_set_header Accept-Encoding ""; proxy_http_version 1.1;
        sub_filter "192.168.140.221:8081" "anhhung.gwsec.local:8080"; sub_filter_once off; sub_filter_types *;
    }
}
server {
    listen 8080; server_name ecom.gwsec.local ecom.gwsec.local:8080;
    location / {
        proxy_pass http://be_ecom; proxy_set_header Host ecom.gwsec.local:8080;
        proxy_set_header Accept-Encoding ""; proxy_http_version 1.1;
        sub_filter "192.168.140.221:8083" "ecom.gwsec.local:8080"; sub_filter_once off; sub_filter_types *;
    }
}
server {
    listen 8080; server_name qlkho.gwsec.local qlkho.gwsec.local:8080;
    location / {
        proxy_pass http://be_qlkho; proxy_set_header Host qlkho.gwsec.local:8080;
        proxy_set_header Accept-Encoding ""; proxy_http_version 1.1;
        sub_filter "192.168.140.221:8085" "qlkho.gwsec.local:8080"; sub_filter_once off; sub_filter_types *;
    }
}
server {
    listen 8080; server_name hospital.gwsec.local hospital.gwsec.local:8080;
    location / {
        proxy_pass http://be_hospital; proxy_set_header Host hospital.gwsec.local:8080;
        proxy_set_header Upgrade $http_upgrade; proxy_set_header Connection $connection_upgrade;
        proxy_set_header Accept-Encoding ""; proxy_http_version 1.1;
        sub_filter "192.168.140.221:8086" "hospital.gwsec.local:8080"; sub_filter_once off; sub_filter_types *;
    }
}
server {
    listen 8080; server_name juice.gwsec.local juice.gwsec.local:8080;
    location / {
        proxy_pass http://be_juice; proxy_set_header Host juice.gwsec.local:8080;
        proxy_set_header Upgrade $http_upgrade; proxy_set_header Connection $connection_upgrade;
        proxy_set_header Accept-Encoding ""; proxy_http_version 1.1;
        sub_filter "192.168.140.221:8082" "juice.gwsec.local:8080"; sub_filter_once off; sub_filter_types *;
    }
}
EOF
```

Restart container WAF và kiểm tra cú pháp Nginx:
```bash
cd /home/sang/waf && sudo docker compose down && sudo docker compose up -d && sleep 4 && sudo docker exec gatewaysec-waf nginx -t
```

Kiểm tra định tuyến tên miền trực tiếp:
```bash
curl -sk -o /dev/null -w "%{http_code}\n" http://juice.gwsec.local:8080 && curl -sk -o /dev/null -w "%{http_code}\n" http://hospital.gwsec.local:8080
```
Kỳ vọng: Cả 2 đều trả về `200`.

### 0.4. Kiểm tra trên wazuhelk (SIEM & AI Engine)
Xác nhận trạng thái Wazuh Manager và log verdict AI:
```bash
sudo systemctl is-active wazuh-manager wazuh-indexer wazuh-dashboard && sudo tail -n 10 /var/log/ai-engine/verdict.json
```

### 0.5. Kiểm tra trên máy Thông (XAI / Qwen2.5:3b)
Kiểm tra Ollama API phản hồi và đã load model `qwen2.5:3b`:
```bash
curl -s http://192.168.140.88:11434/api/tags | grep qwen2.5:3b
```

### 0.6. Kiểm tra trên may1-backup (Backup Node)
Xác nhận Keepalived ở trạng thái BACKUP (Priority 100):
```bash
sudo systemctl is-active keepalived && sudo grep -E 'state|priority' /etc/keepalived/keepalived.conf
```

---

## §1. RESET GIỮA CÁC LẦN QUAY (Chạy lại khi recode 1 Act)

Xóa rule block IP attacker cũ trên `may1`:
```bash
sudo iptables -D INPUT -s <ATTACKER_IP> -j DROP 2>/dev/null || true
```

Xóa cache dedup XAI để cho phép kích hoạt giải thích mới:
```bash
sudo truncate -s 0 /var/log/ai-engine/xai_dedup.json
```

---

## §2. ACT 2 — INLINE STACK L1–L4 (Chạy thật trên may1)

**Bước 1:** Kiểm tra truy cập ứng dụng qua tên miền vhost `http://juice.gwsec.local:8080` (hoặc dùng Host header):
```bash
curl -sk -o /dev/null -w "%{http_code}\n" -H "Host: juice.gwsec.local:8080" http://192.168.0.210:8080
```
Kỳ vọng: `200` (OWASP Juice Shop phản hồi tốt).

**Bước 2:** Hiển thị L1 - Kernel NFQUEUE Filtering:
```bash
sudo iptables -L INPUT -n --line-numbers | grep NFQUEUE
```

**Bước 3:** Hiển thị L2 - Suricata NIPS Service:
```bash
sudo systemctl status suricata --no-pager
```

**Bước 4:** Hiển thị L3 - ModSecurity WAF Docker Container & Vhosts Config:
```bash
cd /home/sang/waf && sudo docker compose ps && sudo docker exec gatewaysec-waf nginx -t
```

**Bước 5:** Demo chặn SQLi trực tiếp qua WAF (Trả về 403 Forbidden):
```bash
curl -sk -o /dev/null -w "%{http_code}\n" -H "Host: juice.gwsec.local:8080" "http://192.168.0.210:8080/rest/products/search?q=test%27%20OR%201=1--"
```
Kỳ vọng: `403`.

---

## §3. ACT 3 — ABLATION STUDY (Thực hiện trên may1 & Kali Attacker)

### Kịch bản A: Chỉ ứng dụng Juice Shop (Tắt WAF + Suricata)
```bash
sudo systemctl stop suricata && cd /home/sang/waf && docker compose stop waf
```
Chạy bộ tool pentest từ Kali (sqlmap/nikto) nhắm vào tên miền `http://juice.gwsec.local:8080` -> Tỉ lệ phát hiện ~50%.

### Kịch bản B: Juice Shop + WAF (Bật lại WAF, vẫn tắt Suricata)
```bash
cd /home/sang/waf && docker compose start waf
```
Chạy lại bộ tool pentest từ Kali -> Tỉ lệ phát hiện ~75%.

### Kịch bản C: Full Stack 4 Lớp (Bật toàn bộ Suricata + WAF)
```bash
sudo systemctl start suricata
```
Chạy lại bộ tool pentest từ Kali -> Tỉ lệ phát hiện ~85%.

Lệnh quét sqlmap chuẩn qua tên miền:
```bash
sqlmap -u "http://juice.gwsec.local:8080/rest/products/search?q=test" --batch --level=2 --risk=2
```

---

## §4. ACT 4 — AI OUT-OF-BAND + AUTO-BLOCK + XAI

**Bước 1:** Attacker (Kali) thực hiện quét port qua interface `ens33`:
```bash
sudo nmap -sS -T4 -p- 192.168.0.141
```

**Bước 2:** Trên `wazuhelk`, kiểm tra log verdict AI vừa tính toán:
```bash
tail -f /var/log/ai-engine/verdict.json
```

**Bước 3:** Trên `wazuhelk`, kiểm tra Wazuh Alert kích hoạt rule tương ứng:
```bash
sudo tail -f /var/ossec/logs/alerts/alerts.json | grep -E '"id":"(100400|100401|100600)"'
```

**Bước 4:** Trên `may1`, xác nhận Active Response đã áp rule iptables DROP cho IP Attacker:
```bash
sudo iptables -L INPUT -n | grep <ATTACKER_IP>
```
Kỳ vọng: Thấy dòng `DROP all -- <ATTACKER_IP> 0.0.0.0/0`.

**Bước 5:** Mở Wazuh Dashboard xem kết quả XAI bằng tiếng Việt hoặc test trực tiếp endpoint Ollama trên node Thông:
```bash
curl -s http://192.168.140.88:11434/api/generate -d '{"model":"qwen2.5:3b","prompt":"Tóm tắt sự cố nmap scan","stream":false}'
```

---

## §5. ACT 5 — TELEGRAM HITL (Option B - Fallback trung thực)

Kiểm tra tiến trình dịch vụ Telegram bot đang chạy trên `wazuhelk`:
```bash
ps aux | grep -E 'custom-telegram.py|telegram-listener.py' | grep -v grep
```
Mở ứng dụng Telegram quay giao diện cảnh báo chứa nút `[🛑 Block IP]` và `[✅ Ignore]`.

---

## §6. ACT 6 — HA FAILOVER (Thao tác trên may1 & may1-backup)

**Bước 1:** Kiểm tra trạng thái VIP `192.168.0.210` ban đầu trên `may1` (Master):
```bash
ip addr show ens33 | grep 192.168.0.210
```

**Bước 2:** Giả lập sự cố lớp WAF trên `may1` làm rớt health-check (`check_stack.sh` giảm weight -60):
```bash
cd /home/sang/waf && docker compose stop waf
```

**Bước 3:** Kiểm tra VIP `192.168.0.210` tự động chuyển sang `may1-backup` (~3 giây):
```bash
ssh sang@192.168.0.148 "ip addr show ens33 | grep 192.168.0.210"
```
Kỳ vọng: VIP hiển thị trên interface ens33 của `may1-backup`.

**Bước 4:** Kiểm tra ứng dụng Juice Shop vẫn truy cập bình thường qua tên miền VIP (hoặc dùng Host header):
```bash
curl -sk -o /dev/null -w "%{http_code}\n" -H "Host: juice.gwsec.local:8080" http://192.168.0.210:8080
```
Kỳ vọng: `200`.

**Bước 5:** Khôi phục trạng thái Master cho `may1` sau khi quay xong:
```bash
cd /home/sang/waf && docker compose start waf
```

---

## §7. LỌC DATA GIẢ KHỎI METRICS

Trước khi chụp hình số liệu đưa vào slide hoặc video demo, thực hiện lọc các IP thử nghiệm (`5.5.5.5`–`9.9.9.9`):
```bash
grep -Ev '5\.5\.5\.5|6\.6\.6\.6|7\.7\.7\.7|8\.8\.8\.8|9\.9\.9\.9' /var/log/ai-engine/verdict.json > /tmp/verdict_clean.json
```

---

## §8. BẢNG TROUBLESHOOTING KĨ THUẬT QUAY DEMO

| Triệu chứng | Nguyên nhân | Cách xử lý nhanh |
|---|---|---|
| Mã `000` khi curl `http://juice.gwsec.local:8080` | Máy chạy curl chưa phân giải tên miền `juice.gwsec.local` | Thêm vào `/etc/hosts` (§0.1) hoặc dùng `-H "Host: juice.gwsec.local:8080"` kèm IP `http://192.168.0.210:8080` |
| Mất kết nối SSH tới `may1` | Tự block nhầm IP máy mình | Mở console trực tiếp gỡ: `sudo iptables -F INPUT` |
| Browser mở `hospital.gwsec.local:8080` ra app `anhhung` | Trình duyệt gửi `Host: hospital.gwsec.local:8080` chứa `:8080` nên không khớp `server_name` cũ, bị nảy về `default_server` | Cập nhật `gwsec-vhosts.conf` (§0.3) thêm `domain:8080` vào `server_name` và restart WAF container |
| Quét nmap không sinh AI verdict | Gửi gói qua nhầm IP ZeroTier | Gửi nmap tới IP LAN `192.168.0.141` |
| XAI không sinh bản dịch mới | Đang bị chặn bởi window dedup 10 phút | `sudo truncate -s 0 /var/log/ai-engine/xai_dedup.json` |
| Qwen2.5:3b không phản hồi | Ollama trên máy Thông chưa bật | Chạy `ollama run qwen2.5:3b` trên máy Thông |
| WAF không trả 403 khi gửi SQLi | Container chưa nạp config mới | `cd /home/sang/waf && docker compose restart waf` |
| Sau failover VIP không nảy | Network card mismatch | Kiểm tra interface `ens33` trên file `/etc/keepalived/keepalived.conf` |
