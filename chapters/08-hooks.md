# 8. Hook

**Trạng thái:** Nháp · **Mục tiêu:** người đọc dùng hook để quan sát và áp chính sách mà không đốt token.

> **Trong chiếc xe.** Hook là cảm biến và khóa liên động đi dây sẵn trong xe: hộp đen ghi lại mỗi lần phanh và đánh
> lái, khóa liên động không cho nổ máy khi chưa thắt dây an toàn, tiếng chuông khi cửa còn mở. Chúng hoạt động bất kể
> tài xế nghĩ gì, và không tốn xăng trừ khi chúng bật lên một thông báo tài xế phải đọc.

## Hook là gì

Hook là **code của bạn, do harness chạy, tại một sự kiện trong vòng đời**. Trong Claude Code, hook thường là một lệnh
shell khai báo trong `settings.json`; trong Agent SDK, đó là một callback Python hoặc TypeScript
([Claude Code hooks](https://code.claude.com/docs/en/hooks), [SDK hooks](https://code.claude.com/docs/en/agent-sdk/hooks)).

Các sự kiện thường gặp:

| Sự kiện | Kích hoạt khi | Công dụng thường gặp |
|---|---|---|
| `SessionStart` | Session bắt đầu hoặc tiếp tục | Ghi log, chèn một chút ngữ cảnh |
| `UserPromptSubmit` | Một prompt được gửi | Thêm ngữ cảnh, chặn prompt |
| `PreToolUse` | Trước khi công cụ chạy | **Chính sách**: cho phép, từ chối, hỏi, sửa |
| `PostToolUse` | Sau khi công cụ trả kết quả | Kiểm toán, chạy linter sau khi sửa |
| `SubagentStart` / `SubagentStop` | Subagent bắt đầu / kết thúc | Theo dõi cây agent |
| `PreCompact` | Trước khi nén | Lưu trữ bản ghi đầy đủ |
| `Stop` | Agent kết thúc lượt của nó | Kiểm tra kết quả, thông báo |
| `SessionEnd` | Session kết thúc | Dọn dẹp |

Claude Code và SDK TypeScript có nhiều sự kiện hơn; SDK Python hỗ trợ một phần (xem bảng trong
[SDK hooks](https://code.claude.com/docs/en/agent-sdk/hooks) cho phiên bản của bạn).

## Chi phí: không token nào, trừ khi bạn lên tiếng

Hook chạy trong tiến trình của bạn, ngoài ngữ cảnh của model. Chúng tốn **0 token** trừ khi output của chúng được đưa
lại cho model: ngữ cảnh thêm từ `SessionStart` hoặc `UserPromptSubmit`, hoặc lý do chặn từ `PreToolUse`. Hãy giữ output
trống hoặc chỉ một dòng.

## Đầu vào hook nhận được

Claude Code truyền sự kiện dưới dạng JSON qua stdin. Các trường thường gặp gồm `session_id`, `transcript_path`, `cwd`,
`permission_mode` và `hook_event_name`; bên trong subagent có thêm `agent_id` và `agent_type`; `PreToolUse` thêm
`tool_name`, `tool_input` và `tool_use_id`. Ví dụ:

```json
{
  "session_id": "abc123",
  "transcript_path": "/home/user/.claude/projects/.../transcript.jsonl",
  "cwd": "/home/user/my-project",
  "hook_event_name": "PreToolUse",
  "tool_name": "Bash",
  "tool_input": { "command": "npm test" },
  "tool_use_id": "toolu_01ABC..."
}
```

Exit code: `0` là thành công (JSON trên stdout được áp dụng); `2` là lỗi chặn (với các sự kiện có thể chặn, hành động
dừng lại và stderr được gửi lại làm lý do); mọi giá trị khác là lỗi không chặn và hành động vẫn tiếp tục. **Muốn cưỡng
chế chính sách, hãy dùng exit 2** (hoặc JSON với `permissionDecision: "deny"`).

## Ví dụ 1: người quan sát không tốn token (hộp đen ghi hành trình)

[`code/hooks/observe.py`](../code/hooks/observe.py) nối thêm một dòng JSON cho mỗi sự kiện và không in gì ra:

```python
KEEP = ("session_id", "hook_event_name", "agent_id", "agent_type", "tool_name", "cwd")

event = json.load(sys.stdin)
record = {"ts": round(time.time(), 3), **{k: event[k] for k in KEEP if k in event}}
with open(log_path, "a") as fh:
    fh.write(json.dumps(record) + "\n")
sys.exit(0)        # không bao giờ chặn, không bao giờ in
```

Nó chỉ giữ ID và tên: không có prompt, không có tham số công cụ, nên log không chứa gì nhạy cảm. Đây là Lab 1 của dự án
thực hành (chương 16) và là nguồn dữ liệu thô cho dashboard (chương 9).

## Ví dụ 2: phanh (bộ chặn PreToolUse)

[`code/hooks/guard_bash.py`](../code/hooks/guard_bash.py) chặn xóa đệ quy cưỡng bức, force push, push lên `main` và
`curl | sh`:

```python
reason = check(event.get("tool_input", {}).get("command", ""))
if reason:
    print(f"Blocked by policy: {reason}. Ask the user to do this by hand.", file=sys.stderr)
    sys.exit(2)
```

## Ví dụ 3: đèn báo sau khi làm (PostToolUse chạy linter)

Khi agent vừa sửa một file, hook [`code/hooks/lint_after_edit.py`](../code/hooks/lint_after_edit.py) chạy bộ kiểm tra
(`ruff check` nếu có, nếu không thì trình biên dịch của Python) và **chỉ báo**, không chặn. Đăng ký với matcher
`Edit|Write`. Tool đã chạy xong khi hook này được gọi, nên nó không thể ngăn việc sửa; nó chỉ thêm một ghi chú cạnh
kết quả bằng trường `additionalContext`, để Claude thấy lỗi và tự sửa ở bước sau:

```json
{"hookSpecificOutput": {"hookEventName": "PostToolUse",
  "additionalContext": "Checker found problems in bad.py:\n..."}}
```

Hai chi tiết đáng học. File không lỗi thì hook **không in gì**, nên không tốn token. Báo cáo bị cắt ở 2000 ký tự, vì
mỗi ghi chú đi vào ngữ cảnh và được gửi lại ở mọi lượt sau ([chương 5](05-context-engineering.md)). Muốn chặn hẳn thì
trả `"decision": "block"` kèm `reason`; nhưng với linter, báo là đủ và ít gây vòng lặp sửa đi sửa lại.

> **Ví von.** Đèn "áp suất lốp" sáng sau khi xe đã lăn bánh: không dừng xe, nhưng tài xế thấy và xử lý.

## Ví dụ 4: chụp ảnh trước khi dọn cabin (PreCompact)

Trước khi Claude Code nén hội thoại (thay các lượt cũ bằng một bản tóm tắt), hook
[`code/hooks/backup_before_compact.py`](../code/hooks/backup_before_compact.py) chép file bản ghi (`transcript_path`)
sang `~/.agent-transcripts/<session>-<thời điểm>-<manual|auto>.jsonl`. Sự kiện `PreCompact` có matcher `manual`
(lệnh `/compact`) và `auto` (tự nén khi gần đầy).

Một cái bẫy chỉ có ở sự kiện này: khi hook `PreCompact` thoát 0, **stdout của nó được dùng làm chỉ dẫn cho bản tóm
tắt**. Một dòng `print` để debug sẽ âm thầm đổi nội dung tóm tắt. Vì vậy hook này không in gì cả, và có test kiểm tra
đúng điều đó. Thoát với mã 2 sẽ chặn việc nén; hook sao lưu không bao giờ làm vậy.

Muốn đưa bản sao lên object storage, đừng tải lên ngay trong hook: hook phải nhanh và chạy cục bộ. Để một tiến trình
khác (một timer gọi lệnh đồng bộ của CLI cloud) tải thư mục đó lên theo lịch.

> **Ví von.** Chụp ảnh cabin trước khi dọn: dọn xong vẫn biết trước đó có gì.

## Đăng ký hook

`.claude/settings.json` (dự án) — file đầy đủ ở
[`code/hooks/settings.example.json`](../code/hooks/settings.example.json):

```json
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "Bash",
        "hooks": [ { "type": "command",
                     "command": "python3 \"$CLAUDE_PROJECT_DIR\"/code/hooks/guard_bash.py" } ] }
    ],
    "SubagentStart": [
      { "hooks": [ { "type": "command",
                     "command": "python3 \"$CLAUDE_PROJECT_DIR\"/code/hooks/observe.py" } ] }
    ]
  }
}
```

`matcher` lọc theo tên công cụ (`Bash`, `Write|Edit`, `mcp__shop__.*`).

## Điều tương tự trong Agent SDK

```python
from claude_agent_sdk import ClaudeAgentOptions, HookMatcher

async def protect_env_files(input_data, tool_use_id, context):
    path = input_data["tool_input"].get("file_path", "")
    if path.split("/")[-1].lower() == ".env":
        return {"hookSpecificOutput": {
            "hookEventName": input_data["hook_event_name"],
            "permissionDecision": "deny",
            "permissionDecisionReason": "Cannot modify .env files",
        }}
    return {}

options = ClaudeAgentOptions(
    hooks={"PreToolUse": [HookMatcher(matcher="Write|Edit", hooks=[protect_env_files])]}
)
```

(Phỏng theo trang [SDK hooks](https://code.claude.com/docs/en/agent-sdk/hooks).) Lưu ý chính tài liệu cảnh báo:
matcher này không thấy file `.env` được ghi bằng lệnh `Bash`, đó là lý do sandbox quan trọng (chương 7).

## Kiểm thử hook

Hook là những chương trình nhỏ: hãy test chúng như chương trình. [`code/tests/test_hooks.py`](../code/tests/test_hooks.py)
đưa JSON vào stdin và kiểm tra exit code, stderr và dòng log, kể cả các trường hợp "đầu vào hỏng không bao giờ làm lỗi"
và "không ghi nội dung prompt vào log".

## Bảo mật cho hook

- Hook chạy **với quyền của người dùng của bạn** và thấy mọi tham số công cụ. Hãy review hook của bên thứ ba (từ plugin,
  từ repo vừa clone) như review một script bạn sắp chạy.
- Hook chậm làm chậm mọi lần gọi công cụ. Hãy giữ nó nhanh, hoặc dùng hook bất đồng bộ của SDK cho việc chạy nền.
- Hook bị lỗi nên **mở** (cho qua) với hook quan sát và **đóng** (chặn) với hook chính sách (`on_failure="block"` trong
  `HookMatcher` của SDK).

## Cần viết
- Hook `Stop` kiểm tra test trước khi cho agent dừng (dùng `decision: block` có giới hạn số lần).
