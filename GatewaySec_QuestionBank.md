# GatewaySec — Ngân hàng câu hỏi bảo vệ (full hệ thống)

Từ khái niệm nền tảng nhất tới câu hỏi bẫy thiết kế. Đánh số theo `MÃ.số` để tiện hỏi lại.
Mức độ: [N] Nền tảng · [C] Cơ chế · [D] Thiết kế/Phòng thủ · [B] Bẫy khó.

---

## 0. TỔNG QUAN & KIẾN TRÚC (OV)

- OV.1 [N] Defense-in-Depth là gì? Tại sao cần nhiều lớp thay vì một tường lửa duy nhất?
- OV.2 [N] OWASP Top 10 là gì? Đề tài của em cover trực tiếp những mục nào?
- OV.3 [N] SQL Injection là gì? Cơ chế khai thác cơ bản?
- OV.4 [N] XSS là gì? Phân biệt Stored, Reflected, DOM-based?
- OV.5 [N] CSRF là gì? Khác XSS ở điểm nào?
- OV.6 [N] Phân biệt HIDS, NIDS, NIPS, WAF, SIEM. Hệ của em có những thành phần nào trong số đó?
- OV.7 [C] "Inline data plane" và "out-of-band AI plane" nghĩa là gì? Vẽ lại luồng gói tin.
- OV.8 [D] Tại sao chia thành 4 lớp đúng thứ tự L1→L2→L3→L4? Đổi thứ tự có được không?
- OV.9 [D] Nếu chỉ được giữ 1 lớp, em giữ lớp nào và vì sao?
- OV.10 [D] Điểm khác biệt của đề tài em so với chỉ cài mỗi ModSecurity hoặc mỗi Wazuh?
- OV.11 [B] Một request hợp lệ đi từ client tới Juice Shop và quay về, đi qua chính xác những thành phần nào theo thứ tự?

---

## 1. LỚP L1 — iptables / NFQUEUE (L1)

- L1.1 [N] iptables là gì? Nó là phần mềm hay chỉ là công cụ điều khiển?
- L1.2 [N] netfilter là gì? Quan hệ giữa netfilter và iptables?
- L1.3 [N] Kể tên 5 chain của netfilter và ý nghĩa mỗi chain (PREROUTING, INPUT, FORWARD, OUTPUT, POSTROUTING).
- L1.4 [N] 3 table chính (filter, nat, mangle) dùng để làm gì?
- L1.5 [N] NFQUEUE là gì?
- L1.6 [C] Khi một gói tin bị đẩy vào NFQUEUE, chuyện gì xảy ra tiếp theo? "Verdict" (ACCEPT/DROP) do ai quyết định?
- L1.7 [D] Tại sao em dùng target NFQUEUE để đẩy gói cho Suricata thay vì cho iptables DROP thẳng?
- L1.8 [C] Chain ANTI_SPOOF làm gì? Spoofing IP là gì?
- L1.9 [C] Chain SYN_FLOOD chống tấn công gì? Cơ chế 3-way handshake bị lợi dụng thế nào trong SYN flood?
- L1.10 [C] Em rate-limit SSH bằng module nào của iptables? (`recent` / `limit` / `hashlimit`?) Cơ chế đếm?
- L1.11 [C] `--queue-bypass` nghĩa là gì? Nếu Suricata chết thì gói tin đi đâu?
- L1.12 [D] Fail-open và fail-closed khác nhau thế nào? Em chọn cái nào cho L1→L2, và đánh đổi an ninh gì?
- L1.13 [N] iptables và nftables khác nhau ra sao? Tại sao em vẫn dùng iptables?
- L1.14 [D] Thứ tự các rule trong một chain quan trọng thế nào? Kể một lỗi thứ tự rule (hook ordering) em từng gặp.
- L1.15 [B] Tại sao UFW không được xuất hiện trong hệ thống? (Gợi ý: nó làm gì với rule NFQUEUE?)
- L1.16 [C] Active Response chặn IP bằng cách chèn rule iptables ở đâu trong chuỗi chain? Đảm bảo nó được đánh giá trước rule ACCEPT bằng cách nào?

---

## 2. LỚP L2 — Suricata NIPS (L2)

- L2.1 [N] Suricata là gì?
- L2.2 [N] Phân biệt IDS và IPS. Ở đây em chạy chế độ nào?
- L2.3 [C] Suricata của em hook vào luồng gói tin qua đâu? (NFQUEUE ở chain nào?)
- L2.4 [D] Tại sao em chỉ hook INPUT chain, không chạy bidirectional (cả egress)? Đây là hạn chế hay lựa chọn có chủ đích?
- L2.5 [C] Egress traffic được ai giám sát nếu Suricata chỉ soi INPUT? (Gợi ý: CICFlowMeter)
- L2.6 [N] DPI (Deep Packet Inspection) là gì?
- L2.7 [C] Một rule/signature của Suricata có cấu trúc thế nào? Cho ví dụ một field (msg, content, sid).
- L2.8 [N] Suricata vs Snort khác gì? Vì sao chọn Suricata?
- L2.9 [C] Suricata phát hiện được loại tấn công nào mà ModSecurity không thấy, và ngược lại?
- L2.10 [D] Tại sao pin cứng version 8.0.5? Em gặp bug version-specific nào?
- L2.11 [B] Nếu attacker gửi payload đúng lúc Suricata restart và `--queue-bypass` cho gói đi qua, hệ thống còn lớp nào chặn được không?

---

## 3. LỚP L3 — ModSecurity + OWASP CRS (L3)

- L3.1 [N] ModSecurity là gì? WAF là gì?
- L3.2 [C] ModSecurity của em chạy ở dạng nào? (module nhúng nginx/apache hay reverse proxy trong Docker?)
- L3.3 [N] OWASP CRS (Core Rule Set) là gì? Quan hệ với ModSecurity?
- L3.4 [N] **Các pattern/rule để nhận diện SQLi, XSS... được lưu ở đâu?** (đường dẫn file rule, trong container hay host?)
- L3.5 [C] Một SecRule cơ bản có cú pháp thế nào? Giải thích `SecRule ARGS ... "@rx ..." `.
- L3.6 [C] Paranoia Level trong CRS là gì? Tăng PL thì đánh đổi gì?
- L3.7 [C] Anomaly Scoring mode là gì? Khác chế độ chặn tức thì (traditional) ra sao? Ngưỡng anomaly score mặc định?
- L3.8 [C] Khi payload bị chặn, mã 403 được trả về từ thành phần nào?
- L3.9 [D] False positive cookie (laravel_session, XSRF-TOKEN bị trigger luật SQLi/XSS) xảy ra do đâu? Em xử lý thế nào?
- L3.10 [C] Multi-vhost host-based routing hoạt động thế nào để 6 domain cùng đi qua 1 WAF? (`server_name`, `proxy_set_header Host`)
- L3.11 [B] `sub_filter` và `Accept-Encoding ""` trong config để làm gì? Vì sao phải tắt nén?
- L3.12 [B] Directive `allow` cho socket.io là lỗ hổng bypass thế nào? Sửa thành `pass` khác gì?
- L3.13 [C] Vì sao sửa file bằng `sed` xong phải `docker compose down/up` chứ không `reload` được? (inode)
- L3.14 [D] WAF chặn theo signature nên có thể bị bypass bằng obfuscation. Em có cơ chế nào bù lại? (Gợi ý: AI Engine)

---

## 4. LỚP L4 — Web apps / Juice Shop (L4)

- L4.1 [N] OWASP Juice Shop là gì? Tại sao chọn nó làm target?
- L4.2 [D] Juice Shop cố ý có lỗ hổng, vậy nó nằm ở L4 để làm gì trong kiến trúc phòng thủ?
- L4.3 [N] Reverse proxy là gì? Nginx đứng ở vị trí nào so với WAF và app?
- L4.4 [C] 6 app khác stack (Node, React SPA, PHP, Laravel, ASP.NET) làm sao cùng chạy sau 1 gateway?
- L4.5 [N] "Security by Design" ở tầng ứng dụng nghĩa là gì? Cho ví dụ (parameterized query, output encoding).
- L4.6 [C] WebSocket upgrade header cần cho app nào và vì sao?

---

## 5. AI ENGINE (AI)

- AI.1 [N] CICFlowMeter là gì? Nó thu thập gì và tạo ra output gì?
- AI.2 [C] "Passive libpcap trên ens33" nghĩa là gì? Nó có nằm trên đường gói tin không?
- AI.3 [N] 78 feature là gì? Nguồn của bộ feature này? (CICIDS2017)
- AI.4 [B] Tại sao bắt buộc dùng CICFlowMeter bản Java, không dùng bản Python pip? (train-serve skew)
- AI.5 [N] XGBoost là gì? Gradient boosting hoạt động theo nguyên lý nào?
- AI.6 [N] Isolation Forest là gì? Cô lập điểm bất thường bằng random partition nghĩa là sao?
- AI.7 [C] Late-fusion là gì? Weight 0.6/0.4 giữa XGBoost và IF nghĩa là gì?
- AI.8 [D] Tại sao XGBoost được phép auto-block mà Isolation Forest chỉ alert-only? (số liệu precision 0.60, recall 0.31, F1 0.41)
- AI.9 [C] Ngưỡng ≥0.9 auto-block và ≥0.5 alert được chọn dựa trên gì? Đổi ngưỡng ảnh hưởng thế nào tới FPR/FNR?
- AI.10 [N] CICIDS2017 là dataset gì? Ưu và nhược khi dùng nó?
- AI.11 [B] XGBoost đạt 99.89% accuracy offline, nhưng ablation end-to-end chỉ ~85%. Hai con số này đo cái gì khác nhau?
- AI.12 [D] Supervised (XGBoost) và anomaly detection (IF) đảm nhận vai trò gì khác nhau? Tại sao cần cả hai?
- AI.13 [C] Hệ thống phát hiện Zero-day bằng cơ chế nào?
- AI.14 [C] rolling_ai_pipeline làm gì trong chuỗi xử lý?
- AI.15 [D] Vì sao Isolation Forest có FPR cao? Điều đó dẫn tới quyết định thiết kế nào?
- AI.16 [C] Chống overfitting và đánh giá mô hình bằng cách nào? (train/val/test split, cross-validation)
- AI.17 [B] AI chạy out-of-band nên có độ trễ phát hiện. Attacker có kịp hoàn thành tấn công trước khi bị chặn không? Em giảm rủi ro này thế nào?

---

## 6. SIEM / WAZUH / ACTIVE RESPONSE (WZ)

- WZ.1 [N] SIEM là gì? Wazuh là gì? Wazuh khác EDR chỗ nào?
- WZ.2 [C] Kiến trúc Wazuh gồm những thành phần nào? (agent, manager, indexer, dashboard)
- WZ.3 [C] analysisd, remoted, execd, integratord mỗi tiến trình làm gì?
- WZ.4 [N] Decoder và Rule trong Wazuh khác nhau thế nào?
- WZ.5 [C] Rule 100400, 100401, 100600 mỗi cái trigger khi nào và làm gì?
- WZ.6 [N] Level của rule (12 vs 7) nghĩa là gì?
- WZ.7 [C] Active Response là gì? Script gwsec-drop làm gì cụ thể?
- WZ.8 [D] Tại sao quyết định block đặt ở analysisd (wazuhelk) nhưng thực thi block ở execd (may1)? Lợi ích của tách rời này?
- WZ.9 [B] Nếu wazuhelk (máy ra quyết định) chết, thì các IP đã bị chặn còn bị chặn không? Còn IP mới thì sao?
- WZ.10 [N] FIM (File Integrity Monitoring) là gì? Dùng để phát hiện gì? (web shell, malware)
- WZ.11 [D] Wazuh 4.13.1 pin cứng vì lý do gì? Bug agent enroll-loop là gì và em fix ra sao?
- WZ.12 [B] Sự cố duplicate agent name (manager hang + ZeroTier unstable) xảy ra thế nào? Cách xử lý?
- WZ.13 [C] Wazuh API RBAC là gì? Vì sao đổi mật khẩu service account xong phải test lại bằng curl ngay? (cached JWT)
- WZ.14 [C] Agent enroll (001, 003) hoạt động thế nào? Agent giao tiếp với manager qua cổng/giao thức nào?

---

## 7. XAI — Giải thích bằng AI (XAI)

- XAI.1 [N] XAI (Explainable AI) là gì? Tại sao một hệ IDS cần nó?
- XAI.2 [N] Ollama là gì?
- XAI.3 [N] Qwen2.5:3b Q4 là model gì? "Q4 quantization" nghĩa là gì và đánh đổi gì?
- XAI.4 [N] RAG là gì? mitre_kb.json được dùng thế nào trong luồng XAI?
- XAI.5 [D] Tại sao chọn Qwen2.5:3b mà không phải Llama 3.2? (bằng chứng hallucination T1046)
- XAI.6 [C] DEDUP 1 XAI mỗi IP mỗi 10 phút (DEDUP_WINDOW=600) để làm gì? Vì sao cache ở /var/log/ai-engine chứ không ở /var/ossec/integrations?
- XAI.7 [C] Prompt 3-section tiếng Việt gồm những phần nào? temp 0.3 và num_predict 400 ảnh hưởng gì tới output?
- XAI.8 [B] Nếu model XAI trả về một MITRE ID sai (hallucinate), hệ thống có cơ chế nào chống lan truyền thông tin sai không?

---

## 8. HIGH AVAILABILITY (HA)

- HA.1 [N] HA là gì? Phân biệt active-passive và active-active. Em dùng cái nào?
- HA.2 [N] keepalived là gì? VRRP là gì?
- HA.3 [C] VIP (Virtual IP) là gì? Cơ chế floating IP khi failover?
- HA.4 [C] MASTER priority 150 vs BACKUP priority 100 quyết định điều gì? VRID 51 là gì?
- HA.5 [D] VRRP multicast và unicast khác nhau khi nào? Quyết định dùng cái nào phụ thuộc yếu tố gì? (cùng L2 subnet?)
- HA.6 [C] notify.sh làm gì khi máy chuyển sang MASTER? Liệt kê các bước lifecycle (iptables, Suricata, WAF, AI).
- HA.7 [D] Tại sao HA cho security gateway khó hơn HA cho web server thường? (stateful runtime là gì ở đây?)
- HA.8 [B] "Golden talking point" Phần D: vì sao một attacker đã bị chặn trước failover phải vẫn bị chặn sau failover? Blocklist sync giải quyết thế nào?
- HA.9 [N] Split-brain là gì? Kiến trúc của em tránh nó bằng gì?
- HA.10 [C] Failover ~3s được đo bằng cách nào? Kịch bản demo (kill may1 → Hào lên MASTER)?

---

## 9. HẠ TẦNG — ZeroTier & Docker (INF)

- INF.1 [N] ZeroTier là gì? Overlay network là gì?
- INF.2 [D] Tại sao dùng ZeroTier (192.168.140.0/24) làm control plane, tách khỏi data plane?
- INF.3 [C] ZeroTier mã hóa bằng gì? (Salsa20/Poly1305, Curve25519) Điều này thêm độ trễ ở mức nào?
- INF.4 [N] Docker là gì? Container khác VM thế nào?
- INF.5 [D] Vì sao deploy hybrid: network/kernel plane native, application plane trong Docker? Không Docker hết được à?
- INF.6 [C] docker-compose đóng vai trò gì trong việc quản lý WAF và app?
- INF.7 [B] Nếu attacker phát hiện dải ZeroTier và tấn công qua đó thay vì qua ens33 thì sao? Traffic ZeroTier có qua L1→L3 không?

---

## 10. KIỂM THỬ & ĐÁNH GIÁ (EV)

- EV.1 [N] Ablation study là gì? Con số 50% → 75% → 85% nghĩa là gì?
- EV.2 [N] Định nghĩa Confusion Matrix, TP/TN/FP/FN.
- EV.3 [N] Precision, Recall, F1-Score, FPR, FNR: công thức và ý nghĩa thực tế trong bối cảnh IDS.
- EV.4 [C] Trong an ninh, giữa Precision và Recall cái nào quan trọng hơn? Tùy tình huống thế nào?
- EV.5 [N] sqlmap, nmap, Burp Suite, OWASP ZAP mỗi công cụ dùng để làm gì trong pentest?
- EV.6 [C] Kịch bản attack simulation của nhóm gồm những gì? Chạy từ đâu tới đâu? (Kali → ens33)
- EV.7 [C] Vì sao nmap phải đi qua ens33 chứ không qua ZeroTier hay ens37 mới trigger được XAI?
- EV.8 [N] ROSI, ARO, ALE, SLE là gì? Công thức liên hệ giữa chúng?
- EV.9 [D] Metrics target (≥95% detection, <5% FPR, ≤100ms latency) đo ở đâu, đo thế nào? Đã đạt chưa?
- EV.10 [B] verdict.json chứa IP test giả (5.5.5.5–9.9.9.9). Vì sao phải lọc trước khi báo cáo metrics?

---

## 11. CÂU HỎI BẪY & THIẾT KẾ SÂU (TRAP)

- TRAP.1 Điểm nghẽn (bottleneck) của toàn hệ thống nằm ở đâu? Nếu tải tăng gấp 10 lần, lớp nào sập trước?
- TRAP.2 Single Point of Failure còn sót lại ở đâu sau khi đã có HA? (wazuhelk? webserver? Thông's node?)
- TRAP.3 Nếu node XAI của Thông tắt, phần nào của hệ thống ngừng hoạt động, phần nào vẫn chạy?
- TRAP.4 False positive chặn nhầm khách hàng thật thì quy trình xử lý ra sao? (HITL Telegram whitelist)
- TRAP.5 Tại sao không để Isolation Forest tự động block luôn cho nhanh?
- TRAP.6 Kiến trúc này scale lên 100+ host được không? Cần đổi gì?
- TRAP.7 Nếu bỏ hẳn AI Engine, hệ thống mất khả năng gì cụ thể? (so với chỉ WAF+IPS)
- TRAP.8 DevSecOps có phải trọng tâm đề tài không? Nếu hội đồng hỏi "CI/CD security pipeline của em đâu" thì trả lời sao?
- TRAP.9 Suricata inline + iptables blocklist + AI flow-state, ba cái này là "stateful". Điều đó gây khó khăn gì cho việc backup/restore và failover?
- TRAP.10 Nếu attacker dùng "low-and-slow" (gửi request rất thưa để né ngưỡng rate-limit và flow-based detection) thì lớp nào bắt được?
- TRAP.11 Vì sao đề tài gọi là "runtime SecOps / Defense-in-Depth" chứ không phải "DevSecOps"? Ranh giới ở đâu?
- TRAP.12 Nếu chỉ có 5 phút để một người mới hiểu hệ thống của em, em vẽ sơ đồ và giải thích thế nào?

---

## GỢI Ý CÁCH LUYỆN

1. Che đáp án, tự trả lời miệng từng câu như đang đứng trước hội đồng, bấm giờ.
2. Câu nào ngập ngừng quá 5 giây thì đánh dấu, đó là lỗ hổng kiến thức.
3. Ưu tiên nhóm [D] và [B] vì đó là chỗ hội đồng đào sâu để phân biệt "hiểu thật" và "làm theo hướng dẫn".
4. Mỗi câu [N] phải trả lời được trong 1–2 câu, gọn và chính xác. Lắp bắp ở câu nền tảng là mất điểm nặng nhất.
