# Phát triển Agent với Claude

**Ấn bản tiếng Việt** · [Đọc sách](https://phamtuanchip.github.io/agent_book/) · [Tải PDF](https://phamtuanchip.github.io/agent_book/phat-trien-agent-voi-claude.pdf)

Nguồn Markdown và ví dụ của ấn bản được chọn trong `tools/build_edition.py`. Chạy `python -B -m unittest discover -s examples` để thử offline. Dựng HTML và PDF bằng `python -B tools/build_edition.py` (Python Markdown và Chrome/Edge). Bản tiếng Anh và các tài liệu bên dưới thuộc lần biên soạn trước.


Sách thực hành về AI agent cho người bắt đầu từ số 0: agent là gì; cách xây, chạy, quan sát và quản trị agent với
Claude (Claude Code, Claude Agent SDK, Messages API và Managed Agents); và cuối cùng là cách thiết kế, tự xây
**nền tảng agent độc lập của riêng bạn**.

> **Trạng thái:** bản nháp đầy đủ đầu tiên (2026-12-12). Sách viết bằng tiếng Việt trước;
> [bản tiếng Anh](en/README.md) đi theo sau. Thông tin sản phẩm lấy từ tài liệu chính thức tại thời điểm đó; nhiều
> tính năng đang ở giai đoạn beta hoặc research preview, nên hãy đối chiếu với tài liệu mới nhất trước khi dùng (xem
> [Nguồn tham khảo](chapters/appendix-b-sources.md)). Code trong [`code/`](code/README.md) chạy được và có test
> offline.

![Kiến trúc tổng quan](assets/agent-architecture.png)

## Tóm tắt trong một đoạn

Agent là một vòng lặp: model đọc ngữ cảnh, yêu cầu gọi công cụ (tool), một **harness** chạy các công cụ đó rồi trả kết
quả lại cho model, cứ thế cho đến khi xong việc. Sách giải thích bằng hình ảnh chiếc ô tô. Model là **tài xế**; harness
là **động cơ và hệ truyền động**; công cụ là **bộ điều khiển** (vô lăng, chân ga, phanh); token là **nhiên liệu**;
**guardrail** là phanh và rào chắn; hook là **cảm biến**; dashboard là **bảng đồng hồ (táp-lô)**; bộ điều phối
(orchestrator) là **người điều phối đội xe**. Anthropic là **hãng sản xuất**, bán động cơ (API), khung gầm có sẵn
động cơ (Agent SDK), dịch vụ cho thuê xe kèm tài xế (Managed Agents) và chiếc xe hoàn chỉnh của chính hãng (Claude
Code). Nền tảng agent là **đại lý ô tô** phục vụ khách hàng dựa trên tất cả những thứ đó; nền tảng độc lập là
**đại lý đa thương hiệu**. [Chương 0](chapters/00-start-here-the-car.md) có bản đồ đầy đủ.

## Mục lục

| # | Chương | Trạng thái |
|---|---|---|
| 0 | [Bắt đầu: AI agent giải thích bằng chiếc ô tô](chapters/00-start-here-the-car.md) | Nháp |
| | **Phần I. Ghế lái: một agent** | |
| 1 | [Agent là gì: vòng lặp](chapters/01-the-agent-loop.md) | Nháp |
| 2 | [Harness: bốn cách chạy vòng lặp](chapters/02-harnesses.md) | Nháp |
| 3 | [Định nghĩa agent: các loại, fork hay mới, chạy ở đâu](chapters/03-defining-agents.md) | Nháp |
| 4 | [Hệ nhiều agent: subagent, bộ điều phối và các mẫu](chapters/04-multi-agent.md) | Nháp |
| 5 | [Kỹ thuật ngữ cảnh](chapters/05-context-engineering.md) | Nháp |
| 6 | [Công cụ và tích hợp: tool có sẵn, MCP, skill, plugin](chapters/06-tools-and-integrations.md) | Nháp |
| | **Phần II. Phanh, đồng hồ và bảo dưỡng** | |
| 7 | [Guardrail và bảo mật](chapters/07-guardrails-and-security.md) | Nháp |
| 8 | [Hook](chapters/08-hooks.md) | Nháp |
| 9 | [Quan sát và dashboard](chapters/09-observability.md) | Nháp |
| 10 | [Kiểm soát chi phí](chapters/10-cost-control.md) | Nháp |
| 11 | [Độ tin cậy và phục hồi](chapters/11-reliability.md) | Nháp |
| 12 | [Evals và kiểm thử agent](chapters/12-evals-and-testing.md) | Nháp |
| | **Phần III. Đội xe và đại lý: nền tảng** | |
| 13 | [Chạy agent không cần người trông: nền, worktree, cloud, lịch](chapters/13-unattended-agents.md) | Nháp |
| 14 | [Con người trong vòng lặp và quản trị](chapters/14-human-in-the-loop-and-governance.md) | Nháp |
| 18 | [Thiết kế nền tảng agent độc lập](chapters/18-agent-platform-architecture.md) | Nháp |
| 19 | [Tự xây: nền tảng agent tối giản trên Claude Agent SDK](chapters/19-build-a-minimal-platform.md) | Nháp |
| | **Phần IV. Thực hành và thị trường** | |
| 15 | [Tình huống thực tế: trang quản trị web do agent xây](chapters/15-case-study-admin-console.md) | Nháp |
| 16 | [Dự án thực hành: ai-orchestration, dashboard agent tự làm](chapters/16-practice-project-ai-orchestration.md) | Nháp |
| 17 | [So sánh các hệ sinh thái agent: Claude, OpenAI, GitHub Copilot, Google](chapters/17-ecosystem-comparison.md) | Nháp |
| 20 | [Bản đồ hệ sinh thái Claude: từ động cơ đến chiếc xe trong showroom](chapters/20-claude-ecosystem-map.md) | Nháp |
| A | [Thuật ngữ (Anh / Việt / ô tô)](chapters/appendix-a-glossary.md) | Nháp |
| B | [Nguồn tham khảo và đọc thêm](chapters/appendix-b-sources.md) | Nháp |

Chương 18 và 19 giữ nguyên số để liên kết không bị đổi; hãy đọc chúng sau chương 14.

## Lộ trình đọc

- **Mới biết về AI agent:** 0 → 1 → 2 → 3 → 6 → 7, chạy các ví dụ trong [`code/`](code/README.md), rồi đọc tiếp theo
  thứ tự.
- **Đã dùng Claude Code:** đọc lướt 0-3, đọc kỹ 5-12, rồi 18-19.
- **Đang lên kế hoạch xây nền tảng:** 0, 2, 7, 9, 14, 18, 19, và 17 để chọn hãng.

## Hướng dẫn cho người viết

- Mỗi chương một file. Giữ khối đầu chương (trạng thái, mục tiêu, người đọc đạt được gì) và danh sách "Cần viết";
  xóa một mục khi đã viết xong.
- Mở đầu bằng ô "Trong chiếc xe" dùng bản đồ ở chương 0 (tài xế, đại lý, hãng), sau đó là một ví dụ thật (cấu hình,
  lệnh, đoạn code ngắn), rồi liệt kê các lỗi thường gặp.
- Code chạy được nằm trong `code/` kèm test offline (`python -m unittest discover -s code/tests`); chương trích dẫn từ
  đó.
- Mọi thông tin sản phẩm đều có liên kết tới tài liệu chính thức trong phụ lục B. Đánh dấu rõ tính năng beta và
  research preview.
- Không đưa khóa bí mật, hostname nội bộ, repo riêng hay dữ liệu công ty vào ví dụ. Dùng tên trung lập
  (`my-dashboard`, `example.com`).
- Code mẫu phải chạy được. Không đoán tên trong SDK: chép từ tài liệu chính thức.
- Ngôn ngữ: **tiếng Việt trước**. Giữ thuật ngữ tiếng Anh khi đó là tên trong sản phẩm hoặc code (agent, hook, tool,
  harness, MCP…), kèm giải thích tiếng Việt ở lần đầu xuất hiện và trong phụ lục A. Bản tiếng Anh trong `en/` cập nhật
  theo sau.

## Giấy phép (License)

Phần văn bản, hình minh họa và mã ví dụ do Pham Tuan sở hữu trong dự án này được cấp theo [MIT License](LICENSE). Giấy phép này **không** cấp quyền đối với tài liệu của bên thứ ba, thương hiệu, hình hoặc trích đoạn tài liệu/mã của bên thứ ba; các phần này vẫn tuân theo giấy phép và quyền của chủ sở hữu tương ứng. Cụ thể, hình tham chiếu `assets/reference/claude-ecosystem-infographic.gif` được ghi công cho Rakesh Gohel (@rakeshgohel01), và không thuộc MIT của dự án. Các đoạn minh họa dựa trên tài liệu chính thức phải tôn trọng điều khoản của nguồn. Xem [Phụ lục B](chapters/appendix-b-sources.md) để truy nguồn và kiểm tra quyền sử dụng riêng.

Original material owned by Pham Tuan is MIT-licensed. Third-party material, trademarks, referenced or adapted documentation/code, and the credited Rakesh Gohel infographic are excluded; their respective rights and license terms remain in effect.
