# 5. Kỹ thuật ngữ cảnh

**Trạng thái:** Nháp · **Mục tiêu:** người đọc kiểm soát được những gì model nhìn thấy, và qua đó kiểm soát chất lượng
và chi phí.

> **Trong chiếc xe.** Tài xế chỉ thấy những gì ở trước kính chắn gió, trong gương và trong giấy tờ để trên ghế phụ. Kính
> chắn gió dán đầy giấy nhớ thì che mất con đường. Một đội xe tốt cho mỗi tài xế một sổ tay ngắn trong hộc găng tay,
> các sách hướng dẫn chuyên đề chỉ lấy ra khi cần, một sổ nhật ký cho những gì phải nhớ giữa các chuyến, và thói quen
> tóm tắt chặng đường dài đã đi trước khi đi tiếp.

## Vì sao ngữ cảnh là tất cả

Model không biết gì về dự án của bạn ngoài những gì nằm trong **cửa sổ ngữ cảnh** ở lượt này: system prompt, định
nghĩa công cụ, các file chỉ dẫn, hội thoại, và mọi kết quả công cụ đến giờ. Hai hệ quả:

- **Chất lượng**: thiếu thông tin dẫn đến đoán mò; thông tin mâu thuẫn hoặc nhiễu dẫn đến câu trả lời tệ hơn.
  Anthropic gọi ngữ cảnh là "a critical but finite resource" (tài nguyên then chốt nhưng có hạn) và lưu ý rằng khả
  năng nhớ lại giảm dần khi ngữ cảnh lớn lên
  ([Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)).
- **Chi phí**: mỗi token trong ngữ cảnh bị tính tiền lại ở mỗi lượt (chương 1).

**Kỹ thuật ngữ cảnh** (context engineering) là việc chọn cái gì được đưa vào, khi nào, và cái gì được bỏ ra. Ý tưởng
dẫn đường từ cùng bài viết: tìm "the smallest possible set of high-signal tokens" (tập token nhỏ nhất có tín hiệu cao
nhất) cho nhiệm vụ.

## Cái gì lấp đầy ngữ cảnh (Agent SDK / Claude Code)

Theo [tài liệu agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop):

| Nguồn | Khi nào được nạp | Ảnh hưởng |
|---|---|---|
| System prompt | Mỗi yêu cầu | Nhỏ, cố định, được cache |
| Các file CLAUDE.md | Đầu session | Có trong mọi yêu cầu, được cache |
| Định nghĩa công cụ | Mỗi yêu cầu với công cụ lõi; công cụ MCP nạp khi cần qua tool search | Nhiều công cụ = chi phí cố định lớn |
| Mô tả skill | Đầu session | Ngắn; skill đầy đủ chỉ nạp khi dùng |
| Lịch sử hội thoại | Lớn dần mỗi lượt | Thường là phần lớn nhất |

## Hộp đồ nghề

| Công cụ | Là gì | Trong chiếc xe |
|---|---|---|
| **CLAUDE.md** | Chỉ dẫn thường trực nạp vào mọi session, ở cấp người dùng, dự án và thư mục ([memory](https://code.claude.com/docs/en/memory)) | Sổ tay trong hộc găng tay |
| **Skill** | Một thư mục có `SKILL.md` (tên, mô tả, chỉ dẫn) cộng script hoặc tài liệu tham khảo; chỉ phần mô tả nạp lúc đầu, phần còn lại nạp khi nhiệm vụ khớp ([skills](https://code.claude.com/docs/en/skills), [Agent Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills)) | Sách chuyên đề lấy ra khi cần |
| **Memory** | Ghi chú giữ qua các session: auto memory của Claude Code; trên API là memory tool (`memory_20250818`) trong đó code của bạn lưu các file | Sổ nhật ký |
| **Compaction** | Tóm tắt lịch sử cũ khi ngữ cảnh dài ra; SDK phát message `compact_boundary` | Viết "chặng đã đi" trên một trang |
| **Context editing** (API, beta) | Xóa kết quả công cụ cũ hoặc khối thinking trước khi model nhìn thấy | Vứt bớt hóa đơn cũ |
| **Subagent** | Làm việc cần đọc nhiều trong một ngữ cảnh riêng và trả về bản tóm tắt (chương 4) | Cử người giao hàng |
| **Plan mode** | Khám phá và thống nhất kế hoạch trước mọi chỉnh sửa | Vạch lộ trình trước khi nổ máy |
| **Prompt caching** | Dùng lại phần đầu ổn định với giá thấp hơn ([tài liệu](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)) | Vé tháng cho con đường hằng ngày |

## Cái gì để ở đâu

| Loại thông tin | Đặt ở | Vì sao |
|---|---|---|
| Luật cho mọi việc trong repo này (lệnh build, phong cách, "không bao giờ commit khóa bí mật") | **CLAUDE.md** của dự án | Nạp mỗi lần, sống sót qua compaction |
| Sở thích cá nhân của bạn qua mọi dự án | CLAUDE.md của người dùng | Như trên, nhưng chỉ cho bạn |
| Một quy trình thỉnh thoảng mới dùng (các bước phát hành, viết migration, mẫu báo cáo) | Một **skill** | Gần như không tốn gì cho đến khi dùng |
| Agent này là ai và làm việc thế nào | **System prompt của agent** (chương 3) | Riêng cho một vai trò |
| Sự thật phát hiện trong lúc làm, cần giữ sau khi session kết thúc | **Memory** hoặc một file trong repo | Không mất khi session kết thúc |
| Bản thân nhiệm vụ và tiêu chí nghiệm thu | **Prompt** | Mỗi lần mỗi khác |
| Tài liệu tham khảo lớn (tài liệu API, log) | Một file agent đọc khi cần, hoặc một subagent | Đừng trả tiền cho nó ở mọi lượt |

Luật lâu dài nên nằm trong CLAUDE.md thay vì prompt đầu tiên: compaction có thể tóm tắt mất prompt đầu tiên, còn
CLAUDE.md được đưa lại vào mỗi yêu cầu ([agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop)). Bạn còn
có thể dặn bộ nén giữ lại những gì:

```markdown
# Summary instructions

When summarizing this conversation, always preserve:
- The current task objective and acceptance criteria
- File paths that have been read or modified
- Test results and error messages
- Decisions made and the reasoning behind them
```

## Một CLAUDE.md tốt

Chính [CLAUDE.md](../CLAUDE.md) của cuốn sách này là một mẫu khá ổn: ngắn, dạng mệnh lệnh, cụ thể cho repo.

- **Ngắn**: dưới một trang. Mỗi dòng đều bị tính tiền ở mọi lượt.
- **Cụ thể**: "chạy `pytest -q` trước khi commit", không phải "viết code tốt".
- **Nhất quán**: mỗi chủ đề một luật. Luật mâu thuẫn ("luôn hỏi" / "đừng bao giờ dừng lại hỏi") làm hành vi tệ hơn và
  khó gỡ lỗi hơn.
- **Trỏ tới, không chép lại**: "xem docs/release.md để biết các bước phát hành" thay vì dán chúng vào.
- **Được bảo trì**: review như code; xóa những luật dự án đã vượt qua.

## Prompt caching: vì sao phần đầu ổn định quan trọng

API cache theo **phần đầu chính xác**: công cụ, rồi system, rồi messages. Bất kỳ byte nào thay đổi ở đầu yêu cầu đều
làm mất hiệu lực mọi thứ sau nó. Quy tắc thực tế
([prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)):

- Đặt nội dung ổn định trước (system prompt, danh sách công cụ, file chỉ dẫn); đặt nội dung thay đổi (nhiệm vụ, dấu
  thời gian, ID) sau.
- Đừng đặt giờ hiện tại hay ID ngẫu nhiên vào system prompt.
- Giữ danh sách công cụ theo thứ tự cố định; thêm hoặc bớt công cụ giữa session làm vỡ cache.
- Xem `usage.cache_read_input_tokens` trong phản hồi: bằng 0 ở các yêu cầu lặp lại nghĩa là có gì đó làm mất hiệu lực
  phần đầu.

Claude Code và Agent SDK tự động cache system prompt, định nghĩa công cụ và CLAUDE.md.

## Đo thật: CLAUDE.md phình to và CLAUDE.md gọn

Ví von: chở thêm một thùng sách hướng dẫn cũ trong cốp. Xe vẫn chạy tới nơi, nhưng tốn xăng hơn ở **mọi** đoạn đường,
vì thùng sách nằm trong xe suốt chuyến.

Thí nghiệm (2026-12-13, Claude Code CLI, model `haiku`, công cụ `Read`, `Edit`, `Bash`): một repo nhỏ, việc là "thêm
`slugify()` để test chạy qua". Hai bản quy tắc:

- **Gọn**: 3 dòng, 185 ký tự (Python 3.12, docstring cho mọi hàm public, không sửa test).
- **Phình to**: cùng 3 dòng đó **cộng** 210 dòng ghi chú về deploy, billing, frontend cũ... (≈ 45.000 ký tự), không dòng
  nào liên quan tới việc này. Đây là hình dạng thường gặp của một CLAUDE.md sống lâu mà không ai dọn.

| Lần | Bản | Lượt | Token đầu vào (gồm cache) | Chi phí | Test qua | Có docstring |
|---|---|---|---|---|---|---|
| 1 | Gọn | 7 | 31.702 | $0,0029 | Có | Có |
| 1 | Phình to | 6 | 91.676 | $0,0056 | Có | Có |
| 2 | Gọn | 4 | 22.982 | $0,0011 | Có | Có |
| 2 | Phình to | 6 | 90.659 | $0,0022 | Có | Có |
| 3 | Gọn | 6 | 31.139 | $0,0014 | Có | Có |
| 3 | Phình to | 5 | 91.919 | $0,0022 | Có | Có |

Đọc bảng:

- Token đầu vào gấp khoảng **3 lần**: phần ghi chú thừa được gửi lại ở **mỗi lượt**, không phải một lần.
- Chi phí chỉ gấp khoảng **2 lần**, nhờ prompt caching (phần đầu ổn định được đọc từ cache với giá rẻ, xem mục trên). Cache
  làm thùng sách nhẹ đi, không làm nó biến mất.
- Chất lượng **không đổi** ở việc nhỏ này: cả hai bản đều làm test qua và đều theo quy tắc docstring. Phép đo này không
  cho thấy ghi chú thừa làm model "quên" quy tắc; với một việc dài, nhiều quy tắc mâu thuẫn, điều đó có thể khác, và bạn
  cần đo trên việc của mình.
- Ba lần mỗi bản, một model, một việc: đủ để thấy hướng, không đủ để lấy con số làm chuẩn.

Ghi chú về cách đo: trong môi trường cloud nơi viết sách, Claude Code ở chế độ `-p` không tự nạp `CLAUDE.md` của thư mục
(model trả lời "không có CLAUDE.md"). Vì vậy nội dung quy tắc được đưa vào bằng `--append-system-prompt "$(cat FILE)"`,
cùng chỗ trong ngữ cảnh, cùng việc trả tiền mỗi lượt. Trên máy của bạn, hãy kiểm tra trước bằng một câu hỏi như "trích
dòng cuối cùng của CLAUDE.md": **đừng giả định file quy tắc đã được nạp**, hãy hỏi agent.

Cách sửa: giữ CLAUDE.md ngắn (những gì sai thì hỏng việc), chuyển hướng dẫn theo chủ đề sang skill (chỉ nạp khi cần,
mục "Hộp đồ nghề"), và đặt quy tắc riêng của một thư mục con vào CLAUDE.md của thư mục đó.

## Ngân sách ngữ cảnh cho một agent

Trước khi đưa một agent vào dùng, hãy viết ra ngân sách của nó, như một kế hoạch nhiên liệu:

```text
system prompt         3.000
định nghĩa công cụ    5.000   (8 công cụ; công cụ MCP hoãn nạp qua tool search)
CLAUDE.md             1.500
skill (mô tả)           500
nhiệm vụ                500
-----------------------------
cố định mỗi lượt     10.500   được cache sau lượt đầu
tăng mỗi lượt        ~2.000   giữ output công cụ ngắn: head/tail log, grep trước khi đọc
nén khi               theo mặc định của harness; việc đọc dài giao cho subagent
```

## Ví dụ: một skill có script

Skill là sổ hướng dẫn chuyên đề để trong hộc xe: chỉ phần mô tả ngắn nằm sẵn trong ngữ cảnh; nội dung đầy đủ chỉ được
nạp khi cần ([chương 6](06-tools-and-integrations.md)). Skill [`code/skills/release-notes`](../code/skills/release-notes)
soạn ghi chú phát hành từ lịch sử git:

```text
release-notes/
├── SKILL.md                    # frontmatter (name, description, allowed-tools) + hướng dẫn
└── scripts/collect_commits.py  # gom commit theo loại, chạy không cần model
```

Ý tưởng chính là **chia việc giữa script và model**. Script làm phần chắc chắn và rẻ: đọc `git log` từ tag gần nhất,
nhóm commit thành Breaking changes, Features, Fixes, Other. Model làm phần cần ngôn ngữ: viết lại thành câu cho người
đọc, bỏ mục không quan trọng. Model không phải đọc cả lịch sử git vào ngữ cảnh, và không thể "nhớ nhầm" một commit
không có.

`SKILL.md` gọi script bằng `${CLAUDE_SKILL_DIR}`, biến mà Claude Code thay bằng thư mục chứa skill ([tài liệu skill](https://code.claude.com/docs/en/skills)); nhờ vậy skill
chạy đúng dù được cài ở dự án, ở thư mục người dùng hay trong plugin.

**Đã kiểm tra với Claude Code thật** (2.1.346, Haiku 5.5, trong một repo thử có tag `v0` và một commit `fix:` sau đó):
Claude gọi skill, chạy đúng `collect_commits.py` ở đường dẫn đã được thay, rồi viết ghi chú chỉ gồm bản sửa lỗi. Một
bài học từ lần chạy đầu: ở chế độ không tương tác (`claude -p`), việc gọi skill cũng cần quyền; thiếu
`--allowedTools "Skill(release-notes)"` thì model không chạy được skill và tự làm thay bằng `git log`, tức là mất đúng
phần đáng tin nhất. Test của script nằm trong
[`code/tests/test_agents_and_skills.py`](../code/tests/test_agents_and_skills.py).

## Lỗi thường gặp

- **Đổ mọi thứ** vào CLAUDE.md "cho chắc".
- **Output công cụ khổng lồ**: một file log 5.000 dòng đọc một lần sẽ ở lại cho mọi lượt sau. Hãy dùng `grep`, `head`,
  `tail`.
- **Quá nhiều công cụ**: mỗi định nghĩa tốn token và làm việc chọn khó hơn. Hãy hoãn nạp hoặc bỏ bớt (chương 6).
- **Chỉ dẫn chỉ có trong message đầu tiên** của một session dài: chúng có thể bị nén mất.
- **Thứ làm vỡ cache**: dấu thời gian trong system prompt, danh sách công cụ bị xáo trộn.

## Cần viết
- Cùng phép đo trên một việc dài (nhiều file, nhiều quy tắc), để xem ghi chú thừa có làm giảm việc tuân thủ quy tắc không.
