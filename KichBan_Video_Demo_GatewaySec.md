# KỊCH BẢN VIDEO DEMO — GatewaySec

**Đồ án:** Xây dựng và đánh giá hệ thống bảo mật ứng dụng Web chống OWASP Top 10 (Defense-in-Depth) — IAP491.01, FPT University
**GVHD:** Nguyễn Minh Triết · **Nhóm:** Bảo, Hào, Trâm, Sang, Thông, Thiện
**Mục đích:** video nộp hội đồng + chiếu khi bảo vệ · **Thời lượng đích:** ~8–10 phút (cắt được xuống 5–6)

> **Quy ước:** *Lời thoại* = giọng đọc/voiceover **tiếng Việt trình bày, sạch** (cho hội đồng nghe). Phần "màn hình" = thứ hiện trên screen recording. Phần "talking point" = câu chốt để nói khi bảo vệ trực tiếp, không cần đưa vào video.

---

## 0. NGUYÊN TẮC QUAY (đọc trước khi bấm record)

1. **Chỉ quay flow đã verified.** Flow pending (Telegram block button, blocklist sync sau failover) → xử lý theo §7. Không quay cảnh giả vờ chạy.
2. **Lọc IP giả `5.5.5.5`–`9.9.9.9`** khỏi mọi màn hình `verdict.json` / metrics. Nếu chưa lọc mà lỡ quay vào là hội đồng bắt được data rác.
3. **Trước mỗi màn demo attack, check máy mình có bị tự block không:**
   `sudo iptables -L INPUT -n | grep <IP_máy_mình>` — thấy DROP thì gỡ: `sudo iptables -D INPUT -s <IP> -j DROP`.
4. **nmap/attack test phải đi qua `ens33`** (subnet traffic thật `192.168.0.0/24`), không đi overlay ZeroTier `.140.x` hay NAT `ens37` — nếu không CICFlowMeter không thấy flow.
5. **Quay từng act thành clip rời**, ghép sau. Act nào fail thì quay lại act đó, không phải quay lại từ đầu.
6. **Trước khi quay AI/failover: chuẩn bị sẵn 1 flow "chạy được ngay"** (đã thử trước 1 lần) để không phải chờ pipeline trên camera.

---

## BẢN ĐỒ PHÂN CẢNH

| Act | Nội dung | Thời lượng | Trạng thái |
|---|---|---|---|
| 1 | Mở đầu + kiến trúc 2 mặt phẳng | 0:00–1:30 | ✅ an toàn (slide/diagram) |
| 2 | Inline stack L1–L4 chạy thật | 1:30–3:00 | ✅ verified |
| 3 | **Ablation study** (50→75→85%) — bằng chứng cốt lõi | 3:00–5:00 | ✅ verified (dùng data sạch) |
| 4 | AI out-of-band + auto-block + XAI tiếng Việt | 5:00–7:00 | ✅ verified |
| 5 | Telegram HITL | 7:00–7:45 | ⚠️ có nhánh pending (§7) |
| 6 | HA failover | 7:45–9:00 | ⚠️ web-sống ✅ / blocklist-sync pending (§7) |
| 7 | Kết luận + metrics | 9:00–10:00 | ✅ (metrics data sạch) |

---

## ACT 1 — MỞ ĐẦU & KIẾN TRÚC (0:00–1:30)

**Màn hình:** slide/diagram kiến trúc — 2 mặt phẳng + bản đồ node.

**Lời thoại:**
> "GatewaySec là một cổng bảo mật ứng dụng web theo mô hình Defense-in-Depth, được xây dựng hoàn toàn từ mã nguồn mở, nhằm chống lại các tấn công phổ biến trong OWASP Top 10. Điểm khác biệt của hệ thống là kiến trúc chia làm hai mặt phẳng tách biệt.
>
> Mặt phẳng thứ nhất là **inline data plane** — nằm trực tiếp trên đường đi của gói tin, gồm bốn lớp phòng thủ xếp chồng: lớp lọc gói ở tầng kernel, lớp IPS phát hiện xâm nhập mạng, lớp tường lửa ứng dụng web, và cuối cùng là các ứng dụng web được lập trình an toàn.
>
> Mặt phẳng thứ hai là **out-of-band AI plane** — hoạt động song song, không nằm trên đường gói tin. Mặt phẳng này quan sát lưu lượng một cách thụ động, dùng học máy để phát hiện bất thường, và ra lệnh cho lớp phòng thủ chặn IP tấn công.
>
> Việc tách AI ra khỏi đường gói tin là một quyết định kiến trúc có chủ đích, sẽ được giải thích ở phần sau."

**Talking point (chốt khi bảo vệ):** nhấn ngay từ đầu rằng **AI out-of-band là design choice, không phải hạn chế** — để hội đồng không tưởng nhầm AI làm chậm gateway.

---

## ACT 2 — INLINE STACK L1–L4 CHẠY THẬT (1:30–3:00)

**Mục tiêu:** chứng minh 4 lớp là thật, đang chạy, và request hợp lệ đi xuyên qua bình thường.

**Màn hình + lệnh (chạy trên `may1`, giọng thoại đọc song song):**

| Bước | Màn hình | Lệnh gợi ý (chỉnh theo path thật của mày) |
|---|---|---|
| Web sống qua VIP | Browser mở app qua VIP → Laravel/Bagisto load 200 OK | mở `http://192.168.0.210:8080` (và 1 vhost Bagisto) |
| L1 iptables/NFQUEUE | Terminal show rule NFQUEUE trên INPUT | `sudo iptables -L INPUT -n --line-numbers` |
| L2 Suricata NIPS | Version + service active | `suricata -V` ; `sudo systemctl status suricata --no-pager` |
| L3 ModSecurity+CRS | Container WAF up | `docker compose ps` |
| L4 web apps | Multi-vhost 7 port cùng sống | mở nhanh 2–3 port trong `8080,8082–8087` |

**Lời thoại:**
> "Đây là bốn lớp phòng thủ đang chạy thực tế trên gateway. Lớp một dùng iptables kết hợp NFQUEUE để đưa gói tin từ kernel lên phân tích. Lớp hai là Suricata phiên bản 8.0.5 hoạt động ở chế độ IPS nội tuyến. Lớp ba là ModSecurity với bộ luật OWASP Core Rule Set, đóng gói trong Docker. Lớp bốn là các ứng dụng web Laravel và Bagisto chạy sau reverse proxy Nginx. Toàn bộ lưu lượng hợp lệ đi qua bốn lớp này một cách bình thường, như quý thầy cô đang thấy trang web tải thành công."

**Chốt attack nhẹ (tùy chọn, nếu còn thời gian):** gửi 1 request SQLi/XSS đơn giản → WAF trả **403** → chứng minh L3 chặn được ở tầng ứng dụng.

**Talking point:** framing triển khai là **"hybrid theo mặt phẳng"** — network/kernel plane = Native, application plane = Docker. KHÔNG nói "edge/core" (dễ bị vặn).

---

## ACT 3 — ABLATION STUDY (3:00–5:00) ⭐ CẢNH QUAN TRỌNG NHẤT

**Mục tiêu:** đây là **bằng chứng định lượng "defense-in-depth có giá trị"** — cảnh ăn điểm nhất với hội đồng. Bảo/Trâm đóng vai attacker.

**Màn hình:** chạy cùng một bộ payload pentest (Burp/ZAP/sqlmap) qua 3 cấu hình, hiện detection rate mỗi lần.

| Kịch bản | Cấu hình | Detection rate |
|---|---|---|
| A | Chỉ Laravel (tắt WAF + IPS) | ~50% |
| B | Laravel + WAF | ~75% |
| C | Full 4 lớp (Laravel + WAF + Suricata + AI) | ~85% |

**Lời thoại:**
> "Để chứng minh giá trị của mô hình phòng thủ nhiều lớp, nhóm tiến hành một thực nghiệm ablation: chạy cùng một bộ tấn công qua ba cấu hình khác nhau và đo tỷ lệ phát hiện.
>
> Ở kịch bản A, khi chỉ dựa vào bản thân ứng dụng Laravel, tỷ lệ phát hiện đạt khoảng năm mươi phần trăm. Ở kịch bản B, khi bổ sung tường lửa ứng dụng web, tỷ lệ tăng lên khoảng bảy mươi lăm phần trăm. Ở kịch bản C — hệ thống đầy đủ bốn lớp có thêm AI phát hiện bất thường — tỷ lệ đạt khoảng tám mươi lăm phần trăm.
>
> Kết quả này cho thấy mỗi lớp phòng thủ đóng góp một phần bổ sung, và không lớp nào một mình là đủ."

> ⚠️ **Data sạch:** số 50/75/85 trên màn hình phải từ **run sạch, đã lọc IP giả**. Đừng để verdict rác lọt vào frame.

**Talking point:** raw payload/tool output đầy đủ nằm ở **pentest appendix**, còn con số + phân tích nằm ở **Chương 5**. Nếu hội đồng đòi chi tiết → chỉ vào appendix.

---

## ACT 4 — AI OUT-OF-BAND + AUTO-BLOCK + XAI (5:00–7:00) ⭐

**Mục tiêu:** demo end-to-end pipeline AI: attack → capture → verdict → chặn → giải thích tiếng Việt.

**Luồng quay (chuẩn bị trước 1 lần cho chắc):**

1. **Attacker chạy nmap qua `ens33`** vào gateway.
   `nmap -sS -p- <VIP hoặc IP ens33 của may1>`
2. **Màn hình `wazuhelk`:** CICFlowMeter (Java, 78-feature) → rolling-ai → AI engine (**XGBoost + Isolation Forest, late-fusion 0.6/0.4**) sinh verdict.
3. **Wazuh Dashboard** hiện alert:
   - **Rule 100401** (level 7, suspicious/nmap) → **human-on-the-loop**, KHÔNG auto-block.
   - **Rule 100400** (level 12, malicious, xgb ≥ 0.9) → **AUTO-BLOCK**.
4. **Chứng minh chặn thật trên `may1`:** `gwsec-drop v3` → iptables DROP.
   `sudo iptables -L INPUT -n | grep <IP_attacker>` → thấy DROP.
5. **XAI:** Rule 100600 → `custom-ollama.py` → **Qwen2.5:3b Q4** (temp 0.3) + RAG `mitre_kb.json` → sinh **giải thích tiếng Việt 3 mục** hiện trên Dashboard Threat Hunting.

**Lời thoại:**
> "Khi kẻ tấn công thực hiện quét cổng, CICFlowMeter trích xuất bảy mươi tám đặc trưng luồng và đưa vào bộ máy AI gồm hai mô hình: XGBoost cho các tấn công đã biết, và Isolation Forest cho bất thường chưa từng thấy, kết hợp theo tỉ lệ sáu-bốn.
>
> Hệ thống phân loại theo hai mức. Hành vi khả nghi như quét cổng được gắn cảnh báo mức bảy, giữ con người trong vòng quyết định, chưa chặn tự động. Hành vi độc hại rõ ràng, khi XGBoost đạt độ tin cậy từ chín mươi phần trăm trở lên, được gắn mức mười hai và chặn tự động.
>
> Quyết định chặn được đưa ra tập trung tại máy giám sát, nhưng thực thi phân tán xuống chính gateway — như quý thầy cô thấy, IP tấn công đã bị chặn bằng iptables ngay trên gateway.
>
> Cuối cùng, mô hình ngôn ngữ Qwen sinh ra một giải thích bằng tiếng Việt gồm ba phần cho mỗi cảnh báo, giúp quản trị viên hiểu bản chất mối đe dọa mà không cần là chuyên gia."

**Talking point — thứ tự ưu tiên khi bị hỏi:**
1. **AI out-of-band by design:** quyết định ở `analysisd` (wazuhelk), enforce ở `execd` (may1) qua `remoted`/ZeroTier. Lý do: **latency + tránh single point of failure**. Nếu AI inline mà chết → sập cả gateway.
2. **Isolation Forest KHÔNG BAO GIỜ auto-block** — FPR cao nên chỉ alert. Chỉ XGBoost ≥ 0.9 mới chặn. Đây là thiết kế đúng, defensible.
3. **Chống chính XAI bịa (ăn nhập skill hallucination):** Qwen bị ép trả lời theo **RAG từ `mitre_kb.json`**, không tự bịa MITRE. Bằng chứng: **Llama 3.2 từng bịa định nghĩa T1046** → nhóm loại và chọn Qwen2.5:3b Q4. → **Model selection có bằng chứng, không cảm tính.** Đây là câu trả lời mạnh nếu hội đồng hỏi "LLM có hallucinate không, sao tin được?".
4. **Train-serve skew:** dùng đúng **Java CICFlowMeter** cho cả train (CICIDS2017) lẫn serve — nếu đổi sang bản Python thì đổi tên/thứ tự cột → skew → hỏng. Đã tránh có chủ đích.

---

## ACT 5 — TELEGRAM HITL (7:00–7:45)

**Mục tiêu:** cho thấy cảnh báo đẩy về Telegram + cơ chế human-in-the-loop.

**Màn hình:** Telegram nhận alert.
- **Rule 100401 (suspicious):** kèm inline keyboard **[🛑 Block IP] [✅ Ignore]** — con người quyết.
- **Rule 100400 (malicious, đã auto-block):** **alert-only, không nút** (vì đã chặn rồi).

**Lời thoại:**
> "Song song với dashboard, hệ thống đẩy cảnh báo về Telegram. Với hành vi khả nghi, cảnh báo đi kèm hai nút cho phép quản trị viên tự quyết định chặn hay bỏ qua. Với hành vi đã bị chặn tự động, hệ thống chỉ gửi thông báo. Mỗi cảnh báo cũng kèm phần giải thích tiếng Việt do AI sinh ra, và có cơ chế chống trùng lặp trong mười phút để tránh spam."

> ⚠️ **NHÁNH PENDING — xem §7 để chọn phương án trước khi quay.** Nút [🛑 Block IP] chỉ block thật nếu `telegram-listener.py` gọi được Wazuh Active Response API (auth đang kẹt).

---

## ACT 6 — HA FAILOVER (7:45–9:00)

**Mục tiêu:** kill gateway chính → backup lên thay ~3s → **web vẫn sống**.

**Màn hình + lệnh:**

1. State ban đầu: `may1` = MASTER (priority 150), `may1-backup` = BACKUP (priority 100), VRID 51, unicast heartbeat trên `ens33`.
   `sudo systemctl status keepalived --no-pager` ; `ip a show ens33 | grep 192.168.0.210`
2. **Kill:** stop WAF container trên may1 (weight **-60** → priority 150→90) hoặc kill hẳn may1.
3. **Backup lên MASTER ~3s:** VIP `192.168.0.210` nhảy sang may1-backup; `notify.sh` bật full stack (iptables-restore → Suricata → WAF → rolling-ai).
4. **Bằng chứng web sống:** browser refresh VIP → vẫn trả HTML Laravel (`<div id="root">`).

**Lời thoại (phương án web-sống, luôn đúng):**
> "Hệ thống được thiết kế sẵn sàng cao theo mô hình active-passive dùng keepalived. Gateway chính giữ vai trò master với địa chỉ ảo. Khi nhóm chủ động dừng lớp tường lửa trên gateway chính, độ ưu tiên tụt xuống dưới ngưỡng, và trong khoảng ba giây, gateway dự phòng chiếm địa chỉ ảo, tự động khởi động toàn bộ stack phòng thủ. Như quý thầy cô thấy, trang web vẫn tiếp tục phục vụ, không gián đoạn."

**Talking point vàng (nói dù cảnh này chưa quay được phần blocklist):**
> "HA cho một security gateway khó hơn HA cho một web server thường. Web server là stateless. Gateway thì **mang trạng thái**: Suricata hook kernel inline, iptables giữ runtime state các IP đang bị chặn, và AI giữ flow state. Vì vậy chỉ chuyển IP ảo là chưa đủ — nếu không đồng bộ blocklist, một kẻ đã bị chặn trên gateway chính sẽ **được thả tự do sau failover**, tạo lỗ hổng. Đồng bộ trạng thái bảo mật là bắt buộc, và đây là điểm nhóm phân tích kỹ."

> ⚠️ **NHÁNH PENDING — xem §7.** Phần "attacker vẫn bị chặn sau failover" (blocklist sync, HA Phần D) **chưa build xong**. Chọn phương án trước khi quay.

---

## ACT 7 — KẾT LUẬN + METRICS (9:00–10:00)

**Màn hình:** slide tổng kết.

**Lời thoại:**
> "Tổng kết, GatewaySec chứng minh rằng mô hình phòng thủ nhiều lớp nâng tỷ lệ phát hiện từ khoảng năm mươi phần trăm khi chỉ có ứng dụng, lên khoảng tám mươi lăm phần trăm khi đủ bốn lớp. Hệ thống phát hiện tự động các tấn công OWASP Top 10, chặn theo thời gian gần thực, giải thích bằng tiếng Việt có kiểm soát để tránh bịa đặt, tích hợp giám sát tập trung và sẵn sàng cao.
>
> Hướng phát triển tiếp theo gồm: đồng bộ đầy đủ trạng thái blocklist khi failover, hoàn thiện phản hồi qua Telegram, và tăng độ phủ MITRE ATT&CK."

**Số liệu chốt (chỉ đưa nếu là data sạch, đã lọc IP giả):** ablation 50→75→85% · ROSI ~1,334% (Report IV) · SLE ~$25,000.

---

## 7. QUYẾT ĐỊNH TRƯỚC KHI QUAY — 2 NHÁNH PENDING

Xử lý trung thực, không diễn láo (ăn nhập skill hallucination — video là Critical output).

### 7.1. Telegram Block button (Act 5)

| | Phương án A — nếu kịp fix Wazuh API auth | Phương án B — fallback (an toàn, dùng nếu chưa fix) |
|---|---|---|
| Quay gì | Bấm [🛑 Block IP] trên Telegram → quay luôn `iptables ... grep <IP>` trên may1 thấy DROP → full loop HITL | Chỉ quay alert + 2 nút hiện ra (UI thật). Enforcement demo bằng **auto-block rule 100400** ở Act 4 |
| Narration | "quản trị viên bấm chặn, IP bị chặn ngay trên gateway" | "cảnh báo kèm nút cho quản trị viên quyết định; việc chặn tự động cho hành vi độc hại đã được minh hoạ ở phần trước" |
| Rủi ro hội đồng | 0 nếu quay được thật | 0 — không claim cái chưa chạy |

**Fix để mở khoá phương án A:** đổi pass user **`wazuh` (id 1)** — KHÔNG dùng `wazuh-wui` — qua Dashboard Dev Tools `PUT /security/users/1` bằng session token admin; hoặc thử default `wazuh:wazuh`.

### 7.2. Blocklist sync sau failover (Act 6, HA Phần D)

| | Phương án A — nếu kịp build Phần D | Phương án B — fallback (an toàn) |
|---|---|---|
| Quay gì | Attacker bị block trên may1 → kill may1 → sau failover, từ máy attacker thử lại **vẫn bị chặn** trên may1-backup | Chỉ quay **web sống sau failover** (đã verified). Blocklist sync để dạng **talking point + future work** |
| Narration | "kẻ tấn công đã bị chặn vẫn tiếp tục bị chặn sau failover, không có lỗ hổng" | dùng "talking point vàng" ở Act 6, kết bằng "đồng bộ blocklist là hướng hoàn thiện tiếp theo" |
| Rủi ro hội đồng | 0 nếu chạy thật | 0 — nói thẳng là điểm đang hoàn thiện, thể hiện mình **hiểu vấn đề** (điểm cộng) |

> **Khuyến nghị:** nếu deadline gấp → dùng **B cho cả 2**. Nói thẳng "đang hoàn thiện" + phân tích được **tại sao nó khó** thường ăn điểm hơn là quay một cảnh mờ ám dễ bị vặn. Buzzword hygiene: chỉ khẳng định cái có bằng chứng chạy.

---

## PHỤ LỤC A — CÂU HỎI HỘI ĐỒNG + TRẢ LỜI SẴN

1. **"AI đặt inline có làm chậm gateway không?"**
   → AI **out-of-band**, không nằm trên đường gói tin. Quyết định ở wazuhelk, enforce ở may1 qua ZeroTier. Latency người dùng không phụ thuộc AI. Đây là lý do chính của thiết kế 2 mặt phẳng.

2. **"LLM hay bịa (hallucinate), sao tin phần giải thích?"**
   → Qwen bị ép trả lời theo **RAG `mitre_kb.json`**, prompt khoá 3 mục cố định, temp thấp 0.3. Bằng chứng chọn model: **Llama 3.2 bịa T1046**, Qwen2.5:3b không. XAI là lớp **hỗ trợ giải thích**, KHÔNG phải lớp quyết định chặn — quyết định chặn nằm ở XGBoost ≥ 0.9, có thể kiểm chứng bằng số.

3. **"Sao không auto-block luôn cho Isolation Forest?"**
   → IF có **FPR cao**; auto-block theo IF sẽ chặn nhầm người dùng thật. IF **chỉ alert**. Chỉ XGBoost ≥ 0.9 mới chặn. Precision/recall tradeoff có chủ đích.

4. **"Tại sao dùng CICFlowMeter bản Java mà không Python?"**
   → Tránh **train-serve skew**: model train trên CICIDS2017 (tạo bằng Java CICFlowMeter). Bản Python đổi tên/thứ tự cột → lệch feature → sai. Phải khớp tool.

5. **"WAF có bị false positive không?"**
   → Có, ví dụ session cookie Laravel (`laravel_session`, `XSRF-TOKEN`) kích luật CRS SQLi/XSS. Đã fix **có phẫu thuật** bằng `SecRuleUpdateTargetById` loại trừ đúng tên cookie, không tắt cả luật. → minh hoạ **precision/recall tradeoff**, framing là insight kiến trúc, không phải bug.

6. **"Firewall check trong CIS/SCA fail thì sao?"**
   → Đó là **quyết định kiến trúc chấp nhận rủi ro**: GatewaySec **chính là** firewall. Các check firewall mặc định mâu thuẫn với vai trò gateway → reframe, không phải deficiency.

7. **"Chặn tập trung hay phân tán?"**
   → Quyết định **tập trung** (analysisd/wazuhelk), thực thi **phân tán** (execd/may1). Best of both: nhất quán chính sách + không SPOF ở enforcement.

8. **"Hệ thống có sẵn sàng cao không?"**
   → Active-passive keepalived, failover ~3s đã verified (web sống). Đang hoàn thiện đồng bộ blocklist — và nhóm hiểu rõ **vì sao HA security gateway khó hơn HA web server** (stateful).

---

## PHỤ LỤC B — CHECKLIST TRƯỚC KHI BẤM RECORD

- [ ] Lọc IP giả `5.5.5.5`–`9.9.9.9` khỏi `verdict.json` + mọi metrics lên hình.
- [ ] Ollama/Qwen trên máy Thông **đã start** (dịch vụ tay, dễ quên).
- [ ] Telegram bot + listener đang chạy (nếu quay Act 5 phương án A).
- [ ] Check máy quay/attacker **không tự bị block** trên may1: `sudo iptables -L INPUT -n | grep <IP>`.
- [ ] nmap/attack test route đúng qua **ens33**.
- [ ] 5 active-response rule (`100102, 100201, 100301–304`) trỏ đúng **agent 001** (không phải `location=local` chạy trên wazuhelk vô hiệu) — nếu Act nào phụ thuộc chúng.
- [ ] Chốt phương án A/B cho §7.1 và §7.2.
- [ ] Chạy thử **1 lần trọn vẹn mỗi act** trước khi quay chính thức.
- [ ] Ghi âm narration riêng (đọc rõ, chậm) rồi ghép — sạch hơn thu trực tiếp lúc gõ lệnh.
- [ ] Che/blur token, password, session key nếu vô tình lên hình.
