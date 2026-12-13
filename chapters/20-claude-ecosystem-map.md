# 20. Bản đồ hệ sinh thái Claude: từ động cơ đến chiếc xe trong showroom

**Trạng thái:** Nháp · **Mục tiêu:** người đọc đặt được mọi sản phẩm mang tên Claude vào đúng một tầng (động cơ, khung
gầm, xe hoàn chỉnh, kênh bán), biết tầng nào mình gọi được bằng code, và đọc một sơ đồ "hệ sinh thái AI" trên mạng
với con mắt kiểm chứng.

> **Trong chiếc xe.** Một hãng ô tô không chỉ bán xe. Hãng làm **động cơ** (model), bán **động cơ rời** cho người tự
> lắp (Messages API), bán **khung gầm có sẵn động cơ và hộp số** (Agent SDK), cho **thuê xe kèm tài xế và bãi đỗ**
> (Managed Agents), bày **xe hoàn chỉnh** trong showroom (Claude Code, Cowork, Claude in Chrome…), và phân phối qua
> **đại lý của hãng khác** (Amazon Bedrock, Google Cloud, Microsoft Foundry). Phía sau còn có **nhà máy và phòng thí
> nghiệm** (huấn luyện, đánh giá an toàn), nơi khách hàng không bước vào. Chương này vẽ bản đồ của cả hãng.

> Ảnh chụp tại ngày 2026-12-13. Mỗi dòng có nguồn trong mục [Nguồn](#nguồn) và trong
> [phụ lục B](appendix-b-sources.md). Tên sản phẩm thay đổi nhanh: luôn kiểm tra lại trước khi dựa vào.

## Vì sao cần một bản đồ có kiểm chứng

Trên mạng có nhiều infographic kiểu "Anthropic Claude Agentic AI Ecosystem": hàng chục ô màu, mũi tên nối mọi thứ.
Chúng hữu ích như một danh sách để kiểm tra, nhưng thường trộn ba loại ô với nhau:

1. **Sản phẩm thật, tên đúng**, ví dụ Agent SDK, Managed Agents, MCP, Claude Code.
2. **Sản phẩm thật nhưng tên hay phiên bản đã cũ**, ví dụ "Opus 4.8, Sonnet 4.6, Haiku 4.5" trong khi dòng model hiện
   tại đã là thế hệ 5.x; hay "Context Window Cache" mà tên chính thức là *prompt caching*.
3. **Khái niệm nội bộ hay phỏng đoán được vẽ như một khối bạn gọi được**, ví dụ "RLHF Compliance Engine", "Model
   Weights Archive", "Constitutional AI Checker". Đó là những việc của nhà máy (huấn luyện và đánh giá model). Không có
   API nào tên như vậy, và người xây agent không cần chúng.

Quy tắc của cuốn sách (xem [CLAUDE.md](../CLAUDE.md)) là mọi sự thật về sản phẩm phải có nguồn chính thức. Phần dưới
áp dụng đúng quy tắc đó lên một infographic như vậy.

## Sáu tầng của hãng

![Hệ sinh thái Claude: sáu tầng của hãng sản xuất, và nền tảng của bạn dùng mỗi tầng thế nào](../assets/ecosystem-layers.png)

### Tầng 1. Động cơ: các model

| Model | Dùng cho | Giá chuẩn (input / output, mỗi triệu token) | Model ID |
|---|---|---|---|
| Claude Fable 5.2 | Suy luận khó, việc agent dài hơi | $8 / $40 | `claude-fable-5-2` |
| Claude Opus 5.5 | Mặc định cho hầu hết việc: agent viết code dài, công việc tri thức | $4 / $20 | `claude-opus-5-5` |
| Claude Sonnet 5.5 | Cân bằng tốc độ và trí tuệ | $2 / $10 | `claude-sonnet-5-5` |
| Claude Haiku 5.5 | Khối lượng lớn, cần nhanh: phân loại, trích xuất, định tuyến | từ $0,10 / từ $0,50 | `claude-haiku-5-5` |
| Claude Mythos 5.2 | Chỉ mở cho một số khách hàng (*limited availability*) | $8 / $40 | `claude-mythos-5-2` |

Cả bốn model chính có cửa sổ ngữ cảnh 1 triệu token, tối đa 128 nghìn token đầu ra và *adaptive thinking* (model tự
quyết định nghĩ bao nhiêu, điều chỉnh bằng tham số `effort`) [M1]. Bảng giá đầy đủ, gồm giảm giá Batch API và giá đọc
cache, ở trang Pricing [M2].

> **Ví von.** Đây là các loại động cơ của hãng: máy lớn cho xe tải đường dài (Fable), máy đa dụng (Opus), máy tiết kiệm
> (Sonnet), máy nhỏ cho xe giao hàng chạy cả ngày (Haiku). Một hệ nhiều agent tốt thường lắp **nhiều loại máy**: máy
> lớn lập kế hoạch, máy nhỏ làm việc lặp lại ([chương 4](04-multi-agent.md), [chương 10](10-cost-control.md)).

Model cũ hơn (Opus 4.x, Sonnet 4.x, Haiku 4.5…) có thể vẫn gọi được, nhưng tài liệu khuyên dùng dòng mới nhất và có
lịch ngừng hỗ trợ cho từng model [M1]. Khi một infographic ghi "Opus 4.8, Sonnet 4.6, Haiku 4.5", hãy hiểu là nó vẽ
từ một thời điểm trước.

### Tầng 2. Động cơ rời và phụ tùng: Claude Developer Platform (API)

Đây là những gì bạn gọi trực tiếp bằng HTTP hay SDK `anthropic`:

| Khối | Làm gì | Ví von | Chương |
|---|---|---|---|
| Messages API | Gửi hội thoại, nhận câu trả lời hoặc yêu cầu gọi tool | Động cơ rời trên bàn thử | [1](01-the-agent-loop.md) |
| Tool use, Tool Runner | Khai báo tool; Tool Runner tự chạy vòng lặp gọi tool | Hộp số lắp sẵn vào động cơ | [2](02-harnesses.md) |
| Prompt caching | Lưu phần đầu prompt lặp lại, đọc lại rẻ hơn nhiều [C1] | Bình xăng phụ đổ sẵn | [10](10-cost-control.md) |
| Compaction | Tóm tắt phần hội thoại cũ khi gần chạm giới hạn [C2] | Dọn bớt đồ trong cabin để nhìn rõ đường | [5](05-context-engineering.md) |
| Memory tool | Cho Claude đọc ghi một thư mục "trí nhớ" do *ứng dụng của bạn* lưu [C3] | Sổ tay để trong hộc xe, chủ xe giữ | [5](05-context-engineering.md) |
| Files API | Tải file lên một lần, dùng lại nhiều lần [C4] | Thùng hàng gửi kho | [6](06-tools-and-integrations.md) |
| Agent Skills | Gói hướng dẫn và script mà Claude nạp khi cần [C5] | Sổ hướng dẫn chuyên đề trong hộc | [6](06-tools-and-integrations.md) |
| MCP | Giao thức mở để nối Claude với tool và dữ liệu bên ngoài [C6] | Ổ cắm chuẩn cho phụ kiện | [6](06-tools-and-integrations.md) |

Ô "Context Window Cache" trong các infographic chính là **prompt caching**. Ô "Context Store" và "Memory Store" gần
nhất với **memory tool** (ở tầng này, bạn tự lưu) và **memory stores** của Managed Agents (ở tầng 3, Anthropic lưu).

### Tầng 3. Khung gầm và xe thuê: harness có sẵn

| Khối | Là gì | Ví von |
|---|---|---|
| Claude Agent SDK | Thư viện Python/TypeScript chứa đúng harness của Claude Code: vòng lặp, tool có sẵn, hook, subagent, MCP [H1] | Khung gầm có động cơ, hộp số, phanh; bạn tự đóng thùng xe |
| Claude Managed Agents (**beta**) | Harness và hạ tầng do Anthropic chạy: sandbox, session có trạng thái, file, vault giữ bí mật, memory stores, điều phối nhiều agent, có bản tự host [H2] | Thuê xe kèm tài xế, bãi đỗ và bảo dưỡng |

Managed Agents đang ở trạng thái beta (header `managed-agents-2026-04-01`) và không thuộc diện Zero Data Retention,
vì session là tài nguyên có trạng thái, bản ghi lưu cho tới khi bạn xóa [H2]. Đó là một điều bạn phải cân nhắc khi
chọn giữa "tự đóng thùng" (SDK, [chương 19](19-build-a-minimal-platform.md)) và "thuê trọn gói".

### Tầng 4. Xe hoàn chỉnh trong showroom: sản phẩm cho người dùng

| Sản phẩm | Là gì | Ghi chú |
|---|---|---|
| Claude Code | Agent viết code trong terminal, IDE, ứng dụng desktop và trình duyệt [P1] | Có plugin và marketplace [P2], scheduled tasks [P3], GitHub Actions [P4] |
| Claude Cowork | Giao việc từ máy tính, theo dõi từ điện thoại, nhận lại tài liệu, bảng tính, slide; lên lịch việc định kỳ [P5] | Gói Enterprise có quản trị và OpenTelemetry [P5] |
| Claude in Chrome | Claude đọc trang bạn đang đăng nhập rồi bấm, gõ, điền form; bạn quyết định bước tiếp [P6] | Có trên mọi gói trả phí theo trang sản phẩm [P6] |
| Claude for Microsoft 365 | Claude làm việc trong Excel, PowerPoint, Word, Outlook [P7] | Infographic thường tách thành "Excel" và "PowerPoint" |
| Claude Design | Cùng Claude làm thiết kế, prototype, slide, one-pager [P8] | Ra mắt dưới dạng *research preview* của Anthropic Labs [P9] |
| Claude Tag | Đưa Claude vào kênh Slack của nhóm [P10] | Infographic hay gọi là "Slack integration" |
| Claude Security | Quét lỗ hổng, kiểm chứng phát hiện, đề xuất bản vá để bạn duyệt [P11] | **Public beta** cho Claude Enterprise; trong Claude Code là một plugin [P12] |

> **Ví von.** Đây là những chiếc xe hãng tự lắp từ chính động cơ và khung gầm của mình, rồi bày ở showroom. Bạn lái
> được ngay, nhưng không mở được hộp số. Khi xây nền tảng, các sản phẩm này là **đối thủ, đối tác hoặc nguồn cảm hứng**,
> không phải khối để ghép vào; khối để ghép nằm ở tầng 2 và 3.

### Tầng 5. Kênh bán: nơi gọi được model

Cùng một model có thể gọi qua Claude API, Amazon Bedrock, Claude Models on Google Cloud, Microsoft Foundry và Claude
Platform on AWS; mỗi kênh có model ID và lịch vòng đời riêng [M1]. Managed Agents cũng có trên Bedrock, Claude Platform
on AWS và Google Cloud (Anthropic quản lý), đều ở dạng beta [H2].

> **Ví von.** Đại lý của hãng khác bán xe của hãng này. Xe giống nhau; hợp đồng, bảo hành và giấy tờ theo đại lý.
> Với nền tảng của bạn, đây là chỗ đặt dữ liệu và hợp đồng: chọn kênh theo nơi dữ liệu của khách phải nằm
> ([chương 18](18-agent-platform-architecture.md)).

### Tầng 6. Nhà máy và phòng thí nghiệm: những gì bạn không gọi được

Huấn luyện, RLHF, đánh giá an toàn và nguyên tắc định hướng hành vi là việc của hãng. Anthropic công bố
**Claude's constitution**: bộ nguyên tắc dùng trong huấn luyện để định hướng cách Claude cư xử [S1]. Nó giải thích
*vì sao* Claude từ chối hay đồng ý, nhưng nó không phải một dịch vụ kiểm tra bạn gọi được. Về phía khách hàng, những gì
công khai là chính sách dữ liệu (như Zero Data Retention theo từng tính năng) và **Access Transparency** cho biết khi
nào người của Anthropic truy cập dữ liệu [S2].

> **Ví von.** Bạn không vào được dây chuyền lắp ráp hay phòng thử va chạm. Bạn được xem **kết quả thử nghiệm** và **sổ
> bảo hành**. Phanh và dây an toàn cho chiếc xe *của bạn* thì bạn tự lắp: guardrail, hook, sandbox, quyền tool
> ([chương 7](07-guardrails-and-security.md), [chương 8](08-hooks.md)).

## Đối chiếu một infographic điển hình

Bảng dưới đối chiếu từng ô của infographic "Anthropic Claude Agentic AI Ecosystem" (tác giả Rakesh Gohel,
@rakeshgohel01, như ghi trên ảnh) với tài liệu chính thức.

![Infographic "Anthropic Claude Agentic AI Ecosystem" của bên thứ ba, dùng làm danh sách kiểm tra](../assets/reference/claude-ecosystem-infographic.gif)

*Ảnh tham khảo của bên thứ ba, không phải tài liệu của Anthropic; bản quyền thuộc tác giả. Đưa vào đây để đối chiếu,
không phải để làm nguồn.*

 "Không phải sản phẩm công khai" nghĩa là không tìm thấy trang tài liệu nào cho một khối có tên như vậy;
không có nghĩa là hãng không làm việc đó bên trong.

| Ô trên infographic | Thực tế theo tài liệu chính thức | Trạng thái |
|---|---|---|
| Opus 4.8, Sonnet 4.6, Haiku 4.5 | Còn trong danh sách model cũ; dòng hiện tại là Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5 [M1] | Đã cũ |
| Mythos preview | `claude-mythos-preview` vẫn có trong danh sách; bản mới là Mythos 5.2, *limited availability* [M1][H2] | Xác nhận, đã có bản mới |
| Managed Agents | Claude Managed Agents, beta [H2] | Xác nhận |
| Agent SDK | Claude Agent SDK [H1] | Xác nhận |
| API Core | Messages API trên Claude Developer Platform [M1] | Xác nhận, tên khác |
| Marketplace | Plugin marketplace của Claude Code: `claude-plugins-official` và `claude-plugins-community` [P2] | Xác nhận |
| MCP | Model Context Protocol [C6] | Xác nhận |
| Claude Code (dynamic workflows) | Claude Code [P1]; "dynamic workflows" không phải tên tính năng; gần nhất là subagent, agent teams, scheduled tasks [P3] | Xác nhận, mô tả không chính xác |
| Cowork | Claude Cowork [P5] | Xác nhận |
| Claude Design | Claude Design, Anthropic Labs [P8][P9] | Xác nhận |
| Claude Security | Claude Security, public beta [P11][P12] | Xác nhận |
| Chrome / Excel / PowerPoint / Slack | Claude in Chrome [P6]; Claude for Microsoft 365 [P7]; Claude Tag [P10] | Xác nhận, tên khác |
| Context Window Cache | Prompt caching [C1] | Xác nhận, tên khác |
| Memory Store | Memory stores của Managed Agents [H3]; memory tool của API [C3] | Xác nhận |
| Context Store | Không có khối tên này; gần nhất là Files API [C4] và memory tool [C3] | Không phải sản phẩm công khai |
| Safe Artifact Repo | Không tìm thấy | Không phải sản phẩm công khai |
| Model Weights Archive | Không tìm thấy; trọng số model không được phát hành | Không phải sản phẩm công khai |
| Zero Trust framework | Không tìm thấy dưới tên này; các thành phần gần nhất là vault, permission policies, sandbox giới hạn mạng của Managed Agents [H2] | Không phải sản phẩm công khai |
| Constitutional AI checker | Claude's constitution là nguyên tắc huấn luyện, không phải dịch vụ [S1] | Không phải sản phẩm công khai |
| RLHF compliance engine, RLHF data preparer, Instruction tuning pipeline, Model safety evaluator | Các bước huấn luyện và đánh giá nội bộ | Không phải sản phẩm công khai |
| Adversarial defense layer | Không tìm thấy dưới tên này | Không phải sản phẩm công khai |
| Inference cluster, CI/CD pipeline, Research workflow pipeline | Hạ tầng nội bộ, không phải API | Không phải sản phẩm công khai |

**Bài học cho người mới.** Khi đọc bất kỳ sơ đồ nào, hỏi ba câu: *Ô này có trang tài liệu không? Tôi gọi nó bằng gì
(model ID, endpoint, lệnh)? Nó đang beta hay chính thức?* Ô nào không trả lời được cả ba thì đừng vẽ nó vào kiến trúc
của bạn.

## Bản đồ ô tô đầy đủ

| Phần của hãng | Trong ô tô | Bạn dùng nó thế nào | Mức khóa chặt với hãng |
|---|---|---|---|
| Model | Động cơ | Chọn theo việc, đổi bằng một chuỗi model ID | Thấp nếu đi qua lớp adapter |
| Messages API, tool use | Động cơ rời, hộp số | Tự viết vòng lặp ([chương 1](01-the-agent-loop.md)) | Thấp |
| Prompt caching, compaction, memory tool | Phụ tùng tiết kiệm xăng, dọn cabin | Bật trong request | Trung bình: tên và cách bật khác nhau giữa các hãng |
| Agent SDK | Khung gầm | Xây runner của nền tảng ([chương 19](19-build-a-minimal-platform.md)) | Trung bình: gói trong một runner |
| Managed Agents | Thuê xe kèm tài xế | Giao việc dài, không muốn chạy hạ tầng | Cao: session, vault, memory ở phía hãng |
| Claude Code, Cowork, Chrome, M365, Design, Tag, Security | Xe hoàn chỉnh | Dùng trực tiếp, quan sát qua hook/OTel | Cao, nhưng bạn không xây trên nó |
| Bedrock, Google Cloud, Foundry | Đại lý hãng khác | Chọn theo nơi dữ liệu và hợp đồng | Thấp với model, cao với dịch vụ của kênh |
| MCP, AGENTS.md, OpenTelemetry | Ổ cắm, sổ tay, cổng chẩn đoán chuẩn | Dùng ở mọi nơi có thể | Thấp: chuẩn mở |
| Constitution, đánh giá an toàn | Nhà máy, phòng thử va chạm | Đọc để hiểu hành vi | Không áp dụng |

## Memory tool hay memory stores: trí nhớ để ở đâu

Ví von: **memory tool** là cuốn sổ tay bạn tự cất trong ngăn kéo của đại lý; Claude chỉ nói "ghi dòng này vào trang
kia", còn người của bạn cầm bút. **Memory stores** là tủ hồ sơ trong kho của hãng, được mang ra đặt trong xe mỗi chuyến.

| | Memory tool [C3] | Memory stores của Managed Agents (**beta**) [H3] |
|---|---|---|
| Ai lưu dữ liệu | **Ứng dụng của bạn**: Claude gửi lệnh `view`, `create`, `str_replace`, `insert`, `delete`, `rename` trên đường dẫn `/memories/...`, code của bạn thực hiện | **Anthropic**: một kho theo workspace, gắn vào session và hiện ra như một thư mục dưới `/mnt/memory/` trong sandbox |
| Cách bật | Thêm `{"type": "memory_20250818", "name": "memory"}` vào `tools` và viết bộ xử lý; SDK Python có `BetaAbstractMemoryTool` và `BetaLocalFilesystemMemoryTool` | Tạo kho (`client.beta.memory_stores.create`), gắn vào `resources` khi **tạo** session; không gắn thêm được khi session đang chạy |
| Thời gian sống | Bao lâu tùy bạn | Đến khi bạn xóa; mỗi lần sửa tạo một **phiên bản** bất biến (dấu vết kiểm toán, khôi phục về thời điểm cũ) |
| Giới hạn | Do bạn đặt | 100 kB mỗi memory, 10.000 memory mỗi kho, tối đa 8 kho mỗi session |
| Quyền | Do bộ xử lý của bạn quyết định (theo người dùng, theo tenant) | `read_write` (mặc định) hoặc `read_only` cho từng kho gắn vào |
| ZDR (không lưu dữ liệu) | **Đủ điều kiện** (trừ một số model có yêu cầu lưu riêng): dữ liệu nằm ở chỗ bạn | **Không đủ điều kiện** (trừ Managed Agents tự host theo Legacy ZDR) |
| Trạng thái | Ổn định (stable) | Beta, header `agent-memory-2026-07-22` |
| Hợp với | Nền tảng của bạn trên Messages API hoặc Agent SDK, khi dữ liệu phải ở lại hệ thống của bạn | Khi đã dùng Managed Agents và chấp nhận dữ liệu nằm ở Anthropic |

Hai cảnh báo chung, đều có trong tài liệu chính thức:

- **Đường dẫn ra ngoài `/memories`** phải bị từ chối trong bộ xử lý memory tool (path traversal); đây là việc của bạn,
  không phải của model.
- **Prompt injection có thể ghi vào trí nhớ.** Một agent đọc nội dung không tin cậy (trang web, đầu vào của người dùng)
  mà có quyền ghi vào kho thì có thể bị lừa ghi chỉ dẫn độc, và các session sau sẽ đọc nó như trí nhớ đáng tin. Dùng
  `read_only` cho kho tham khảo; với memory tool, tách trí nhớ theo người dùng để một người không đầu độc được người khác.

**Ví dụ chạy được:** [`code/examples/sqlite_memory.py`](../code/examples/sqlite_memory.py) cài memory tool trên SQLite,
mỗi người dùng một không gian riêng, kèm chặn path traversal và giới hạn kích thước mỗi file. Nó là lớp con của
`BetaAbstractMemoryTool` nên cắm thẳng vào Tool Runner của SDK `anthropic`. Test offline
([`code/tests/test_sqlite_memory.py`](../code/tests/test_sqlite_memory.py)) gọi nó đúng như Tool Runner gọi
(`tool.call({...})`): đủ sáu lệnh, đường dẫn `../` bị từ chối, và người dùng `bob` không thấy file của `alice`. Lần gọi
model thật cần API key nên chưa được chạy khi viết sách.

## Điều này có ý nghĩa gì với người xây nền tảng độc lập

- **Xây trên tầng 2 và 3, quan sát tầng 4.** Nền tảng của bạn gọi API hoặc SDK qua một adapter; các sản phẩm ở
  showroom là thứ người dùng của bạn có thể dùng song song, và bạn quan sát chúng qua hook và OpenTelemetry
  ([chương 9](09-observability.md), [chương 16](16-practice-project-ai-orchestration.md)).
- **Đánh dấu beta trong code.** Managed Agents, Claude Security và nhiều header `betas` có thể đổi. Gói chúng sau một
  cờ cấu hình và một test, như cách [`code/examples/manual_loop.py`](../code/examples/manual_loop.py) gói tính năng
  fallback.
- **Giữ dữ liệu ở phía bạn khi cần.** Memory tool lưu ở ứng dụng của bạn; memory stores lưu ở Anthropic. Chọn theo
  yêu cầu dữ liệu của khách, không theo tiện lợi.
- **Cập nhật bản đồ theo lịch.** Đặt nhắc mỗi quý mở lại trang Models overview và danh sách sản phẩm; một nền tảng
  độc lập sống lâu hơn tên của bất kỳ sản phẩm nào.

## Nguồn

Tất cả mở ngày 2026-12-13.

- [M1] Models overview: https://platform.claude.com/docs/en/about-claude/models/overview
- [M2] Pricing: https://platform.claude.com/docs/en/about-claude/pricing
- [C1] Prompt caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- [C2] Compaction: https://platform.claude.com/docs/en/build-with-claude/compaction-threshold
- [C3] Memory tool: https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool
- [C4] Files API: https://platform.claude.com/docs/en/build-with-claude/files
- [C5] Agent Skills: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- [C6] MCP: https://modelcontextprotocol.io
- [H1] Agent SDK overview: https://code.claude.com/docs/en/agent-sdk/overview
- [H2] Claude Managed Agents overview (beta): https://platform.claude.com/docs/en/managed-agents/overview
- [H3] Managed Agents memory stores: https://platform.claude.com/docs/en/managed-agents/memory
- [P1] Claude Code overview: https://code.claude.com/docs/en/overview
- [P2] Anthropic's plugin marketplaces: https://code.claude.com/docs/en/plugins/anthropic-marketplaces
- [P3] Scheduled tasks: https://code.claude.com/docs/en/routines
- [P4] Claude Code GitHub Actions: https://code.claude.com/docs/en/github-actions
- [P5] Claude Cowork: https://claude.com/product/cowork
- [P6] Claude in Chrome: https://claude.com/claude-for-chrome
- [P7] Claude for Microsoft 365: https://claude.com/claude-for-excel
- [P8] Claude Design: https://claude.com/product/claude-design
- [P9] Introducing Claude Design by Anthropic Labs: https://www.anthropic.com/news/claude-design-anthropic-labs
- [P10] Claude Tag: https://code.claude.com/docs/en/claude-tag
- [P11] Claude Security: https://claude.com/product/claude-security
- [P12] Claude Security plugin cho Claude Code: https://code.claude.com/docs/en/claude-security
- [S1] Claude's constitution: https://www.anthropic.com/constitution
- [S2] Access Transparency: https://platform.claude.com/docs/en/manage-claude/access-transparency

## Cần viết
- Chạy thật memory tool trên SQLite với API key: hai session, session sau nhớ điều session trước ghi.
- Cập nhật mỗi quý: model mới, sản phẩm mới, trạng thái beta.
