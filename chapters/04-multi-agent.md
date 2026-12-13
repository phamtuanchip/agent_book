# 4. Hệ nhiều agent: subagent, bộ điều phối và các mẫu

**Trạng thái:** Nháp · **Mục tiêu:** người đọc biết khi nào giao việc là đáng, cách viết bản giao việc, và cách giữ một
cây agent trong tầm kiểm soát.

> **Trong chiếc xe.** Một tài xế chỉ ở được một nơi. Với việc lớn, bạn cử các xe khác đi làm việc vặt, và một người
> điều phối theo dõi ai đang ở đâu. Mỗi xe thêm vào đốt xăng của riêng nó, và tin nhắn chuyển qua điện thoại luôn mất
> bớt chi tiết. Người điều phối giỏi chỉ cử xe khi việc vặt xứng đáng với tiền xăng, và đưa cho mỗi tài xế một ghi chú
> rõ ràng.

## Subagent

Một agent chỉ có thể khởi động agent khác nếu harness cho nó một công cụ "tạo agent" (trong Claude Code và Agent SDK là
công cụ `Agent`). Mỗi subagent:

- có **cửa sổ ngữ cảnh riêng** và hóa đơn token riêng;
- chỉ trả về **message cuối cùng** cho agent cha, không trả những gì nó đọc dọc đường;
- có thể có danh sách công cụ hẹp hơn và model khác agent cha.

Cây có thể sâu nhiều cấp (cha → con → cháu). Agent SDK giới hạn độ sâu bằng `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` (mặc
định 3), số chạy đồng thời bằng `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`, và tổng chi tiêu bằng `max_budget_usd`, có
tính cả chi tiêu của subagent ([SDK subagents](https://code.claude.com/docs/en/agent-sdk/subagents)).

Tài liệu chính thức liệt kê bốn lợi ích: **cô lập ngữ cảnh**, **song song**, **chỉ dẫn chuyên biệt** và **giới hạn
công cụ**. Lý do thường gặp nhất là cái đầu tiên: một subagent có thể đọc năm mươi file và trả về một trang.

## Harness và bộ điều phối

- **Harness** chạy vòng lặp của một agent: động cơ của một chiếc xe.
- **Bộ điều phối** (orchestrator, nhóm agent) chạy nhiều agent: phân việc, chạy song song hoặc tuần tự, thu kết quả,
  thử lại, dừng, áp hạn mức. Đó là người điều phối đội xe.

Ba cấp điều phối:

| Cấp | Ai quyết định kế hoạch | Ví dụ | Trong chiếc xe |
|---|---|---|---|
| Do model | Model cha, từng lượt một | Subagent qua công cụ `Agent` | Tài xế chính gọi điện nhờ giúp |
| Do kịch bản | Một kịch bản harness chạy bên ngoài hội thoại | [Dynamic workflows](https://code.claude.com/docs/en/workflows) của Claude Code; workflow nhiều agent của Managed Agents | Lộ trình in sẵn cho cả đoàn xe |
| Do dịch vụ | Dịch vụ của riêng bạn | Hàng đợi job + worker trên Agent SDK (chương 19); session Managed Agents do backend của bạn khởi động | Trung tâm điều phối của hãng taxi |

Một **nền tảng** agent luôn có cấp thứ ba, vì nó còn phải lo người dùng, tenant, hạn mức, kiểm toán và thử lại cho rất
nhiều yêu cầu độc lập.

## Các mẫu

Anthropic mô tả năm mẫu có thể ghép với nhau
([Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)); hai mẫu cuối là mẫu
nhiều agent:

| Mẫu | Hình dạng | Dùng khi |
|---|---|---|
| Prompt chaining (xâu chuỗi) | A → B → C, có kiểm tra giữa các bước | Các bước biết trước |
| Routing (định tuyến) | Phân loại, rồi chuyển cho chuyên gia | Đầu vào chia thành các nhóm rõ ràng |
| Parallelization (song song) | Nhiều lần gọi cùng lúc, rồi gộp (chia phần hoặc bỏ phiếu) | Việc con độc lập, hoặc cần nhiều ý kiến |
| **Orchestrator-workers** (điều phối - thợ) | Một agent chính chia việc và giao từng phần | Các phần không biết trước |
| **Evaluator-optimizer** (chấm - sửa) | Một agent làm, agent khác chấm, lặp lại | Có tiêu chuẩn chất lượng rõ ràng |

Trong thực tế, bốn hình dạng nhiều agent phủ gần hết nhu cầu:

- **Tỏa ra / gom lại.** "Review 12 service này": mỗi service một worker, rồi gộp.
- **Trưởng nhóm + chuyên gia.** Trưởng nhóm lập kế hoạch; người nghiên cứu, người code và người test mỗi người nhận một
  phần.
- **Người kiểm tra độc lập.** Một agent thứ hai, không có quyền lợi gì trong câu trả lời của agent đầu, kiểm tra lại
  (test, review).
- **Dây chuyền.** Đặc tả → code → review → tài liệu, mỗi bước là một agent riêng với công cụ riêng.

[Hệ nghiên cứu nhiều agent](https://www.anthropic.com/engineering/multi-agent-research-system) của Anthropic là một ví
dụ thật, chi tiết, về trưởng nhóm + các worker song song, kể cả những chỗ đã sai (quá nhiều agent cho câu hỏi đơn giản,
làm trùng việc, bản giao việc mơ hồ).

## Khi nào KHÔNG nên giao việc

Hãy tự làm khi:

- công việc chỉ là vài lần gọi công cụ vào mục tiêu đã biết ("đọc hai file này");
- bước sau phụ thuộc chặt vào mọi chi tiết của bước trước;
- bản tóm tắt sẽ làm mất đúng chi tiết bạn cần;
- bạn không đủ tiền cho số token thêm: mỗi subagent trả tiền cho system prompt và những gì nó đọc.

Trong chiếc xe: không ai cử một xe thứ hai đi lấy đồ trong cốp xe của chính mình.

## Đo thật: một agent hay trưởng nhóm + 3 worker

Ví von: chở ba món hàng nhỏ trong cùng một khu phố. Một xe đi một vòng là xong; gọi thêm ba xe thì mỗi xe vẫn phải nổ
máy, khởi hành và báo cáo về, nên tổng tiền xăng cao hơn và còn chờ nhau ở điểm hẹn.

Thí nghiệm (2026-12-13, Claude Code CLI, model `haiku` cho cả trưởng nhóm lẫn subagent): ba file Python nhỏ, mỗi file
cài sẵn một lỗi "code không làm đúng docstring" (chia cho 10 thay vì 100; so sánh token bằng `==` dù docstring hứa
constant-time; số ngày có thể âm). Cùng một yêu cầu review, hai cách:

- **Một agent**, chỉ có `Read`.
- **Trưởng nhóm** có `Read` và `Agent`, được dặn mở một subagent cho mỗi file, chạy song song, rồi gộp kết quả. Bản ghi
  `stream-json` xác nhận đúng 3 lần gọi công cụ `Agent` mỗi lần chạy.

| Lần | Cách | Thời gian | Lượt (agent chính) | Chi phí | Lỗi tìm được |
|---|---|---|---|---|---|
| 1 | Một agent | 11 s | 4 | $0,0012 | 3/3 |
| 2 | Một agent | 9 s | 4 | $0,0008 | 3/3 |
| 1 | Trưởng nhóm + 3 | 18 s | 4 | $0,0043 | 3/3 |
| 2 | Trưởng nhóm + 3 | 15 s | 4 | $0,0030 | 3/3 |

Đọc bảng:

- Với việc nhỏ, nhóm **đắt hơn 3 đến 5 lần** và **chậm hơn** (dù chạy song song), còn chất lượng **như nhau**. Mỗi
  subagent trả tiền cho system prompt và định nghĩa công cụ của riêng nó, và trưởng nhóm phải chờ người chậm nhất rồi
  gộp lại.
- Một chi tiết đáng chú ý ở lần 2: trưởng nhóm viết "các subagent báo cáo những điều này; tôi không tự đọc lại code nên
  số dòng chưa được kiểm". Đó là cái giá thật của giao việc: agent cha **chỉ thấy bản tóm tắt** của con. Hãy yêu cầu
  agent cha kiểm lại những gì quan trọng (mục "Cách viết bản giao việc").
- Nhóm agent có lời khi mỗi phần **lớn** (đọc nhiều file, ngữ cảnh riêng giúp agent chính không bị ngập) hoặc khi các phần
  thực sự chạy lâu song song. Ba file 10 dòng không phải trường hợp đó; đây chính là mục "Khi nào KHÔNG nên giao việc"
  được đo bằng tiền.
- Hai lần mỗi cách là quá ít để tin con số; nó cho thấy hướng. Hãy đo lại trên việc thật của bạn, với kích thước thật.

## Cách viết bản giao việc

Một subagent mới chỉ biết những gì bạn viết. Bản giao việc tốt có năm phần:

```text
MỤC TIÊU    Tìm vì sao test_login lỗi trên CI nhưng chạy được ở máy local.
NGỮ CẢNH    CI chạy Python 3.12 trong container; local là 3.11. Lỗi là timeout ở
            tests/test_auth.py::test_login sau khi cập nhật thư viện ở commit abc123.
ĐÃ LOẠI TRỪ Mạng: test dùng server giả cục bộ. Chập chờn: lỗi 10/10 lần trên CI.
PHẠM VI     Chỉ đọc. Không sửa code. Chỉ xem tests/, auth/ và cấu hình CI.
BÁO CÁO     Nguyên nhân gốc trong 3 câu, bằng chứng (file:dòng), và đề xuất sửa.
            Nếu không chắc, nói bước kiểm tra tiếp theo bạn sẽ làm.
```

Hai cái bẫy:

- Agent được giao việc có xu hướng **xác nhận giả thuyết nó được đưa**. Hãy yêu cầu nó kiểm chứng giả thuyết, và nói rõ
  nếu giả thuyết sai.
- Yêu cầu **bằng chứng** (đường dẫn, dòng, output của lệnh) trong báo cáo, để agent cha kiểm tra được thay vì phải tin.

## Giữ cây agent trong tầm kiểm soát

| Kiểm soát | Cách làm |
|---|---|
| Độ sâu | `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`; hoặc không cho worker công cụ `Agent` |
| Độ rộng | `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`; chia các đợt tỏa ra lớn thành từng lô |
| Chi tiêu | `max_budget_usd` trên query (tính cho cả cây); `maxTurns` cho mỗi `AgentDefinition` |
| Công cụ | Danh sách `tools` tối thiểu cho mỗi worker |
| Quan sát | Hook `SubagentStart` / `SubagentStop`; `parent_tool_use_id` trên các message trong luồng (chương 9) |
| Bền vững | Worker commit và push (hoặc lưu artifact) theo từng bước nhỏ (chương 11) |

## Lỗi thường gặp

- **Chi phí là tổng của mọi agent.** Độ sâu và độ rộng nhân nó lên.
- **Tóm tắt làm mất chi tiết.** Hãy đòi bằng chứng, không đòi kết luận.
- **Làm trùng việc.** Hai worker có bản giao việc chồng nhau sẽ đọc cùng những thứ giống nhau.
- **Mất việc.** Một agent được giao việc bị treo trước khi lưu sẽ mất hết (một tình huống thật ở chương 11).
- **Giới hạn tốc độ API.** Tỏa ra quá rộng có thể chạm rate limit của API; hãy chia thành lô
  ([hosting](https://code.claude.com/docs/en/agent-sdk/hosting)).

## Cần viết
- Cùng phép đo trên một việc lớn (ví dụ review 12 service), nơi ngữ cảnh riêng của mỗi worker thật sự có lợi.
