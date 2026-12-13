# Chuyến xe còn thiếu một chữ ký

Chiếc xe chở giấy đã về bãi. Mai nhận chìa khóa, nhìn phiếu G07 và thấy hai con số. Bên xuất ghi ba kiện, bên nhận ký hai. Anh lái xe nhớ mình đã dừng hai lần. Mai có thể hỏi anh ở lần dừng nào người nhận ký, nhưng trước hết cô cần biết bản kê nào đi cùng chuyến. Nếu vội gửi thư báo mất hàng, cô sẽ biến một chỗ thiếu bằng chứng thành một lời buộc trách nhiệm.

Đọc xong chương này, bạn sẽ vẽ được một lượt agent bằng ba động từ **đề nghị, thực hiện, quan sát**. Đến phần thực hành, bạn sẽ dùng chính ba động từ ấy để tìm nơi đặt phép kiểm quyền.

## Nhìn qua kính chắn gió

Khi cổng chính đóng, tài xế quan sát biển chỉ dẫn rồi chọn cổng phụ. Điều thú vị nằm ở thời điểm anh chọn đường. Nếu cổng chính mở, anh không cần biết cổng phụ nằm đâu. Agent đọc hồ sơ cũng vậy. Nếu hai bảng đã khớp, việc mở toàn bộ biên nhận chỉ tốn thời gian và làm lộ thêm dữ liệu. Một lần đọc có ích khi kết quả của nó có thể thay đổi quyết định tiếp theo.

Phép ví von có một giới hạn quan trọng. Tài xế có thể nhìn trực tiếp ra đường, phanh xe và chịu trách nhiệm về quyết định đó. Model chỉ thấy thông tin ứng dụng đưa vào. Khi nó đề nghị đọc biên nhận, một chương trình khác mới có khả năng mở dữ liệu. Trách nhiệm về quyền mở phiếu nằm ở bên triển khai chương trình.

## Bỏ chiếc xe sang một bên

Ở hồ sơ G07, phép trừ chạy bằng code. Nếu hai bảng cùng dùng đơn vị kiện, kết quả là `3 - 2 = 1`. Khi phải tìm nguyên nhân, model có thể đề nghị `doc_phieu("G07")`. Harness kiểm tra đề nghị, thực hiện thao tác được phép rồi đưa quan sát trở lại phiên. Nếu phiếu ghi hai kiện nhưng chưa có chứng từ bổ sung, câu trả lời có căn cứ chỉ là “hai bảng lệch một kiện”. Người phụ trách quyết định bước tiếp theo.

![Ba bước từ chênh lệch đến bản nháp](../assets/g07-quyet-dinh.svg)

*Hình 1. Số học tạo tín hiệu; biên nhận bổ sung bằng chứng. Dòng cuối đánh dấu nơi công việc quay về với Mai.*

## Thử ngồi vào ghế của Mai

Hãy ghi dự đoán cho G09: một bảng ghi một kiện, bảng kia ghi một thùng. Số trên giấy giống hệt nhau. Có thể đóng hồ sơ chưa? Chạy `python examples/doi_soat.py` từ thư mục gốc. Dòng cần tìm là `G09 can_xac_minh_don_vi`. Nếu chương trình trả số không, phép trừ đã xảy ra trước khi kiểm tra đơn vị.

Một lỗi tinh tế hơn là ghi “tài xế xác nhận giao thiếu”. Trong dữ liệu mẫu, anh chỉ nhớ số lần dừng. Dẫn lại câu trả lời như một lời xác nhận vừa vượt quá bằng chứng vừa làm sai audit. Khi thiết kế trường cho bản nháp, tách điều đã đo, nguồn đã đọc và câu hỏi còn mở.

## Bài tập và lời giải

Nếu Mai chỉ hỏi “phiếu nào lệch số lượng?”, hãy gạch khỏi sơ đồ mọi bước có thể bỏ. Với G07, chỉ cần kiểm đơn vị và trừ hai cột. Nếu cô hỏi thêm “soạn lời hỏi kho”, giữ bước đọc biên nhận và điểm chờ duyệt. Khi biên nhận thiếu chữ ký, câu hỏi gửi cho người duyệt nên nêu mã phiếu và chứng từ còn thiếu. Việc tự chọn một nguyên nhân sẽ làm kết quả kém chính xác hơn.

## Tóm tắt

Chuyến xe cho ta trực giác về quyết định thay đổi theo quan sát. Mô hình kỹ thuật cho ta vị trí chính xác để đặt trách nhiệm. Chương tiếp theo lần theo lịch sử của ý tưởng này, rồi cả cuốn sách quay lại G07 để thử từng quyết định bằng dữ liệu hư cấu.
