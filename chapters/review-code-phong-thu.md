# Một buổi review code phòng thủ

Mai gửi cho Hà một thay đổi nhỏ: “Bỏ bước kiểm đơn vị để xử lý CSV nhanh hơn.” Diff có ít dòng và mọi test cũ của nhóm đều dùng kiện. Trong chương này bạn sẽ giao một nhiệm vụ review có giới hạn, kiểm nhận xét bằng fixture và thiết kế điều phối khi có hai người đọc độc lập.

## Hợp đồng của người review

Đầu vào là revision cụ thể, phần diff của hàm đối soát và test offline đi kèm. Đầu ra cần tên hàm, điều kiện gây sai, dữ liệu hư cấu tái hiện và kết quả mong đợi. Phiên chỉ được đọc. Chạy bộ test đã biết có thể được giao cho một tiến trình riêng trong môi trường thử giới hạn tài nguyên. Khi tiếp nhận repo bên ngoài, bản thân việc chạy test là thực thi code, vì vậy người vận hành phải biết code nào sẽ chạy và thư mục nào tiến trình đó được ghi.

Cho đoạn sửa giả định:

```diff
-        elif a[key][0] != b[key][0]:
-            yield key, "can_xac_minh_don_vi"
         else:
             yield key, format(a[key][1] - b[key][1], "+d")
```

Hà không cần phỏng đoán hiệu năng. Hai hàng `G09,kien,1` và `G09,thung,1` đủ để đọc ra hậu quả. Sau thay đổi, nhánh cuối trả `+0`, làm phiếu biến mất khỏi hàng cần xác minh. Với code đang giữ trong sách, kết quả thực là `can_xac_minh_don_vi`. Đây là nhận xét có thể kiểm lại trong `test_bang`. Câu “thay đổi có thể không an toàn” chưa cho tác giả biết sửa chỗ nào.

## Tách hai nhiệm vụ

```text
Điều phối → người đọc diff  → điều kiện bị bỏ
         → người đọc test  → ca G09, output mong đợi
                               ↓
                    ghép theo tên hàm và mã ca
                               ↓
                       người duyệt nhận xét
```

*Hai nhánh độc lập có thể đọc song song. Mũi tên hội tụ chỉ bước kiểm chứng bằng chứng chung. Kết luận hợp nhất cần do một đầu mối chịu trách nhiệm.*

Nếu hai bên trùng nhận xét về G09, chỉ giữ một phát hiện kèm hai căn cứ. Nếu bên đọc diff lo về tốc độ còn bên đọc test chỉ tìm lỗi đúng sai, không được lấy số phiếu đa số để kết luận về tốc độ. Muốn đo hiệu năng cần bài đo đại diện với cùng dữ liệu và môi trường. Đề bài này chỉ yêu cầu review tính đúng đắn.

## Góc đào sâu · ngân sách điều phối

Giả sử yêu cầu có hạn 30 giây và có hai slot xử lý. Mỗi nhánh có deadline 10 giây, dành phần còn lại cho ghép và duyệt. Khi một nhánh chậm, yêu cầu chính có thể trả nhận xét có căn cứ đã nhận cùng cờ “thiếu kết quả kiểm test”. Nếu coi nhánh im lặng là thành công, vận hành sẽ mất khả năng nhận ra bộ kiểm thử đang hỏng. Nếu một task chỉ cần một fixture và một hàm ngắn, chi phí tạo hai context riêng thường lớn hơn giá trị chia nhỏ.

## Lỗi thường gặp

Để hai subagent cùng sửa file sẽ khiến thao tác sau ghi đè thao tác trước. Bài này chỉ yêu cầu nhận xét, vì vậy hai bên trả kết quả có cấu trúc và một người sở hữu quyết định sửa. Lỗi khác là ghi “test đã chạy” khi chỉ đọc mã test. Phân biệt ba mức bằng chứng: đọc diff, dự đoán output và thực thi test có ghi exit code.

## Bài tập và lời giải

Chạy `python -B -m unittest discover -s examples -p test_doi_soat.py`. Output của bản nguồn là năm test thành công. Đề xuất một ca mới cho phiếu có mặt ở bảng nhận mà vắng ở bảng xuất. Đáp án là trả `thieu_dong` cùng mã phiếu. Giá trị `0` sẽ nhập nhằng giữa không có bằng chứng và có bằng chứng về số lượng bằng không. Một nhận xét tốt nên nêu rõ hai ý nghĩa này và chỉ ra hàm cần giữ sự phân biệt.

## Tóm tắt

Một review có giá trị gắn nhận xét với hành vi quan sát được. Đặt giới hạn đầu vào, quyền, thời gian và định dạng output trước khi chia việc cho nhiều phiên.
