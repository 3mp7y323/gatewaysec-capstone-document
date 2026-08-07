# KỊCH BẢN VIDEO DEMO — GatewaySec (song ngữ VN/EN)
# DEMO VIDEO SCRIPT — GatewaySec (bilingual)

**Đồ án / Project:** Defense-in-Depth Web Application Security Gateway chống OWASP Top 10 — IAP491.01, FPT University  
**GVHD / Advisor:** Nguyễn Minh Triết · **Nhóm / Team:** Bảo, Hào, Trâm, Sang, Thông, Thiện  
**Mục đích / Purpose:** Video nộp hội đồng + chiếu khi bảo vệ / Submission + defense screening  
**Thời lượng đích / Target length:** ~12–15 phút (Khống chế dưới 15 phút) / ~12–15 mins (Capped under 15 mins)  

> **Quy ước / Convention:** Phần 🎙 là lời đọc/subtitle cho hội đồng (VN + EN). Phần "Màn hình / Screen" và "Ghi chú sản xuất / Production notes" là chỉ dẫn nội bộ cho người quay.  
> **App mục tiêu / Target app:** **OWASP Juice Shop** (`http://juice.gwsec.local:8080`) cùng hệ thống 6 ứng dụng web vhost đằng sau Gateway (`hospital.gwsec.local`, `ecom.gwsec.local`, `qlkho.gwsec.local`, `laptop.gwsec.local`, `anhhung.gwsec.local`, `juice.gwsec.local` trỏ về VIP `192.168.0.210`). Juice Shop chứa đầy đủ lỗ hổng OWASP Top 10 — chuẩn benchmark WAF quốc tế để thực hiện Ablation Study.  

---

## 0. NGUYÊN TẮC QUAY & PHÂN BỔ THỜI GIAN (15 PHÚT MAX)

1. **Phân bổ thời lượng hợp lý:** Tổng thời gian tối đa 15 phút. Dồn thời lượng cho **Act 3 (Ablation Study - 3 phút)** và **Act 4 (AI + XAI - 3.5 phút)** vì đây là 2 phân cảnh thuyết phục và ăn điểm nhất trước Hội đồng.
2. **Thực tế & Trung thực:** Chỉ quay flow đã verified. Các hạng mục pending (§7) sẽ thực hiện Option B (fallback trung thực, trình bày dưới dạng thiết kế & future work) để tránh bị vặn gãy lúc bảo vệ.
3. **Data sạch:** Lọc bỏ IP giả (`5.5.5.5`–`9.9.9.9`) khỏi `verdict.json` và màn hình Wazuh Dashboard trước khi quay.
4. **Tránh tự block:** Trước mỗi take, kiểm tra máy quay/attacker không bị dính rule block cũ (`sudo iptables -L INPUT -n | grep <ATTACKER_IP>`).
5. **Đúng Interface & Tên miền:** Attack/nmap nhắm vào Gateway VIP `192.168.0.210` (hoặc IP LAN `192.168.0.141`) qua interface `ens33` hoặc tên miền `*.gwsec.local:8080`. KHÔNG gửi qua IP ZeroTier (`192.168.140.45`).
6. **Rời rạc & Voiceover:** Quay từng Act thành video file riêng, ghép lại sau. Thu giọng đọc riêng rồi lồng vào clip để đảm bảo âm thanh rõ ràng, không lẫn tiếng gõ phím.

*(Lệnh thao tác chi tiết từng bước xem tại `Runbook_Demo_GatewaySec.md`.)*

---

## BẢN ĐỒ PHÂN CẢNH & PHÂN BỔ THỜI GIAN (TOTAL: 15:00)

| Act | Nội dung / Content | Thời gian / Time | Thời lượng / Duration | Target Ground Truth | Status |
|---|---|---|---|---|---|
| 1 | Kiến trúc 2 mặt phẳng / Two-plane architecture | 0:00–2:00 | 2:00 min | Diagram (may1, may1-backup, wazuhelk, may-Thong) | ✅ Slide |
| 2 | Inline stack L1–L4 & Multi-App Vhosts | 2:00–4:30 | 2:30 min | NFQUEUE q0, Suricata IPS, WAF Docker (:8080), 6 Vhosts, Juice Shop | ✅ Verified |
| 3 | **Ablation study** (50% → 75% → 85%) ⭐ | 4:30–7:30 | 3:00 min | Juice Shop solo vs +WAF vs Full Stack (Tắt WAF bằng Rule Engine Off) | ✅ Verified |
| 4 | **AI out-of-band + auto-block + XAI** ⭐ | 7:30–11:00 | 3:30 min | CICFlowMeter Java, XGB+IF (0.6/0.4), Qwen2.5:3b XAI | ✅ Verified |
| 5 | Telegram HITL | 11:00–12:15 | 1:15 min | Alert 100401 (suspicious) / 100400 (malicious) | ⚠️ §7 (Option B) |
| 6 | HA failover | 12:15–14:00 | 1:45 min | Keepalived VRID 51, weight -60, check_stack.sh, notify.sh | ⚠️ §7 (Option B) |
| 7 | Kết luận & Metrics / Conclusion | 14:00–15:00 | 1:00 min | Số liệu Ablation & Tổng kết ROSI | ✅ Live |

---

## ACT 1 — KIẾN TRÚC / ARCHITECTURE (0:00–2:00 | 2 phút)

**Màn hình / Screen:** Diagram kiến trúc 2 mặt phẳng (Data Plane vs Control/AI Plane) và mô hình phân bổ các node (`may1` 192.168.0.141, `may1-backup` 192.168.0.148, `wazuhelk` 192.168.140.103, máy Thông 192.168.140.88).

**🎙 VN:**
> GatewaySec là hệ thống cổng bảo mật ứng dụng web theo mô hình Defense-in-Depth, xây dựng hoàn toàn từ mã nguồn mở nhằm phòng chống các cuộc tấn công trong danh mục OWASP Top 10. Kiến trúc hệ thống được chia làm hai mặt phẳng độc lập.
> Mặt phẳng thứ nhất là Data Plane — nằm trực tiếp trên luồng gói tin, bao gồm bốn lớp bảo mật nối tiếp: lọc gói tin ở cấp kernel, IPS mạng, tường lửa WAF định tuyến đa ứng dụng (Multi-App Reverse Proxy), và các ứng dụng web đích.
> Mặt phẳng thứ hai là Control & AI Plane — chạy hoàn toàn bất đồng bộ (out-of-band). Mặt phẳng này thu thập lưu lượng thụ động, phân tích bằng học máy để phát hiện bất thường, rồi ra lệnh cho Data Plane chặn IP độc hại. Việc tách AI ra khỏi đường đi gói tin là một quyết định kiến trúc cốt lõi nhằm tối ưu độ trễ cho người dùng.

**🎙 EN:**
> GatewaySec is an open-source, defense-in-depth web application security gateway designed to mitigate OWASP Top 10 threats. Its architecture isolates operations into two independent planes.
> The first plane is the inline Data Plane, handling direct traffic through four layered defenses: kernel-level packet filtering, network IPS, a Multi-App Reverse Proxy WAF, and the protected target applications.
> The second plane is the out-of-band Control & AI Plane. It inspects mirrored traffic asynchronously using machine learning, issuing dynamic block rules back to the gateway. Decoupling AI from the packet path is a deliberate design choice that prevents latency bottlenecks.

---

## ACT 2 — INLINE STACK L1–L4 & MULTI-APP ROUTING (2:00–4:30 | 2.5 phút) ✅

**Mục tiêu / Goal:** Chứng minh 4 lớp phòng thủ đang hoạt động thực tế trên gateway `may1`, khả năng định tuyến WAF đa ứng dụng (`gwsec-vhosts.conf` với 6 vhosts), và lưu lượng hợp lệ truy cập `juice.gwsec.local:8080` & `hospital.gwsec.local:8080` thành công qua VIP `192.168.0.210`.

**Màn hình / Screen (Thao tác trên may1):**
1. Mở trình duyệt truy cập `http://juice.gwsec.local:8080` (Juice Shop) và `http://hospital.gwsec.local:8080` (Bệnh viện) qua VIP Gateway.
2. Terminal `may1`: Cho thấy iptables NFQUEUE queue 0 (`sudo iptables -L INPUT -n | grep NFQUEUE`).
3. Terminal `may1`: Cho thấy Suricata IPS service active (`systemctl status suricata`).
4. Terminal `may1`: Cho thấy WAF container `gatewaysec-waf` (`owasp/modsecurity-crs:nginx`) đang UP và kiểm tra vhosts (`cat /home/sang/waf/gwsec-vhosts.conf`).
5. Terminal `may1`: Curl kiểm tra status code 200 từ `juice.gwsec.local:8080` & `hospital.gwsec.local:8080`.
6. (Tùy chọn) Gửi payload SQLi thử nghiệm (`http://juice.gwsec.local:8080/rest/products/search?q=test%27%20OR%201=1--`) → WAF trả về **403 Forbidden**.

**🎙 VN:**
> Đây là bốn lớp phòng thủ đang vận hành thực tế trên gateway. Lớp một sử dụng iptables với cơ chế NFQUEUE (queue 0) để chuyển gói tin từ kernel lên không gian người dùng. Lớp hai là Suricata 8.0.5 chạy ở chế độ NIPS nội tuyến. Lớp ba là ModSecurity kết hợp OWASP Core Rule Set đóng gói trong Docker container tại thư mục `/home/sang/waf`, quản lý định tuyến đa tên miền (Multi-App Virtual Hosts) cho 6 ứng dụng web độc lập. Lớp bốn là các ứng dụng web đằng sau, điển hình là OWASP Juice Shop và Bệnh viện Element-trac. Truy cập hợp lệ qua tên miền juice.gwsec.local:8080 diễn ra bình thường trên đúng vhost, trong khi request chứa SQL injection bị WAF chặn ngay lập tức với mã 403.

**🎙 EN:**
> These are the four active defense layers on the gateway. Layer one employs iptables with NFQUEUE (queue 0) to pass packets from kernel space to user space. Layer two is Suricata 8.0.5 running as an inline NIPS. Layer three consists of ModSecurity and OWASP CRS inside Docker at `/home/sang/waf`, handling multi-tenant virtual host routing for 6 independent applications. Layer four represents the downstream web applications, including OWASP Juice Shop and Element-trac Hospital. Legitimate requests route cleanly to their respective vhosts like juice.gwsec.local:8080, while a SQL injection request is instantly blocked by the WAF with a 403 status code.

---

## ACT 3 — ABLATION STUDY (4:30–7:30 | 3 phút) ⭐ CẢNH ĂN ĐIỂM / KEY DEMO

**Mục tiêu / Goal:** Đưa ra bằng chứng định lượng khẳng định hiệu quả của kiến trúc Defense-in-Depth. Đội pentest thực hiện quét cùng một tập payload (Burp Suite / sqlmap / nikto) vào Juice Shop qua 3 kịch bản cấu hình (WAF kiêm nhiệm Reverse Proxy nên tắt WAF bằng cách chuyển `MODSEC_RULE_ENGINE: Off` thay vì ngắt container Nginx):

| Kịch bản / Scenario | Cấu hình / Config | Tỉ lệ phát hiện / Detection |
|---|---|---|
| A | Chỉ Juice Shop (tắt Suricata IPS + Rule Engine WAF = Off, giữ Nginx Proxy) | ~50% |
| B | Juice Shop + ModSecurity WAF (Rule Engine = On, vẫn tắt Suricata IPS) | ~75% |
| C | Full Stack 4 lớp (Suricata IPS + WAF + AI) | ~85% |

**🎙 VN:**
> Để đánh giá hiệu quả của mô hình phòng thủ nhiều lớp, nhóm thực hiện thực nghiệm Ablation Study: giữ nguyên tập payload tấn công và đo đạc tỉ lệ phát hiện qua ba cấu hình khác nhau. Do container WAF đồng thời đảm nhận vai trò Reverse Proxy chuyển tiếp ứng dụng, nhóm vô hiệu hoá lớp WAF ở kịch bản A bằng cách tắt ModSecurity Rule Engine nhưng vẫn duy trì Nginx forward proxy.
> Ở kịch bản A — chỉ dựa vào cơ chế bảo vệ nội tại của ứng dụng — tỉ lệ phát hiện đạt khoảng năm mươi phần trăm. Khi bật lại lớp WAF ở kịch bản B, tỉ lệ chặn tăng lên bảy mươi lăm phần trăm nhờ các luật CRS định sẵn. Khi kích hoạt toàn bộ bốn lớp cùng bộ máy AI ở kịch bản C, hệ thống đạt tỉ lệ phát hiện khoảng tám mươi lăm phần trăm. Kết quả này chứng minh mỗi lớp phòng thủ đều đóng góp giá trị đo đạc được, và không một lớp đơn lẻ nào đủ sức thay thế toàn bộ hệ thống.

**🎙 EN:**
> To validate our multi-layered approach, we conducted an Ablation Study by firing an identical set of attack payloads across three test configurations. Since the WAF container also functions as a reverse proxy, we disabled WAF inspection in Scenario A by setting the ModSecurity Rule Engine to Off while keeping Nginx active.
> In Scenario A — relying solely on application-level logic — the detection rate was around fifty percent. In Scenario B — re-enabling the WAF rule engine — detection rose to seventy-five percent by leveraging signature-based CRS rules. In Scenario C — engaging all four layers alongside our out-of-band AI — detection reached eighty-five percent. This quantitative proof confirms that each layer contributes distinct defense capability, and no single mechanism is sufficient on its own.

---

## ACT 4 — AI OUT-OF-BAND + AUTO-BLOCK + XAI (7:30–11:00 | 3.5 phút) ⭐

**Màn hình & Luồng thao tác (Real-time demo):**
1. Attacker thực hiện quét nhanh `sudo nmap -Pn -sS -T4 --top-ports 100 --min-rate 1000 192.168.0.210` qua interface `ens33`.
2. Trên `may1`: Dịch vụ `rolling-ai.service` gọi script `/home/sang/rolling_ai_pipeline.sh`, chụp pcap 60s, dùng Java CICFlowMeter trích xuất 78 đặc trưng flow và đẩy file CSV sang `wazuhelk@192.168.140.103`.
3. Trên `wazuhelk`: Mô hình Late Fusion (XGBoost + Isolation Forest, trọng số 0.6/0.4) đưa ra verdict ghi vào `/var/log/ai-engine/verdict.json`.
4. Wazuh Manager phân loại rule:
   - **Rule 100401** (Level 7 - Suspicious / Port scan): Giữ Human-in-the-loop, đẩy alert Telegram.
   - **Rule 100400** (Level 12 - Malicious / XGB >= 0.9): Kích hoạt Active Response (`gwsec-drop v3`) đẩy lệnh chặn IP về `may1`.
5. Kiểm tra terminal `may1`: IP attacker đã xuất hiện trong iptables DROP rule.
6. Wazuh Dashboard & XAI: **Rule 100600** kích hoạt `custom-ollama.py`, gọi Qwen2.5:3b qua Ollama (node Thông `192.168.140.88`) kết hợp RAG `mitre_kb.json` để hiển thị giải thích 3 phần bằng tiếng Việt trên Dashboard.

**🎙 VN:**
> Khi kẻ tấn công thực hiện quét cổng, tiến trình capture thụ động rolling-ai sử dụng công cụ Java CICFlowMeter để trích xuất 78 đặc trưng luồng mạng rồi truyền về máy giám sát. Tại đây, bộ đôi mô hình XGBoost và Isolation Forest kết hợp theo cơ chế Late Fusion để đưa ra điểm số đe dọa.
> Cảnh báo được chia làm hai mức độ. Với hành vi quét cổng thuộc Rule 100401 ở mức 7, hệ thống xếp vào dạng khả nghi để con người xem xét. Với các cuộc tấn công rõ ràng thuộc Rule 100400 ở mức 12 khi điểm XGBoost đạt từ chín mươi phần trăm, Active Response lập tức gửi lệnh chặn IP về gateway để áp dụng iptables DROP.
> Cuối cùng, mô hình Qwen 2.5 3B kết hợp kỹ thuật RAG tạo ra bản giải thích ba phần bằng tiếng Việt ngay trên Wazuh Dashboard, giúp quản trị viên nắm bắt bản chất mối đe dọa một cách trực quan.

**🎙 EN:**
> When port scanning occurs, the passive rolling-ai service extracts 78 flow features using Java CICFlowMeter and transmits them to the monitoring node. The AI engine combines XGBoost and Isolation Forest via Late Fusion (weighted 0.6 to 0.4) to calculate a threat score.
> Alerts are handled at two severity tiers. Reconnaissance triggering Rule 100401 at level 7 is flagged as suspicious for human review. Clear attacks triggering Rule 100400 at level 12 — where XGBoost confidence exceeds ninety percent — automatically invoke Active Response to push an iptables DROP command back to the gateway.
> Concurrently, Qwen 2.5 3B with RAG generates a structured, three-part explanation in Vietnamese on the Wazuh Dashboard, enabling operators to comprehend the attack context immediately.

---

## ACT 5 — TELEGRAM HITL (11:00–12:15 | 1.25 phút)

**Màn hình / Screen:** Giao diện ứng dụng Telegram nhận cảnh báo từ `custom-telegram.py`.
- **Cảnh báo nghi vấn (Rule 100401):** Hiển thị nội dung phân tích tiếng Việt cùng 2 nút tương tác `[🛑 Block IP]` và `[✅ Ignore]`.
- **Cảnh báo độc hại (Rule 100400):** Thông báo IP đã được tự động chặn (Notify-only).

**🎙 VN (Phương án B - Fallback trung thực):**
> Song song với dashboard, các sự cố bảo mật được gửi trực tiếp về Telegram. Với hành vi khả nghi, hệ thống cung cấp giao diện tương tác gồm hai nút bấm giúp quản trị viên nhanh chóng đưa ra quyết định chặn hoặc bỏ qua. Với sự cố mức độ nghiêm trọng đã được tự động xử lý, Telegram đóng vai trò kênh nhật ký tức thời. Mỗi tin nhắn đều tích hợp tóm tắt từ mô hình XAI và cơ chế khử trùng lặp trong cửa sổ 10 phút để tránh gây quá tải thông báo.

**🎙 EN:**
> Security events are forwarded concurrently to Telegram. For suspicious activity, the message provides interactive buttons allowing operators to block or ignore the IP manually. For automatically mitigated threats, Telegram serves as a real-time notification log. Each alert incorporates AI-generated summaries and a 10-minute de-duplication window to prevent alert fatigue.

---

## ACT 6 — HA FAILOVER (12:15–14:00 | 1.75 phút)

**Màn hình / Screen:**
1. Trạng thái ban đầu: `may1` là MASTER (priority 150), `may1-backup` là BACKUP (priority 100), VRID 51. VIP `192.168.0.210` gắn trên `ens33` của `may1`.
2. Giả lập sự cố: Dừng container WAF trên `may1` (`cd /home/sang/waf && docker compose stop`).
3. Kịch bản chuyển giao: Script `/etc/keepalived/check_stack.sh` kiểm tra `http://localhost:8080` thất bại, giảm weight -60 (độ ưu tiên `may1` tụt từ 150 xuống 90 < 100).
4. Trong khoảng 3 giây, `may1-backup` nhận diện mất MASTER, tự động nhận VIP `192.168.0.210`. Script `/etc/keepalived/notify.sh` trên backup kích hoạt toàn bộ stack Suricata, rolling-ai và WAF Docker.
5. Kiểm tra từ máy khách: Refresh trang `http://juice.gwsec.local:8080` qua VIP `192.168.0.210` — ứng dụng tiếp tục hoạt động mượt mà.

**🎙 VN:**
> Để đảm bảo tính sẵn sàng cao, hệ thống triển khai mô hình Active-Passive với Keepalived trên giao diện ens33. Gateway chính giữ vai trò Master nắm giữ địa chỉ VIP 192.168.0.210. Khi lớp WAF gặp sự cố, script kiểm tra chéo sẽ hạ điểm ưu tiên của nút chính xuống dưới ngưỡng dự phòng. Trong vòng chưa đầy ba giây, gateway dự phòng tiếp quản địa chỉ VIP và kích hoạt toàn bộ stack phòng thủ thông qua notify script. Dịch vụ web hoàn toàn không bị gián đoạn.

**🎙 EN:**
> High availability is achieved through an Active-Passive Keepalived deployment on the ens33 interface. The primary gateway acts as Master holding VIP 192.168.0.210. When a WAF failure is detected, a health-check script drops the primary's priority weight below the backup node. Within three seconds, the backup node claims the VIP and brings up the complete security stack via execution scripts. Web service remains uninterrupted.

**Talking Point chuyên sâu (Dành cho phần tranh luận với Hội đồng):**
> **VN:** "HA cho Security Gateway đòi hỏi duy trì trạng thái an ninh (Stateful Security HA) phức tạp hơn HA ứng dụng thông thường. Ở phiên bản hiện tại, hệ thống đã đảm bảo tính liên tục của dịch vụ web. Việc đồng bộ danh sách IP đã bị chặn giữa hai nút gateway sau chuyển giao đang được nhóm định hướng hoàn thiện ở giai đoạn phát triển tiếp theo."
> **EN:** "Stateful Security HA is inherently more complex than standard application failover. While our current implementation guarantees continuous web service availability, synchronizing the dynamic blocklist state between nodes during failover represents our immediate roadmap focus."

---

## ACT 7 — KẾT LUẬN & METRICS (14:00–15:00 | 1 phút)

**Màn hình / Screen:** Slide tổng hợp chỉ số hiệu năng và bảng thống kê kết quả thực nghiệm.

**🎙 VN:**
> Tóm lại, hệ thống GatewaySec đã chứng minh hiệu quả của mô hình phòng thủ nhiều lớp: nâng tỉ lệ phát hiện tấn công từ khoảng năm mươi phần trăm ở lớp ứng dụng đơn lẻ lên tới tám mươi lăm phần trăm khi kích hoạt đầy đủ bốn lớp. Sự kết hợp giữa các luật cứng NIPS/WAF và bộ máy AI out-of-band giúp phát hiện chính xác, hạn chế ảnh hưởng đến độ trễ hệ thống, đồng thời cung cấp khả năng giải thích bằng ngôn ngữ tự nhiên và tính sẵn sàng cao. Em xin chân thành cảm ơn quý thầy cô đã lắng nghe.

**🎙 EN:**
> In summary, GatewaySec validates the effectiveness of defense-in-depth architecture — boosting threat detection from fifty percent at the isolated application layer to eighty-five percent across the complete stack. Integrating deterministic NIPS/WAF rules with an out-of-band AI engine delivers accurate protection with minimal latency impact, supported by explainable AI and high availability. Thank you for your time and attention.

---

## 7. QUYẾT ĐỊNH KĨ THUẬT VÀ PHƯƠNG ÁN DỰ PHÒNG (§7)

Để đảm bảo tính nhất quán tuyệt đối giữa kịch bản và thực tế chạy demo (chống "diễn láo" theo tinh thần Hallucination Prevention):

1. **Telegram Active Response Button (Act 5):**
   - *Hiện trạng:* Tiến trình `telegram-listener.py` chưa hoàn tất xác thực API với Wazuh Manager.
   - *Quyết định:* **Sử dụng Option B.** Chỉ demo giao diện nhận alert Telegram và 2 nút bấm. Việc thực thi chặn IP đã được minh chứng hoàn chỉnh qua kênh Auto-Block Active Response (Rule 100400) ở Act 4.

2. **Blocklist Sync khi Failover (Act 6):**
   - *Hiện trạng:* Cơ chế đồng bộ bảng `iptables DROP` từ Master sang Backup chưa được tích hợp vào `notify.sh`.
   - *Quyết định:* **Sử dụng Option B.** Demo tập trung vào khả năng sống sót của dịch vụ Web (Web Availability ~3s failover). Trình bày vấn đề đồng bộ stateful blocklist dưới dạng **Key Talking Point & Future Work** — điều này thể hiện sự hiểu biết sâu sắc của nhóm về mặt kĩ thuật trước Hội đồng.

---

## PHỤ LỤC A — BỘ Q&A ỨNG PHÓ BẢO VỆ (COMMITTEE Q&A)

1. **Vì sao đặt AI Out-of-Band mà không đưa Inline?**
   - *Trả lời:* Đưa AI vào inline sẽ làm tăng đáng kể độ trễ (latency) của từng HTTP request và tạo ra rủi ro Single Point of Failure (AI crash sẽ sập toàn bộ gateway). Out-of-band giúp bảo vệ băng thông và giữ cho Data Plane luôn hoạt động ổn định.

2. **Mô hình XAI (Qwen2.5:3b) có bị hallucination (bịa thông tin) không?**
   - *Trả lời:* Nhóm đã kiểm soát rủi ro bịa đặt bằng 3 lớp: (1) Ép ngữ cảnh bằng RAG với cơ sở dữ liệu `mitre_kb.json`, (2) Đặt temperature = 0.3 và cố định khung output 3 phần, (3) Qua thực nghiệm, Llama 3.2 từng bịa định nghĩa kỹ thuật MITRE T1046 trong khi Qwen2.5:3b cho kết quả chính xác nên nhóm đã chọn Qwen. Hơn nữa, XAI chỉ làm nhiệm vụ giải thích cho con người, không tham gia quyết định chặn IP.

3. **Tại sao Isolation Forest không trực tiếp thực hiện Auto-block?**
   - *Trả lời:* Isolation Forest là mô hình học không giám sát dùng để phát hiện bất thường, có tỉ lệ cảnh báo nhầm (False Positive Rate) cao hơn các mô hình học có giám sát. Vì vậy, IF chỉ kích hoạt cảnh báo nghi vấn (Rule 100401) để con người xem xét, duy trì nguyên tắc đánh đổi an toàn. Chỉ XGBoost với độ tin cậy >= 90% mới kích hoạt Auto-block (Rule 100400).

4. **Tại sao lại dùng CICFlowMeter bản Java thay vì Python?**
   - *Trả lời:* Nhóm dùng bản Java nhằm triệt tiêu hiện tượng Train-Serve Skew. Tập dữ liệu huấn luyện CICIDS2017 được trích xuất bằng công cụ Java CICFlowMeter. Việc dùng bản Python ở giai đoạn runtime có thể làm thay đổi tên hoặc thứ tự 78 cột đặc trưng, khiến mô hình AI dự đoán sai lệch.

5. **WAF có gặp hiện tượng False Positive (chặn nhầm) không?**
   - *Trả lời:* Có. Ví dụ các cookie hợp lệ như `laravel_session` hoặc `XSRF-TOKEN` có thể vi phạm một số luật nghiêm ngặt của CRS. Khi gặp trường hợp này, nhóm tinh chỉnh bằng cách dùng `SecRuleUpdateTargetById` để loại trừ đúng tên cookie bị ảnh hưởng thay vì tắt toàn bộ quy tắc.

---

## PHỤ LỤC B — CHECKLIST KIỂM TRA TRƯỚC KHI BẤM RECORD

- [ ] Khai báo file `/etc/hosts` trên máy client/attacker trỏ 6 tên miền `*.gwsec.local` về VIP Gateway `192.168.0.210`.
- [ ] Lọc bỏ các dòng chứa IP thử nghiệm (`5.5.5.5`–`9.9.9.9`) khỏi `/var/log/ai-engine/verdict.json`.
- [ ] Cập nhật file `/home/sang/waf/gwsec-vhosts.conf` với biến thể `server_name domain domain:8080` (§0.3 Runbook) để các vhosts mở đúng app trên browser.
- [ ] Xác nhận Ollama trên node Thông (`192.168.140.88:11434`) đã load sẵn model `qwen2.5:3b`.
- [ ] Đảm bảo máy Kali/Attacker không bị dính iptables DROP từ các đợt test trước (`sudo iptables -D INPUT -s <ATTACKER_IP> -j DROP`).
- [ ] Kiểm tra Suricata (`systemctl is-active suricata`) và WAF Docker (`docker compose ps` tại `/home/sang/waf`) đang chạy bình thường trên `may1`.
- [ ] Kiểm tra Keepalived trên `may1` đang nắm giữ VIP `192.168.0.210` trên `ens33`.
- [ ] Thực hiện nmap/attack trực tiếp vào VIP Gateway `192.168.0.210` (hoặc IP LAN `192.168.0.141`) hay tên miền `juice.gwsec.local:8080` (tránh qua ZeroTier).
- [ ] Mở trước Wazuh Dashboard trên trình duyệt và điều chỉnh bộ lọc log sẵn sàng.
