# KỊCH BẢN VIDEO DEMO — GatewaySec (song ngữ VN/EN)
# DEMO VIDEO SCRIPT — GatewaySec (bilingual)

**Đồ án / Project:** Defense-in-Depth Web Application Security Gateway chống OWASP Top 10 — IAP491.01, FPT University
**GVHD / Advisor:** Nguyễn Minh Triết · **Nhóm / Team:** Bảo, Hào, Trâm, Sang, Thông, Thiện
**Mục đích / Purpose:** video nộp hội đồng + chiếu khi bảo vệ / submission + defense screening
**Thời lượng đích / Target length:** ~8–10 phút (cắt được xuống 5–6 / trimmable to 5–6)

> **Quy ước / Convention:** phần 🎙 là lời đọc/subtitle cho hội đồng (VN + EN). Phần "Màn hình / Screen" và "Ghi chú sản xuất / Production notes" là chỉ dẫn nội bộ cho người quay, không đưa vào video.
> **App mục tiêu / Target app:** **OWASP Juice Shop** (đã thay Bagisto). Đây là app cố ý chứa lỗ hổng OWASP Top 10 — chuẩn de-facto để benchmark WAF, nên ablation study có cơ sở khách quan.

---

## 0. NGUYÊN TẮC QUAY / RECORDING RULES

1. Chỉ quay flow đã verified. Flow pending (§7) thì làm xong trước, hoặc narrate là "future work", không quay cảnh giả vờ chạy.
2. Lọc IP giả `5.5.5.5`–`9.9.9.9` khỏi mọi màn hình `verdict.json` và metrics trước khi quay.
3. Trước mỗi màn attack: kiểm tra máy mình không tự bị block (`iptables -L INPUT | grep <IP>`).
4. nmap/attack đi qua `ens33` (subnet `192.168.0.0/24`), không qua ZeroTier `.140.x` hay NAT `ens37`.
5. Quay từng act thành clip rời, ghép sau. Act fail thì quay lại act đó thôi.
6. Thu narration riêng, ghép sau — sạch hơn thu trực tiếp lúc gõ lệnh.

*(Chi tiết lệnh của từng bước nằm ở file runbook riêng: `Runbook_Demo_GatewaySec.md`.)*

---

## BẢN ĐỒ PHÂN CẢNH / SHOT MAP

| Act | Nội dung / Content | Time | Trạng thái / Status |
|---|---|---|---|
| 1 | Kiến trúc 2 mặt phẳng / Two-plane architecture | 0:00–1:30 | ✅ slide |
| 2 | Inline stack L1–L4 chạy thật / live | 1:30–3:00 | ✅ verified |
| 3 | **Ablation study** (50→75→85%) | 3:00–5:00 | ✅ verified |
| 4 | AI out-of-band + auto-block + XAI | 5:00–7:00 | ✅ verified |
| 5 | Telegram HITL | 7:00–7:45 | ⚠️ §7 |
| 6 | HA failover | 7:45–9:00 | ⚠️ §7 |
| 7 | Kết luận + metrics / Conclusion | 9:00–10:00 | ✅ |

---

## ACT 1 — KIẾN TRÚC / ARCHITECTURE (0:00–1:30)

**Màn hình / Screen:** diagram 2 mặt phẳng + bản đồ node (may1, may1-backup, wazuhelk, máy Thông).

**🎙 VN:**
> GatewaySec là cổng bảo mật ứng dụng web theo mô hình Defense-in-Depth, xây từ mã nguồn mở, chống các tấn công trong OWASP Top 10. Hệ thống chia làm hai mặt phẳng tách biệt.
> Mặt phẳng thứ nhất nằm trực tiếp trên đường đi của gói tin, gồm bốn lớp: lọc gói ở kernel, IPS mạng, tường lửa ứng dụng web, và ứng dụng web lập trình an toàn.
> Mặt phẳng thứ hai chạy song song, không đụng vào gói tin. Nó quan sát lưu lượng một cách thụ động, dùng học máy để phát hiện tấn công, rồi ra lệnh cho lớp phòng thủ chặn IP. Tách AI khỏi đường gói tin là quyết định có chủ đích, phần sau sẽ giải thích tại sao.

**🎙 EN:**
> GatewaySec is an open-source, defense-in-depth security gateway for web applications, built to stop OWASP Top 10 attacks. It splits into two separate planes.
> The first plane sits directly on the packet path. It has four layers: kernel packet filtering, a network IPS, a web application firewall, and the web application itself.
> The second plane runs alongside it and never touches the packet path. It watches traffic passively, uses machine learning to spot attacks, then tells the gateway to block the source IP. Keeping the AI off the packet path is a deliberate choice, and we explain why later.

**Talking point:** nói ngay từ đầu — **AI out-of-band là design choice, không phải hạn chế** / state upfront that out-of-band AI is a design choice, not a limitation.

---

## ACT 2 — INLINE STACK L1–L4 (1:30–3:00) ✅

**Mục tiêu / Goal:** bốn lớp là thật, đang chạy; request hợp lệ đi xuyên qua bình thường.

**Màn hình / Screen (chạy trên may1):**

| Bước / Step | Hiện gì / Show | (lệnh chi tiết ở runbook §2) |
|---|---|---|
| Web sống qua VIP | Browser mở Juice Shop qua VIP → 200 OK | |
| L1 iptables/NFQUEUE | rule NFQUEUE trên INPUT | |
| L2 Suricata | `suricata -V` + service active | |
| L3 ModSecurity+CRS | container WAF up | |
| L4 web app | Juice Shop trả về bình thường | |

**🎙 VN:**
> Đây là bốn lớp đang chạy thật trên gateway. Lớp một dùng iptables với NFQUEUE để đưa gói tin từ kernel lên phân tích. Lớp hai là Suricata 8.0.5 chạy chế độ IPS nội tuyến. Lớp ba là ModSecurity với bộ luật OWASP Core Rule Set, đóng trong Docker. Lớp bốn là ứng dụng web, ở đây là OWASP Juice Shop, sau reverse proxy Nginx. Lưu lượng hợp lệ đi qua cả bốn lớp bình thường — trang web tải thành công như quý thầy cô thấy.

**🎙 EN:**
> These are the four layers running live on the gateway. Layer one uses iptables with NFQUEUE to hand packets from the kernel up for inspection. Layer two is Suricata 8.0.5 in inline IPS mode. Layer three is ModSecurity with the OWASP Core Rule Set, packaged in Docker. Layer four is the web application, here OWASP Juice Shop, behind an Nginx reverse proxy. Legitimate traffic passes all four layers normally, and the site loads, as you can see.

**Chốt attack nhẹ (tùy chọn):** gửi 1 SQLi/XSS đơn giản vào Juice Shop → WAF trả **403** → chứng minh L3 chặn được.
**Optional quick attack:** send a simple SQLi/XSS at Juice Shop → WAF returns **403** → proves L3 blocks it.

**Talking point:** triển khai là **hybrid theo mặt phẳng** — network/kernel = Native, application = Docker. Không dùng framing "edge/core". / Deployment is **hybrid by plane** — network/kernel native, application in Docker. Avoid "edge/core" framing.

---

## ACT 3 — ABLATION STUDY (3:00–5:00) ⭐ CẢNH QUAN TRỌNG NHẤT / MOST IMPORTANT

**Mục tiêu / Goal:** bằng chứng định lượng "defense-in-depth có giá trị". Bảo/Trâm đóng attacker, chạy cùng bộ payload (Burp/ZAP/sqlmap) trên Juice Shop qua 3 cấu hình.

| Kịch bản / Scenario | Cấu hình / Config | Detection |
|---|---|---|
| A | Chỉ Juice Shop (tắt WAF + IPS) / app only | ~50% |
| B | + WAF | ~75% |
| C | Full 4 lớp (+ Suricata + AI) | ~85% |

**🎙 VN:**
> Để chứng minh giá trị của phòng thủ nhiều lớp, nhóm chạy một thực nghiệm ablation: cùng một bộ tấn công, qua ba cấu hình, đo tỉ lệ phát hiện.
> Kịch bản A chỉ dựa vào bản thân ứng dụng — phát hiện khoảng năm mươi phần trăm. Kịch bản B thêm tường lửa ứng dụng web — lên khoảng bảy mươi lăm phần trăm. Kịch bản C là đủ bốn lớp, có thêm AI — đạt khoảng tám mươi lăm phần trăm.
> Mỗi lớp đóng góp một phần. Không lớp nào một mình là đủ.

**🎙 EN:**
> To show the value of layered defense, we ran an ablation study: the same attack set, three configurations, measuring detection rate.
> Scenario A relies on the application alone and catches about fifty percent. Scenario B adds the web application firewall and reaches about seventy-five percent. Scenario C is the full four-layer stack with AI and reaches about eighty-five percent.
> Each layer adds something. No single layer is enough on its own.

> ⚠️ **Data sạch / Clean data:** số 50/75/85 trên hình phải từ run sạch, đã lọc IP giả. / on-screen numbers must come from clean runs with fake IPs filtered.

**Talking point:** payload/tool output đầy đủ ở **pentest appendix**; con số + phân tích ở **Chương 5**. / Full payloads live in the pentest appendix; numbers and analysis in Chapter 5.

---

## ACT 4 — AI OUT-OF-BAND + AUTO-BLOCK + XAI (5:00–7:00) ⭐

**Luồng quay / Flow (chuẩn bị trước 1 lần):**
1. Attacker chạy nmap qua `ens33` vào gateway.
2. Trên wazuhelk: CICFlowMeter (Java, 78-feature) → rolling-ai → AI engine (**XGBoost + Isolation Forest, late-fusion 0.6/0.4**) → verdict.
3. Wazuh Dashboard: **Rule 100401** (level 7, suspicious/nmap) → human-on-the-loop, không auto-block. **Rule 100400** (level 12, malicious, xgb ≥ 0.9) → auto-block.
4. Trên may1: `gwsec-drop v3` → iptables DROP. Chứng minh IP attacker bị chặn.
5. **Rule 100600** → `custom-ollama.py` → **Qwen2.5:3b Q4** + RAG `mitre_kb.json` → giải thích tiếng Việt 3 mục trên Dashboard.

**🎙 VN:**
> Khi kẻ tấn công quét cổng, CICFlowMeter trích bảy mươi tám đặc trưng luồng và đưa vào bộ máy AI gồm hai mô hình: XGBoost cho tấn công đã biết, Isolation Forest cho bất thường chưa từng thấy, kết hợp theo tỉ lệ sáu-bốn.
> Hệ thống phân hai mức. Hành vi khả nghi như quét cổng được gắn cảnh báo mức bảy, giữ con người trong vòng quyết định, chưa chặn. Hành vi độc hại rõ ràng, khi XGBoost đạt độ tin cậy từ chín mươi phần trăm, được gắn mức mười hai và chặn tự động.
> Quyết định chặn đưa ra tập trung ở máy giám sát, nhưng thực thi ngay trên gateway — IP tấn công đã bị iptables chặn, như quý thầy cô thấy.
> Cuối cùng, mô hình Qwen sinh giải thích tiếng Việt ba phần cho mỗi cảnh báo, giúp quản trị viên hiểu bản chất mối đe dọa mà không cần là chuyên gia.

**🎙 EN:**
> When the attacker scans ports, CICFlowMeter extracts seventy-eight flow features and feeds two models: XGBoost for known attacks and Isolation Forest for unseen anomalies, fused at a six-to-four weight.
> The system uses two levels. Suspicious behavior like a port scan gets a level-seven alert and keeps a human in the loop, with no automatic block. Clearly malicious behavior, when XGBoost is at least ninety percent confident, gets level twelve and is blocked automatically.
> The block decision is made centrally on the monitoring node but enforced right on the gateway. The attacker's IP is already dropped by iptables, as you can see.
> Finally, the Qwen model writes a three-part Vietnamese explanation for each alert, so an operator understands the threat without being an expert.

**Talking points (thứ tự ưu tiên khi bị hỏi / priority if asked):**
1. **AI out-of-band by design:** quyết định ở analysisd (wazuhelk), enforce ở execd (may1) qua remoted/ZeroTier. Lý do: latency + tránh single point of failure. AI inline mà chết là sập cả gateway. / decision on analysisd, enforcement on execd via ZeroTier; reason is latency and avoiding a single point of failure.
2. **Isolation Forest không bao giờ auto-block** — FPR cao, chỉ alert; chỉ XGBoost ≥ 0.9 mới chặn. / IF never auto-blocks; only XGBoost ≥ 0.9 does. Deliberate precision/recall trade-off.
3. **Chống XAI bịa (dùng skill hallucination):** Qwen bị ép trả lời theo RAG `mitre_kb.json`, prompt khóa 3 mục, temp 0.3. Bằng chứng chọn model: **Llama 3.2 bịa định nghĩa MITRE T1046**, Qwen2.5:3b không → model selection có bằng chứng. XAI là lớp giải thích, không phải lớp quyết định chặn. / Qwen is grounded on a RAG knowledge base; Llama 3.2 fabricated the definition of T1046, Qwen did not — evidence-based model choice. XAI explains; it does not decide blocks.
4. **Train-serve skew:** dùng đúng **Java CICFlowMeter** cho cả train (CICIDS2017) lẫn serve; bản Python đổi tên/thứ tự cột → lệch feature. / same Java CICFlowMeter for training and serving to avoid feature skew.

---

## ACT 5 — TELEGRAM HITL (7:00–7:45)

**Màn hình / Screen:** Telegram nhận alert.
- Rule 100401 (suspicious): kèm nút **[🛑 Block IP] [✅ Ignore]** — con người quyết.
- Rule 100400 (malicious, đã auto-block): alert-only, không nút.

**🎙 VN:**
> Song song với dashboard, hệ thống đẩy cảnh báo về Telegram. Hành vi khả nghi đi kèm hai nút cho quản trị viên tự quyết chặn hay bỏ qua. Hành vi đã bị chặn tự động thì chỉ báo tin. Mỗi cảnh báo kèm giải thích tiếng Việt do AI sinh, và có chống trùng trong mười phút để khỏi spam.

**🎙 EN:**
> Alongside the dashboard, the system pushes alerts to Telegram. Suspicious activity comes with two buttons so the operator decides to block or ignore. Activity that was already auto-blocked is notify-only. Each alert carries an AI-written Vietnamese explanation and is de-duplicated over ten minutes to avoid spam.

> ⚠️ **NHÁNH PENDING (§7):** nút [🛑 Block IP] chỉ block thật nếu `telegram-listener.py` gọi được Wazuh Active Response API (auth đang kẹt). / the button only blocks for real if the listener can reach the Wazuh AR API (auth pending).

---

## ACT 6 — HA FAILOVER (7:45–9:00)

**Màn hình / Screen:**
1. State ban đầu: may1 = MASTER (priority 150), may1-backup = BACKUP (100), VRID 51, unicast heartbeat trên ens33.
2. Kill: stop WAF container trên may1 (weight −60 → priority 150→90) hoặc kill hẳn may1.
3. Backup lên MASTER ~3s: VIP `192.168.0.210` nhảy sang may1-backup; `notify.sh` bật full stack.
4. Bằng chứng web sống: refresh VIP → vẫn trả HTML.

**🎙 VN (phương án web-sống, luôn đúng):**
> Hệ thống sẵn sàng cao theo mô hình active-passive dùng keepalived. Gateway chính giữ vai trò master và địa chỉ ảo. Khi nhóm chủ động dừng lớp tường lửa trên gateway chính, độ ưu tiên tụt xuống dưới ngưỡng. Trong khoảng ba giây, gateway dự phòng chiếm địa chỉ ảo và tự khởi động toàn bộ stack phòng thủ. Trang web vẫn phục vụ, không gián đoạn.

**🎙 EN:**
> The system is highly available in an active-passive setup with keepalived. The primary gateway holds the master role and the virtual IP. When we deliberately stop the firewall layer on the primary, its priority drops below the threshold. Within about three seconds the backup takes the virtual IP and starts the full defense stack itself. The site keeps serving, with no interruption.

**Talking point vàng / golden talking point:**
> **VN:** HA cho một security gateway khó hơn HA cho web server thường. Web server là stateless. Gateway thì mang trạng thái: Suricata hook kernel inline, iptables giữ danh sách IP đang bị chặn, AI giữ flow state. Chỉ chuyển IP ảo là chưa đủ — nếu không đồng bộ blocklist, kẻ đã bị chặn trên gateway chính sẽ được thả sau failover, tạo lỗ hổng. Đồng bộ trạng thái bảo mật là bắt buộc.
> **EN:** HA for a security gateway is harder than for a plain web server. A web server is stateless. A gateway carries state: Suricata's inline kernel hook, the iptables blocklist, AI flow state. Moving the virtual IP is not enough — without blocklist sync, an attacker blocked on the primary is freed after failover, which is a hole. Security-state sync is mandatory.

> ⚠️ **NHÁNH PENDING (§7):** "attacker vẫn bị chặn sau failover" (blocklist sync, HA Phần D) chưa build xong. / "attacker still blocked after failover" (blocklist sync, HA Part D) is not built yet.

---

## ACT 7 — KẾT LUẬN / CONCLUSION (9:00–10:00)

**🎙 VN:**
> Tổng kết: mô hình nhiều lớp nâng tỉ lệ phát hiện từ khoảng năm mươi phần trăm khi chỉ có ứng dụng, lên khoảng tám mươi lăm phần trăm khi đủ bốn lớp. Hệ thống phát hiện tấn công OWASP Top 10 tự động, chặn gần thời gian thực, giải thích tiếng Việt có kiểm soát để tránh bịa, tích hợp giám sát tập trung và sẵn sàng cao.
> Hướng tiếp theo: đồng bộ đầy đủ blocklist khi failover, hoàn thiện phản hồi qua Telegram, và tăng độ phủ MITRE ATT&CK.

**🎙 EN:**
> To conclude: layered defense raises detection from about fifty percent with the application alone to about eighty-five percent with all four layers. The system detects OWASP Top 10 attacks automatically, blocks in near real time, explains in Vietnamese with controls against fabrication, and adds centralized monitoring and high availability.
> Next steps: full blocklist sync on failover, finishing the Telegram response path, and wider MITRE ATT&CK coverage.

**Số liệu chốt (chỉ khi data sạch) / closing numbers (clean data only):** ablation 50→75→85% · ROSI ~1,334% (Report IV) · SLE ~$25,000.

---

## 7. QUYẾT ĐỊNH TRƯỚC KHI QUAY / DECIDE BEFORE RECORDING — 2 NHÁNH PENDING

Xử lý trung thực, không diễn láo — video là Critical output. / Handle honestly; the video is a Critical output.

### 7.1. Telegram Block button (Act 5)

| | A — nếu kịp fix Wazuh API auth | B — fallback (an toàn) |
|---|---|---|
| Quay | Bấm [🛑 Block IP] → quay `iptables ... grep <IP>` thấy DROP → full loop | Chỉ quay alert + 2 nút (UI thật); enforcement demo bằng auto-block 100400 ở Act 4 |
| Narration | "operator bấm chặn, IP bị chặn ngay trên gateway" | "cảnh báo kèm nút cho quản trị viên quyết; chặn tự động cho hành vi độc hại đã minh hoạ ở phần trước" |
| Rủi ro hội đồng | 0 nếu chạy thật | 0 — không claim cái chưa chạy |

**Fix mở khóa A:** đổi pass user `wazuh` (id 1) — KHÔNG dùng `wazuh-wui` — qua Dashboard Dev Tools `PUT /security/users/1` bằng session token admin; hoặc thử default `wazuh:wazuh`.

### 7.2. Blocklist sync sau failover (Act 6, HA Phần D)

| | A — nếu kịp build Phần D | B — fallback (an toàn) |
|---|---|---|
| Quay | Attacker bị block trên may1 → kill may1 → sau failover thử lại vẫn bị chặn trên may1-backup | Chỉ quay web-sống sau failover (verified); blocklist sync để dạng talking point + future work |
| Narration | "kẻ tấn công đã bị chặn vẫn bị chặn sau failover, không có lỗ hổng" | dùng talking point vàng ở Act 6, kết bằng "đồng bộ blocklist là hướng hoàn thiện tiếp theo" |

> **Khuyến nghị / Recommendation:** deadline gấp → dùng **B cho cả 2**. Nói thẳng "đang hoàn thiện" + phân tích *tại sao khó* thường ăn điểm hơn quay cảnh mờ ám dễ bị vặn.

---

## PHỤ LỤC A — CÂU HỎI HỘI ĐỒNG + TRẢ LỜI / COMMITTEE Q&A

1. **AI đặt inline có làm chậm gateway không? / Does inline AI slow the gateway?**
   AI out-of-band, không nằm trên đường gói tin. Quyết định ở wazuhelk, enforce ở may1 qua ZeroTier. Latency người dùng không phụ thuộc AI. / Out-of-band; user latency does not depend on the AI.

2. **LLM hay bịa, sao tin phần giải thích? / LLMs hallucinate — why trust the explanation?**
   Qwen bị ép trả lời theo RAG `mitre_kb.json`, prompt khóa 3 mục, temp 0.3. Llama 3.2 từng bịa T1046 → loại, chọn Qwen. XAI chỉ giải thích, không quyết định chặn; quyết định chặn nằm ở XGBoost ≥ 0.9, kiểm chứng được bằng số. / Grounded on a RAG KB; Llama fabricated T1046 so we dropped it. XAI explains, it does not decide.

3. **Sao không auto-block cho Isolation Forest? / Why not auto-block on Isolation Forest?**
   IF có FPR cao; auto-block theo IF sẽ chặn nhầm người thật. IF chỉ alert; chỉ XGBoost ≥ 0.9 mới chặn. / High FPR; IF alerts only.

4. **Sao dùng CICFlowMeter bản Java? / Why the Java CICFlowMeter?**
   Tránh train-serve skew: model train trên CICIDS2017 (tạo bằng Java tool). Bản Python đổi tên/thứ tự cột → lệch feature. / Avoids feature skew between training and serving.

5. **WAF có false positive không? / Any WAF false positives?**
   Có — session cookie của app Laravel (`laravel_session`, `XSRF-TOKEN`) từng kích luật CRS. Fix có phẫu thuật bằng `SecRuleUpdateTargetById` loại đúng tên cookie, không tắt cả luật. Minh hoạ precision/recall trade-off. *(⚠️ Juice Shop là Node/Angular — nếu stack không còn app Laravel thì ví dụ này không reproduce; xác nhận lại app đang chạy.)*

6. **Firewall check trong CIS/SCA fail thì sao? / Failing firewall checks in CIS/SCA?**
   Quyết định kiến trúc chấp nhận rủi ro: GatewaySec chính là firewall. Check firewall mặc định mâu thuẫn vai trò gateway → reframe, không phải deficiency.

7. **Chặn tập trung hay phân tán? / Central or distributed enforcement?**
   Quyết định tập trung (analysisd), thực thi phân tán (execd/may1). Nhất quán chính sách + không SPOF ở enforcement.

8. **HA có thật không? / Is HA real?**
   Active-passive keepalived, failover ~3s đã verified (web sống). Đang hoàn thiện đồng bộ blocklist — nhóm hiểu rõ vì sao HA security gateway khó hơn HA web server (stateful).

---

## PHỤ LỤC B — CHECKLIST TRƯỚC KHI BẤM RECORD / PRE-RECORD CHECKLIST

- [ ] Lọc IP giả `5.5.5.5`–`9.9.9.9` khỏi `verdict.json` + metrics lên hình.
- [ ] Ollama/Qwen trên máy Thông đã start (dịch vụ tay, dễ quên).
- [ ] Telegram bot + listener đang chạy (nếu quay Act 5 phương án A).
- [ ] Máy quay/attacker không tự bị block trên may1.
- [ ] nmap/attack route đúng qua `ens33`.
- [ ] Juice Shop lên đúng port sau gateway; mở thử qua VIP OK.
- [ ] 5 active-response rule (`100102, 100201, 100301–304`) trỏ đúng agent 001 (không `location=local`) — nếu act nào phụ thuộc.
- [ ] Chốt phương án A/B cho §7.1 và §7.2.
- [ ] Chạy thử trọn 1 lần mỗi act trước khi quay chính thức.
- [ ] Che/blur token, password, session key nếu lỡ lên hình.
