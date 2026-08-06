# RUNBOOK QUAY DEMO — GatewaySec
# Hướng dẫn từng bước + lệnh cụ thể để quay video demo

**Cách dùng:** làm theo thứ tự §0 → §6. Lệnh viết dạng 1 dòng, KHÔNG comment inline (copy-paste thẳng khỏi lỗi parse). Giải thích nằm ngoài block lệnh.

**Chú thích placeholder (thay bằng giá trị thật của mày trước khi chạy):**
- `<VIP>` = `192.168.0.210`
- `<MAY1_ENS33_IP>` = IP LAN thật của may1 trên ens33 (DHCP, hay đổi — check bằng lệnh §0)
- `<ATTACKER_IP>` = IP máy Kali của Bảo/Trâm 192.168.0.167
- `<GWDIR>` = thư mục chứa docker-compose của WAF/stack trên may1 (xác nhận, vd `~/gatewaysec` hoặc `/opt/gatewaysec`)
- `<JUICE_PORT>` = port Juice Shop sau gateway (mặc định upstream Juice Shop là 3000; sau nginx map port nào thì điền port đó)
- `<THONG_ZT_IP>` = `192.168.140.88` (node XAI của Thông)

> ⚠️ Lệnh nào tao không chắc path/tên service chính xác trên máy mày đều để `<...>` + ghi "xác nhận". Đừng chạy mù — verify trước.

---

## §0. PRE-FLIGHT — kiểm tra trước khi quay (làm 1 lần)

### 0.1. Trên may1 (gateway)
Xác định IP LAN thật:
```
ip -4 addr show ens33 | grep -oP '(?<=inet\s)\d+(\.\d+){3}'
```
Xác nhận VIP đang nằm ở may1 (MASTER):
```
ip addr show ens33 | grep <VIP>
```
Bốn lớp còn sống:
```
suricata -V
sudo systemctl is-active suricata
cd /home/sang/waf/ && docker compose ps
sudo iptables -L INPUT -n --line-numbers | grep -i nfqueue
```
Máy attacker KHÔNG bị block sẵn (nếu có thì gỡ):
```
sudo iptables -L INPUT -n | grep <ATTACKER_IP>
sudo iptables -D INPUT -s <ATTACKER_IP> -j DROP
```

### 0.2. Trên wazuhelk (SIEM + AI engine)
Wazuh sống:
```
sudo systemctl is-active wazuh-manager wazuh-indexer wazuh-dashboard
```
AI pipeline có ghi verdict (đường dẫn đã biết):
```
tail -n 20 /var/log/ai-engine/verdict.json
```
Rolling-ai / integratord đang chạy (xác nhận đúng tên unit/process của mày):
```
ps aux | grep -E 'rolling-ai|cicflowmeter|integratord' | grep -v grep
```

### 0.3. Trên máy Thông (XAI / Qwen) — HAY QUÊN START
Ollama phục vụ + model có mặt:
```
curl -s http://192.168.140.88:11434/api/tags
```
Kỳ vọng thấy `qwen2.5:3b` trong danh sách. Không thấy Ollama chạy thì bảo Thông mở Ollama + `ollama run qwen2.5:3b` 1 lần cho nạp model.

### 0.4. Trên may1-backup (Hào) — chỉ cần cho Act 6
keepalived ở trạng thái BACKUP:
```
sudo systemctl is-active keepalived
sudo grep -E 'state|priority' /etc/keepalived/keepalived.conf
```
Kỳ vọng: `state BACKUP`, `priority 100`.

---

## §1. RESET GIỮA CÁC LẦN QUAY (chạy khi quay lại 1 act)

Gỡ mọi block do lần quay trước để lại (thay `<ATTACKER_IP>`):
```
sudo iptables -D INPUT -s <ATTACKER_IP> -j DROP
```
Xoá dedup XAI để cảnh báo mới kích lại giải thích (nếu bị chặn bởi cửa sổ 10 phút):
```
sudo truncate -s 0 /var/log/ai-engine/xai_dedup.json
```
> Lưu ý: chỉ truncate file dedup, KHÔNG đụng `verdict.json` model đang ghi.

---

## §2. ACT 2 — INLINE STACK L1–L4

**Mở đầu:** browser mở Juice Shop qua VIP:
```
http://<VIP>:<JUICE_PORT>
```
**L1 — iptables/NFQUEUE (INPUT):**
```
sudo iptables -L INPUT -n --line-numbers
```
Chỉ ra dòng có `NFQUEUE` + `--queue-bypass` khi nói lời thoại.

**L2 — Suricata NIPS:**
```
suricata -V
sudo systemctl status suricata --no-pager
```
**L3 — ModSecurity + CRS (Docker):**
```
cd <GWDIR> && docker compose ps
```
Chỉ vào container WAF (modsecurity/nginx) trạng thái `Up`.

**L4 — Juice Shop trả 200:**
```
curl -sk -o /dev/null -w "%{http_code}\n" http://<VIP>:<JUICE_PORT>
```
Kỳ vọng: `200`.

**Chốt attack nhẹ (tùy chọn) — WAF chặn SQLi trả 403:**
```
curl -sk -o /dev/null -w "%{http_code}\n" "http://<VIP>:<JUICE_PORT>/rest/products/search?q=test%27%20OR%201=1--"
```
Kỳ vọng: `403` (ModSecurity chặn). Nếu ra 200 thì payload chưa trúng luật CRS — đổi payload rõ hơn.

---

## §3. ACT 3 — ABLATION STUDY (3 kịch bản)

> Thao tác bật/tắt lớp phải khớp đúng cách nhóm mày cấu hình. Dưới đây là khung; điền lệnh thật của mày vào chỗ `<...>`.

**Kịch bản A — chỉ Juice Shop (tắt WAF + IPS):**
```
sudo systemctl stop suricata
cd <GWDIR> && docker compose stop <WAF_SERVICE_NAME>
```
Rồi chạy bộ pentest (Bảo/Trâm) → ghi lại detection ~50%.

**Kịch bản B — bật lại WAF (vẫn tắt IPS):**
```
cd <GWDIR> && docker compose start <WAF_SERVICE_NAME>
```
Chạy lại cùng bộ pentest → ~75%.

**Kịch bản C — bật full 4 lớp:**
```
sudo systemctl start suricata
```
Chạy lại → ~85%.

**Bộ pentest chuẩn (chạy từ máy attacker, cùng target cả 3 lần):**
```
sqlmap -u "http://<VIP>:<JUICE_PORT>/rest/products/search?q=test" --batch --level=2 --risk=2
```
```
nikto -h http://<VIP>:<JUICE_PORT>
```
Burp/ZAP: chạy cùng 1 scan profile đã lưu, cùng scope, cho cả 3 kịch bản (để so sánh công bằng).

> ⚠️ Cùng payload set + cùng thứ tự cho cả 3 lần, nếu không con số 50/75/85 mất tính so sánh — hội đồng bắt ngay.

---

## §4. ACT 4 — AI OUT-OF-BAND + AUTO-BLOCK + XAI

**Bước 1 — attacker nmap qua ens33 (KHÔNG qua .140.x):**
```
sudo nmap -sS -T4 -p- <MAY1_ENS33_IP>
```
> Phải nhắm `<MAY1_ENS33_IP>` (subnet 192.168.0.0/24) để CICFlowMeter trên ens33 thấy flow.

**Bước 2 — trên wazuhelk, theo dõi verdict AI sinh ra:**
```
tail -f /var/log/ai-engine/verdict.json
```
Kỳ vọng: dòng mới với `srcip = <ATTACKER_IP>` + score.

**Bước 3 — theo dõi alert Wazuh khớp rule:**
```
sudo tail -f /var/ossec/logs/alerts/alerts.json | grep -E '"id":"(100400|100401|100600)"'
```
- `100401` level 7 → suspicious (nmap), human-on-the-loop.
- `100400` level 12 → malicious (xgb≥0.9), auto-block.
- `100600` → kích XAI.

**Bước 4 — chứng minh chặn thật trên may1:**
```
sudo iptables -L INPUT -n | grep <ATTACKER_IP>
```
Kỳ vọng: có dòng `DROP` cho `<ATTACKER_IP>` (do gwsec-drop v3 áp).

**Bước 5 — XAI tiếng Việt trên Dashboard:**
Mở Wazuh Dashboard → Threat Hunting → alert của `<ATTACKER_IP>` → xem field giải thích 3 mục.
Hoặc kiểm nhanh cache XAI:
```
tail -n 30 /var/log/ai-engine/xai_dedup.json
```
Kiểm Qwen thật sự trả lời (test tay trên node Thông):
```
curl -s http://<THONG_ZT_IP>:11434/api/generate -d '{"model":"qwen2.5:3b","prompt":"test","stream":false}'
```
Kỳ vọng: JSON có `response`.

---

## §5. ACT 5 — TELEGRAM HITL

Kiểm bot + listener đang chạy (xác nhận đúng tên process/unit của mày):
```
ps aux | grep -E 'custom-telegram.py|telegram-listener.py' | grep -v grep
```
**Phương án A (đã fix Wazuh API auth):** trong Telegram bấm **[🛑 Block IP]** trên alert suspicious, rồi quay bằng chứng chặn:
```
sudo iptables -L INPUT -n | grep <ATTACKER_IP>
```
Kiểm API auth trước khi tin tưởng (thay `<PASS>`):
```
curl -sk -u wazuh:<PASS> -X GET "https://<WAZUHELK_IP>:55000/security/user/authenticate?raw=true"
```
Kỳ vọng: trả về JWT token (không phải 401).

**Phương án B (fallback):** chỉ quay alert + 2 nút hiện trong Telegram; phần "chặn thật" đã minh hoạ bằng auto-block ở §4 Bước 4. Không bấm nút.

---

## §6. ACT 6 — HA FAILOVER

**Bước 1 — state ban đầu (quay cả 2 máy cạnh nhau):**
Trên may1:
```
sudo systemctl status keepalived --no-pager | grep -E 'Active|MASTER'
ip addr show ens33 | grep <VIP>
```
Trên may1-backup:
```
sudo grep -E 'state|priority' /etc/keepalived/keepalived.conf
```

**Bước 2 — kích failover (chọn 1 trong 2):**
Cách nhẹ (stop WAF → weight −60 → priority 90):
```
cd <GWDIR> && docker compose stop <WAF_SERVICE_NAME>
```
Cách mạnh (kill hẳn may1) — nếu muốn demo "máy chết":
```
sudo systemctl stop keepalived
```

**Bước 3 — quan sát backup lên MASTER (~3s), trên may1-backup:**
```
ip addr show ens33 | grep <VIP>
journalctl -u keepalived -n 20 --no-pager
```
Kỳ vọng: VIP xuất hiện trên may1-backup + log "Entering MASTER STATE".

**Bước 4 — bằng chứng web sống (từ máy client, KHÔNG đổi gì):**
```
curl -sk -o /dev/null -w "%{http_code}\n" http://<VIP>:<JUICE_PORT>
```
Kỳ vọng: `200` — VIP giờ do may1-backup phục vụ.

**Bước 5 — (Phương án A, nếu có Phần D blocklist sync) chứng minh attacker vẫn bị chặn:**
Trên may1-backup:
```
sudo iptables -L INPUT -n | grep <ATTACKER_IP>
```
Kỳ vọng: vẫn có `DROP`. Nếu KHÔNG có → Phần D chưa xong → chuyển sang narrate future work (đừng quay claim sai).

**Khôi phục sau khi quay xong (đưa may1 lại MASTER):**
```
cd <GWDIR> && docker compose start <WAF_SERVICE_NAME>
sudo systemctl start keepalived
```

---

## §7. LỌC IP GIẢ KHỎI METRICS (bắt buộc trước khi lên hình số liệu)

Xem có IP giả không:
```
grep -E '5\.5\.5\.5|6\.6\.6\.6|7\.7\.7\.7|8\.8\.8\.8|9\.9\.9\.9' /var/log/ai-engine/verdict.json
```
Xuất bản sạch (không đụng file gốc) để lấy metrics:
```
grep -Ev '5\.5\.5\.5|6\.6\.6\.6|7\.7\.7\.7|8\.8\.8\.8|9\.9\.9\.9' /var/log/ai-engine/verdict.json > /tmp/verdict_clean.json
```
Nếu dùng jq (verdict là JSON-lines), lọc theo field srcip:
```
jq -c 'select(.srcip | test("^[5-9]\\.[5-9]\\.[5-9]\\.[5-9]$") | not)' /var/log/ai-engine/verdict.json > /tmp/verdict_clean.json
```
> Xác nhận tên field (`srcip` hay `src_ip`) trước khi chạy jq.

---

## §8. TROUBLESHOOTING NHANH

| Triệu chứng | Nguyên nhân hay gặp | Xử lý |
|---|---|---|
| Mất SSH/mất mạng lúc test | Tự block IP mình | `sudo iptables -L INPUT -n \| grep <myIP>` → `iptables -D INPUT -s <IP> -j DROP` |
| nmap không sinh verdict | Nhắm sai interface (.140.x/ens37) | Nhắm `<MAY1_ENS33_IP>` qua ens33 |
| AR chặn không nhả sau timeout | Wazuh restart giữa timer (bug đã biết) | Gỡ tay: `iptables -D INPUT -s <IP> -j DROP` |
| XAI không sinh giải thích mới | Dedup 10 phút còn hiệu lực | `truncate -s 0 /var/log/ai-engine/xai_dedup.json` |
| Qwen không trả lời | Ollama trên máy Thông chưa start | Bảo Thông mở Ollama + `ollama run qwen2.5:3b` |
| Telegram nút không block | Wazuh API auth chưa thông | Dùng phương án B, hoặc fix `PUT /security/users/1` |
| WAF không trả 403 với SQLi | Container dùng file cũ do `sed -i` đổi inode | `docker compose down && docker compose up -d` (KHÔNG reload) |
| Sau failover web chết | notify.sh chưa bật đủ stack trên backup | `journalctl -u keepalived` xem notify chạy tới đâu; check `docker compose ps` trên backup |
| AR rule chạy trên wazuhelk vô hiệu | rule `location=local` | Trỏ rule về `agent 001` (may1) |
