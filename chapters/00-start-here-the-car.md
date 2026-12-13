# 0. Bắt đầu: AI agent giải thích bằng chiếc ô tô

**Trạng thái:** Nháp · **Mục tiêu:** người chưa từng nghe tới "AI agent" có thể giải thích agent là gì, gọi tên các bộ
phận của nó, và biết mỗi chương sau nằm ở đâu trong bức tranh chung.

> **Người đọc đạt được:** sau chương này bạn vẽ lại được bản đồ ô tô bên dưới mà không cần nhìn, và biết mỗi chương
> của sách nói về công việc nào trong ba công việc: tài xế, đại lý, hãng sản xuất.

## Vì sao lại là ô tô?

AI agent có nhiều bộ phận với những cái tên xa lạ: model, harness, context window, tool call, hook, subagent, MCP. Trong
khi đó, hầu hết mọi người đều biết ô tô vận hành thế nào, đại lý ô tô chăm sóc khách hàng ra sao, và hãng sản xuất ô tô
làm gì. Cuốn sách dùng hình ảnh đó ở mọi nơi. Mỗi chương mở đầu bằng một ô ngắn **"Trong chiếc xe"**, sau đó mới đến
thứ thật: định nghĩa, ví dụ chạy được, và các lỗi thường gặp.

Phép so sánh là tấm bản đồ, không phải bản thân con đường. Chỗ nào nó không còn đúng, chương đó sẽ nói rõ.

## Năm từ cần biết trước

| Từ | Nghĩa đơn giản | Trong chiếc xe |
|---|---|---|
| **Model** (LLM, mô hình ngôn ngữ lớn) | Chương trình được huấn luyện trên rất nhiều văn bản. Đưa cho nó văn bản, nó viết ra phần tiếp theo hữu ích nhất. Claude là một dòng model của Anthropic. | **Tài xế**: nhìn, suy nghĩ, quyết định. Tài xế không có xe thì không đi đâu được. |
| **Prompt** | Văn bản bạn gửi cho model: chỉ dẫn, câu hỏi, tài liệu. | **Yêu cầu chuyến đi**: đi đâu và đi thế nào. |
| **Token** | Đơn vị model đọc và viết, khoảng ba phần tư một từ tiếng Anh (tiếng Việt thường tốn nhiều token hơn). Model tính tiền theo token. | **Nhiên liệu**. Mỗi km đều tốn một ít; hóa đơn đến từ cây xăng. |
| **Context window** (cửa sổ ngữ cảnh) | Mọi thứ model nhìn thấy cùng lúc: chỉ dẫn, hội thoại đến giờ, kết quả công cụ. Nó có kích thước tối đa. | **Tầm nhìn và trí nhớ ngắn hạn** của tài xế: kính chắn gió, gương, và những gì vừa xảy ra trong vài km gần nhất. |
| **Tool** (công cụ) | Một hàm mà model có thể yêu cầu chạy: đọc file, chạy lệnh, tìm trên web, gọi API. | **Bộ điều khiển và phụ kiện**: vô lăng, bàn đạp, gạt mưa, GPS, móc kéo rơ-moóc. |

Một model đứng một mình chỉ trả lời được bằng chữ: như tài xế ngồi trong xe đang đỗ, mô tả lộ trình. Nó trở thành
**agent** khi một chương trình cho phép nó hành động và nhìn thấy kết quả hành động của mình, lặp đi lặp lại, cho tới
khi đạt mục tiêu.

## Một câu

> **AI agent là một model chạy trong vòng lặp có công cụ: nó nhìn tình huống, quyết định một hành động, một chương
> trình thực hiện hành động đó, rồi model nhìn tình huống mới, cho đến khi xong việc.**

Vòng lặp đó là chương 1. Trong chiếc xe: nhìn đường, đánh lái, nhìn lại. Không ai lên kế hoạch từng mét của chuyến đi
từ trước; tài xế phản ứng theo những gì con đường cho thấy.

## Bản đồ ô tô

Bảng này là xương sống của cuốn sách. Mọi chương sau đều quay lại nó.

### Cấp 1: lái một chiếc xe (một agent làm một việc)

| Khái niệm agent | Trong chiếc xe | Chương |
|---|---|---|
| Bạn, người dùng | Chủ xe, người nói cần đi đâu | 1 |
| Nhiệm vụ / prompt | Điểm đến và yêu cầu chuyến đi | 1 |
| Model (Claude) | Tài xế | 1 |
| **Harness** (Claude Code, Agent SDK) | **Động cơ và hệ truyền động**: biến quyết định của tài xế thành chuyển động, và báo lại điều đã xảy ra | 2 |
| Vòng lặp agent, một lượt (turn) | Một chu kỳ nhìn → quyết định → hành động | 1 |
| Tool call / tool result | Đạp một bàn đạp / điều tài xế thấy sau khi đạp | 1, 6 |
| Định nghĩa agent (prompt + công cụ + model) | Thông số chiếc xe: xe nào, trang bị gì, tài xế nào | 3 |
| System prompt, CLAUDE.md | Sổ tay tài xế và nội quy để trong hộc găng tay | 5 |
| Skill | Sách hướng dẫn chuyên đề chỉ lấy ra khi cần (lắp xích chống trượt, kéo xe) | 5, 6 |
| Memory (bộ nhớ) | Sổ nhật ký giữ lại giữa các chuyến | 5 |
| Compaction (nén ngữ cảnh) | Viết tóm tắt ngắn chuyến đi đến lúc này để tài xế đi tiếp mà không cần nhớ từng khúc cua | 5 |
| Prompt caching | Vé tháng cho con đường ngày nào cũng đi: cùng đoạn đường nhưng rẻ hơn nhiều | 5, 10 |
| MCP (Model Context Protocol) | Một **ổ cắm chuẩn** (như chuẩn sạc xe điện): phụ kiện nào làm theo chuẩn thì gắn được vào mọi xe có ổ đó | 6 |
| Plugin | Bộ phụ kiện trong catalogue: hộp nóc, chi tiết lắp và sách hướng dẫn trong một hộp | 6 |
| Permission, chế độ quyền | Ai được lái và việc gì cần chủ xe đồng ý: chìa khóa cho người giữ xe khác chìa khóa đầy đủ | 7 |
| Sandbox | Bãi thử có rào: xe làm gì bên trong cũng được, ra ngoài thì không | 7 |
| Guardrail (mọi lớp) | Phanh, dây an toàn, bộ giới hạn tốc độ, hỗ trợ giữ làn, dải phân cách, luật giao thông | 7 |
| Hook | Cảm biến và khóa liên động trong xe: "không thắt dây thì không nổ máy", hộp đen ghi sự kiện | 8 |
| Transcript (bản ghi) | Đoạn ghi của camera hành trình | 8, 9 |
| **OpenTelemetry (OTel)** | **Cổng chẩn đoán chuẩn (OBD-II) và bó dây tín hiệu**: mọi xe xuất số liệu theo cùng một chuẩn, máy đọc nào cũng đọc được. Nó là đường dây, không phải màn hình | 9 |
| Observability, dashboard | Bảng đồng hồ (táp-lô: tốc độ, xăng, đèn cảnh báo) và, khi có nhiều xe, hệ thống theo dõi đội xe | 9 |
| Chi phí | Hóa đơn xăng | 10 |
| Độ tin cậy | Bảo dưỡng, lốp dự phòng, cứu hộ, và lưu lộ trình để xe hỏng giữa đường cũng không mất gì | 11 |
| Evals | Đường thử và đăng kiểm định kỳ | 12 |
| Session | Một chuyến đi | 2, 11 |

### Cấp 2: nhiều xe và những người phục vụ tài xế (đội xe và đại lý)

| Khái niệm agent | Trong thế giới ô tô | Chương |
|---|---|---|
| Subagent | Chiếc xe thứ hai được cử đi làm một việc rồi gọi điện báo lại | 4 |
| Subagent mới vs fork | Người giao hàng cầm một mảnh giấy ghi chú vs người phụ lái đã đi cùng và nghe hết mọi chuyện | 3, 4 |
| Orchestrator (bộ điều phối) / nhóm agent | Người điều phối đội xe của hãng taxi | 4, 18 |
| Agent chạy nền, chạy trên cloud, theo lịch | Xe đi giao hàng ban đêm trong khi chủ xe ngủ | 13 |
| Git worktree | Khoang xưởng hoặc làn đường riêng để hai xe không bao giờ đâm nhau | 13 |
| Human in the loop (con người trong vòng lặp) | Chủ xe ký trước mọi việc không đảo ngược được: bán xe, qua biên giới | 14 |
| Quản trị (governance) | Bằng lái, đăng ký xe, bảo hiểm, quy chế đội xe của công ty | 14 |
| **Nền tảng agent của bạn** | **Đại lý ô tô**: phòng trưng bày, quầy bán hàng, phòng đăng ký, xưởng dịch vụ và bàn điều phối đội xe | 18, 19 |
| Người dùng cuối của nền tảng | Khách hàng của đại lý | 18 |
| Tenant | Từng tài khoản khách hàng riêng, mỗi người có xe, chìa khóa và hóa đơn riêng | 18, 19 |

### Cấp 3: hãng sản xuất

| Khái niệm agent | Trong thế giới ô tô | Chương |
|---|---|---|
| **Anthropic** | **Hãng sản xuất**: thiết kế động cơ, chế tạo xe mẫu, viết sách hướng dẫn chính thức, ra thông báo triệu hồi | 2, 17 |
| Các model Claude (Fable, Opus, Sonnet, Haiku) | Các dòng động cơ và tài xế từ nhà máy: từ dòng cao cấp nhất đến dòng xe nhỏ tiết kiệm | 10 |
| Phiên bản model và ngừng hỗ trợ | Đời xe, triệu hồi, hết cung cấp phụ tùng | 11, 18 |
| Messages API | Mua **riêng động cơ**: phần còn lại của xe bạn tự làm | 1, 2 |
| Tool Runner (trong SDK `anthropic`) | Động cơ kèm hộp số: vẫn chưa có thân xe, ghế hay bộ điều khiển | 2 |
| **Claude Agent SDK** | **Khung gầm hoàn chỉnh chạy được** (động cơ, hộp số, phanh, bộ điều khiển, dây điện) để bạn lắp thân xe của mình lên | 2, 19 |
| Claude Code | **Chiếc xe hoàn chỉnh** của chính hãng, bạn tự lái | 2 |
| Managed Agents (beta) | **Dịch vụ cho thuê xe kèm tài xế** của hãng: hãng sở hữu, đổ xăng và bảo dưỡng xe; bạn chỉ đặt chuyến | 2, 13 |
| Agent của hãng khác (OpenAI, GitHub, Google) | Các hãng sản xuất khác | 17 |
| Nền tảng **độc lập** | **Đại lý đa thương hiệu**: bán và bảo dưỡng xe dùng động cơ của nhiều nhà máy, và tự giữ quan hệ với khách hàng | 18 |

![Kiến trúc tổng quan: hãng sản xuất, đại lý, ghế lái](../assets/agent-architecture.png)

Sơ đồ trên là **góc nhìn phân tầng**: khách hàng (kênh sử dụng), đại lý (nền tảng của bạn), ghế lái (môi trường chạy
agent) và hãng sản xuất (nhà cung cấp). Mỗi tầng chỉ nói chuyện với tầng kề nó qua một giao diện có tên. Thiết kế chi
tiết của đại lý nằm ở [chương 18](18-agent-platform-architecture.md).

### Bản in một trang

Cả bản đồ trên gói trong một trang để in và dán cạnh bàn: ba cột (lái xe, đại lý, hãng sản xuất), mỗi khái niệm một
dòng kèm số chương, và bốn quy tắc chung ở cuối.

![Bản đồ ô tô: AI agent trong một trang](../assets/car-map.png)

Muốn in: mở [`assets/car-map.html`](../assets/car-map.html) trong trình duyệt, chọn In (Ctrl+P), khổ ngang, "vừa trang".

## Ba công việc, và vì sao sách đi theo chúng

1. **Ghế lái (chương 1-12).** Một agent làm tốt một việc: vòng lặp, harness, công cụ, ngữ cảnh, an toàn, đồng hồ đo,
   chi phí, độ tin cậy, kiểm thử. Bạn cần tất cả những thứ đó trước khi chạy bất cứ gì cho người khác.
2. **Đội xe và đại lý (chương 13, 14, 18, 19).** Nhiều agent, chạy khi bạn không ngồi xem, cho nhiều người dùng, có
   chính sách, hạn mức và kiểm toán. Đó chính là **nền tảng agent**: đại lý bán chuyến đi, đăng ký xe, bảo dưỡng và
   chịu trách nhiệm về chúng.
3. **Catalogue của hãng (chương 2, 17).** Những gì nhà máy đã bán sẵn, để bạn biết nên mua gì và nên tự làm gì. Đại lý
   tự tay chế lại động cơ sẽ phá sản; đại lý chẳng sở hữu gì ngoài tờ rơi thì cũng chẳng có việc kinh doanh nào.

Mục tiêu của cuốn sách là công việc thứ hai: **đọc xong, bạn có thể thiết kế và tự xây một nền tảng agent độc lập**,
dùng Claude Agent SDK làm khung gầm, nhưng vẫn giữ hợp đồng dữ liệu, sổ sách và khách hàng của riêng bạn, để sau này
đổi hoặc thêm hãng chỉ là viết thêm một bộ chuyển đổi, không phải xây lại.

## Nhìn qua một vòng lặp thật

Đây là toàn bộ ý tưởng trong 25 dòng Python. Claude là tài xế; đoạn code này là động cơ. Chương 1 giải thích từng
dòng, và bản đầy đủ chạy được kèm test nằm ở [`code/examples/manual_loop.py`](../code/examples/manual_loop.py).

```python
messages = [{"role": "user", "content": task}]            # yêu cầu chuyến đi
for turn in range(MAX_TURNS):                              # bộ giới hạn tốc độ
    response = client.beta.messages.create(                # tài xế nhìn và quyết định
        model="claude-opus-5-5", max_tokens=16000,
        tools=TOOLS, messages=messages,
        betas=["server-side-fallback-2026-07-01"], fallbacks="default",
    )
    messages.append({"role": "assistant", "content": response.content})
    if response.stop_reason != "tool_use":                 # hết chuyến
        break
    results = [run_tool(b) for b in response.content if b.type == "tool_use"]  # động cơ hành động
    messages.append({"role": "user", "content": results})  # tài xế thấy kết quả
```

## Chỗ phép so sánh không còn đúng

- **Tài xế có trí nhớ; model thì không.** Giữa hai lần gọi, model không giữ lại gì. Mọi thứ nó "nhớ" là văn bản mà
  harness gửi lại (chương 5). Nếu là ô tô, đó sẽ là một tài xế mất trí nhớ phải đọc lại sổ nhật ký ở mỗi ngã tư.
- **Tiền xăng tính theo những gì tài xế đọc, không chỉ theo quãng đường.** Mỗi lượt gửi lại toàn bộ ngữ cảnh, nên
  chuyến càng dài thì mỗi km càng đắt (chương 10).
- **Tài xế có thể bị biển báo lừa.** Chữ trong một trang web hay tài liệu có thể trông giống chỉ dẫn. Đó là
  *prompt injection* (chương 7). Tài xế thật hiếm khi làm theo biển ghi "đừng nghe lời chủ của anh".
- **Có thể thuê ngay lập tức nhiều tài xế giống hệt nhau.** Tạo mười agent chỉ mất vài giây, nên đội xe vừa rẻ để khởi
  động vừa dễ tiêu quá tay (chương 4).

## Cách đọc cuốn sách này

- Mới hoàn toàn: đọc 0 → 1 → 2 → 3 → 6 → 7, chạy các ví dụ, rồi đọc tiếp theo thứ tự.
- Đã dùng Claude Code: lướt 0-3, đọc 5-12, rồi 18-19.
- Đang lên kế hoạch xây nền tảng: đọc 0, 2, 7, 9, 14, 18, 19, và giữ chương 17 để chọn hãng.

Code trong [`code/`](../code/README.md) chạy được và có test. Thông tin sản phẩm có liên kết tới nguồn chính thức ở
[phụ lục B](appendix-b-sources.md); thuật ngữ Anh - Việt nằm trong [phụ lục A](appendix-a-glossary.md).

## Cần viết
- Một phiên bản bản đồ ô tô cho người không làm kỹ thuật (quản lý, pháp chế): ít thuật ngữ hơn, nhiều câu hỏi "cần hỏi đội kỹ thuật" hơn.
