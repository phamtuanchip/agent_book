# 1. Agent là gì: vòng lặp

**Trạng thái:** Nháp · **Mục tiêu:** người đọc giải thích được agent trong một câu, đọc hiểu từng dòng của một vòng lặp
chạy được, và ước lượng được một lần chạy tốn bao nhiêu.

> **Trong chiếc xe.** Tài xế nhìn đường, quyết định, đạp bàn đạp hoặc đánh lái, rồi nhìn lại. Chiếc xe làm việc di
> chuyển; tài xế chỉ quyết định. Một chuyến đi gồm rất nhiều chu kỳ ngắn như vậy, và kết thúc khi đến nơi, hoặc khi có
> người tấp vào lề vì hết xăng, hết giờ hoặc hết kiên nhẫn.

## Vòng lặp

1. **Ngữ cảnh** (system prompt + nhiệm vụ + lịch sử đến giờ) được gửi cho model.
2. Model trả lời bằng văn bản, hoặc bằng một hay nhiều **tool call** ("đọc file này", "chạy `npm test`").
3. **Harness** chạy các công cụ đó sau khi kiểm tra quyền, rồi nối kết quả vào ngữ cảnh.
4. Lặp lại cho tới khi model trả lời mà không gọi công cụ nào, hoặc một giới hạn dừng vòng lặp.

Model chỉ suy nghĩ và đề xuất; harness mới là thứ hành động. Sự phân tách đó là ý quan trọng nhất của cuốn sách: mọi
thứ về an toàn, chi phí và khả năng quan sát đều diễn ra trong harness, vì đó là nơi hành động xảy ra.

Định nghĩa của chính Anthropic cũng vạch ranh giới như vậy: **workflow** là hệ thống trong đó model và công cụ đi theo
những đường code định sẵn; **agent** là hệ thống trong đó model tự điều khiển quá trình và việc dùng công cụ của mình
([Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)).

## Một lượt, từng bước

Những gì đi qua đường truyền trong một lượt của Messages API
([tổng quan tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)):

```text
BẠN → API   system: "You answer questions about a project…"
            tools:  [list_files(folder)]
            messages: [user: "Which Markdown files are in chapters/?"]

API → BẠN   stop_reason: "tool_use"
            content: [tool_use id=t1 name=list_files input={"folder": "chapters"}]

BẠN         chạy list_files("chapters")  →  "chapters/00-start-here-the-car.md\n…"

BẠN → API   cùng system và tools, messages + [assistant: tool_use t1] + [user: tool_result t1 "…"]

API → BẠN   stop_reason: "end_turn"
            content: [text "There are 21 Markdown files: …"]
```

![Một lượt của agent có gọi công cụ, theo thời gian](../assets/agent-turn.png)

Hãy để ý ba điều:

- **Toàn bộ hội thoại được gửi lại mỗi lần.** Model không giữ trạng thái giữa các lần gọi; harness giữ.
- **Model không bao giờ tự chạy gì.** Nó trả về một yêu cầu có cấu trúc; code của bạn quyết định có chạy hay không.
- **`stop_reason` điều khiển vòng lặp.** `tool_use` nghĩa là "chạy mấy cái này rồi quay lại"; `end_turn` nghĩa là
  "xong". Các giá trị khác bạn phải xử lý: `max_tokens` (câu trả lời bị cắt), `pause_turn` (một công cụ phía máy chủ
  tạm dừng; gửi lại lịch sử để chạy tiếp) và `refusal` (model từ chối vì lý do an toàn).

## Một vòng lặp hoàn chỉnh bạn có thể chạy

[`code/examples/manual_loop.py`](../code/examples/manual_loop.py) là một agent đầy đủ trong khoảng 100 dòng, với một
công cụ chỉ đọc, một hàng rào ngăn nó ra khỏi thư mục dự án, và giới hạn số lượt. Phần lõi:

```python
def run_agent(client, task, root, max_turns=MAX_TURNS):
    messages = [{"role": "user", "content": task}]
    for _turn in range(max_turns):
        response = client.beta.messages.create(
            model=MODEL, max_tokens=16000, system=SYSTEM, tools=TOOLS, messages=messages,
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
        )
        messages.append({"role": "assistant", "content": response.content})
        if response.stop_reason == "tool_use":
            results = []
            for block in response.content:
                if block.type == "tool_use":
                    text, is_error = list_files(root, block.input.get("folder", ""))
                    results.append({"type": "tool_result", "tool_use_id": block.id,
                                    "content": text, "is_error": is_error})
            messages.append({"role": "user", "content": results})
            continue
        if response.stop_reason == "pause_turn":
            continue
        if response.stop_reason == "refusal":
            return "[the model declined this request]"
        return "".join(b.text for b in response.content if b.type == "text")
    return f"[stopped: reached {max_turns} turns]"
```

Những chi tiết quan trọng, mỗi chi tiết đều lấy từ tài liệu chính thức:

- Nối **toàn bộ** `response.content`, không chỉ phần văn bản: nó chứa các tool call (và, với các model hiện tại, các
  khối thinking) mà yêu cầu tiếp theo phải mang theo.
- Mỗi `tool_result` mang `tool_use_id` của lời gọi mà nó trả lời. Kết quả của một lượt được gửi lại cùng nhau trong
  **một** message của user.
- Công cụ bị lỗi được báo bằng `is_error: true`, không bị bỏ đi. Khi đó model có thể thử cách khác.
- `fallbacks="default"` (header beta `server-side-fallback-2026-07-01`) cho phép API chạy lại yêu cầu bị từ chối bằng
  một model dự phòng ngay trong cùng lần gọi. Xóa cả hai dòng nếu bạn không muốn điều đó.
- `strict: true` trên định nghĩa công cụ buộc tham số model đưa ra khớp chính xác với schema.

Chạy thử:

```bash
pip install anthropic
ant auth login          # hoặc đặt biến ANTHROPIC_API_KEY
python code/examples/manual_loop.py "Which Markdown files are in chapters/?"
```

Các test trong [`code/tests/test_examples.py`](../code/tests/test_examples.py) thay client API bằng một bản giả, nên
chạy được offline: `python -m unittest discover -s code/tests`.

## Cùng vòng lặp đó, với Tool Runner

Vòng lặp ở trên bạn tự viết từng dòng: gọi model, xem `stop_reason`, chạy công cụ, ghép `tool_result`, gọi lại. SDK
`anthropic` có sẵn một **Tool Runner** (**beta**,
[tài liệu](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-runner)) làm đúng những việc đó. Ví von:
xe số sàn và xe số tự động. Động cơ, tài xế và đường đi giống nhau; chỉ việc sang số không còn là của bạn.

[`code/examples/tool_runner_loop.py`](../code/examples/tool_runner_loop.py), phần quan trọng:

```python
from anthropic import Anthropic, beta_tool
from anthropic.lib.tools import ToolError


@beta_tool
def list_files(folder: str) -> str:
    """List the files in a folder of the project, one path per line.

    Args:
        folder: Folder relative to the project root, e.g. 'chapters'.
    """
    target = (ROOT / folder).resolve()
    if ROOT.resolve() not in (target, *target.parents):
        raise ToolError(f"Refused: {folder!r} is outside the project.")   # về Claude với is_error: true
    ...


runner = client.beta.messages.tool_runner(
    model=MODEL, max_tokens=16000, tools=[list_files], max_iterations=10,
    messages=[{"role": "user", "content": task}],
)
final = runner.until_done()
```

| | Tự viết (`manual_loop.py`) | Tool Runner (`tool_runner_loop.py`) |
|---|---|---|
| Vòng `for`, kiểm `stop_reason`, ghép `tool_result` | Bạn viết | Runner làm |
| Schema của công cụ | Bạn viết JSON Schema | Sinh từ chữ ký hàm và docstring (`@beta_tool`) |
| Công cụ báo lỗi | Trả `is_error: True` bằng tay | `raise ToolError(...)`; ngoại lệ khác cũng thành `is_error`, kèm log |
| Giới hạn lượt | `for _ in range(max_turns)` | `max_iterations` |
| Hàng rào an toàn của công cụ | Của bạn | **Vẫn của bạn**: runner không kiểm tham số thay bạn |
| Khi cần xen vào giữa các lượt | Sửa vòng lặp | Lặp `for message in runner:` và `break`, hoặc `append_messages()` |

Thứ không đổi là thứ quan trọng nhất: **hàng rào trong công cụ**. Runner gọi hàm của bạn với tham số do model chọn,
giống hệt vòng lặp tự viết. Test offline (`ToolRunnerExampleTest` trong `code/tests/test_examples.py`) kiểm schema sinh
ra từ docstring và hàng rào `../..`; lần gọi model thật cần API key nên chưa được chạy khi viết sách.

Chương 2 đặt Tool Runner cạnh ba harness khác; điểm khác lớn nhất so với Agent SDK là Tool Runner **chỉ** chạy công cụ
của bạn, không có sẵn công cụ đọc file, chạy lệnh hay subagent.

## Mô hình chi phí: xăng cho mỗi km tăng theo độ dài chuyến

Mỗi lượt tính tiền **toàn bộ token đầu vào** (cả ngữ cảnh) cộng với **token đầu ra**. Ngữ cảnh lớn dần theo mỗi kết
quả công cụ, nên các lượt sau đắt hơn các lượt đầu.

Ước lượng cho một phiên lập trình 20 lượt (số liệu minh họa, hãy xem [bảng giá](https://platform.claude.com/docs/en/about-claude/pricing)
hiện hành trước khi dựa vào):

| | Token |
|---|---|
| System prompt + định nghĩa công cụ (phần đầu ổn định) | 12.000 |
| Nhiệm vụ | 300 |
| Nội dung mới trung bình mỗi lượt (kết quả công cụ + đầu ra model) | 2.500 |
| Ngữ cảnh ở lượt *n* | 12.300 + 2.500 × (*n* − 1) |
| Tổng đầu vào qua 20 lượt | 20 × 12.300 + 2.500 × (0 + 1 + … + 19) = 246.000 + 475.000 = **721.000** |
| Đầu ra qua 20 lượt (≈ 400 mỗi lượt) | **8.000** |

Không có cache, phần đầu vào chiếm gần hết hóa đơn. Với **prompt caching**
([tài liệu](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)), phần đầu lặp lại của mỗi yêu cầu
được đọc từ cache với giá chỉ bằng một phần nhỏ giá đầu vào bình thường, nên phần lớn 721.000 token đó trở nên rẻ.
Các harness như Claude Code và Agent SDK tự động dùng cache; một vòng lặp viết tay phải tự đặt điểm ngắt cache
(chương 10).

Quy tắc kinh nghiệm:

- Hóa đơn phụ thuộc vào **agent đọc bao nhiêu**, không phải nó viết bao nhiêu.
- Một file log khổng lồ đọc một lần sẽ ở lại trong ngữ cảnh cho mọi lượt sau. Hãy đọc ít hơn, hoặc giao việc đọc cho
  một subagent trả về bản tóm tắt (chương 4).
- Đánh giá chi phí **theo mỗi việc hoàn thành**, không theo mỗi yêu cầu: một lượt rẻ hơn mà phải thử lại ba lần thì
  không hề rẻ hơn.

## Khi nào không nên xây agent

Agent là cách dùng model đắt nhất và khó đoán nhất. Anthropic khuyên bắt đầu bằng thứ đơn giản nhất chạy được
([Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)):

| Nhu cầu | Dùng |
|---|---|
| Phân loại, trích xuất, tóm tắt, trả lời một câu hỏi | Một lần gọi model |
| Vài bước đã biết theo thứ tự đã biết | Một **workflow**: code của bạn gọi model ở mỗi bước |
| Những bước không liệt kê trước được, quyết định dần trong lúc làm | Một **agent** |

Chỉ xây agent khi cả bốn điều đều đúng: nhiệm vụ nhiều bước và khó mô tả trước; kết quả xứng đáng với chi phí và thời
gian thêm; model giỏi loại việc này; và sai sót có thể phát hiện và hoàn tác (test, review, rollback).

Trong chiếc xe: không ai thuê tài xế riêng chỉ để lùi xe ba mét ra khỏi gara.

## Lỗi thường gặp

- **Không giới hạn số lượt.** Một nhiệm vụ mở ("cải thiện codebase này") có thể lặp rất lâu. Luôn đặt giới hạn lượt và
  chi phí.
- **Bỏ tool call khỏi lịch sử.** Khi đó yêu cầu tiếp theo bị lỗi hoặc model mất dấu.
- **Tin tưởng tham số công cụ.** Model chọn tham số. Hãy kiểm tra chúng như kiểm tra một form web (hàng rào trong
  `list_files` ở trên).
- **Giấu lỗi.** Trả lỗi về dưới dạng tool result với `is_error: true`; model thường tự khắc phục được.

## Cần viết
- Chạy thật `tool_runner_loop.py` với API key, ghi số lượt và chi phí cạnh `manual_loop.py`.
