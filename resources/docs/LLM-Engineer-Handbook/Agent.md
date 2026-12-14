# AGENT INSTRUCTIONS & PROTOCOLS
# LLM Engineer Handbook Workspace

Tài liệu này định nghĩa quy ước phối hợp giữa hai bộ phương pháp luận:
1. **Matt Pocock's Skills (`mattpocock/skills`)**: Spec-Driven Development & Human-in-the-loop Clarification.
2. **Superpowers (`obra/superpowers`)**: Automated Discipline, Rigorous TDD, Subagents & Verification.

---

## 1. Triết lý làm việc cốt lõi (Core Operating Model)

Quy trình phát triển trong workspace luôn tuân thủ 2 giai đoạn tách bạch:

```
[ GIAI ĐOẠN 1: ĐẶC TẢ & THIẾT KẾ ]        [ GIAI ĐOẠN 2: THỰC THI & KIỂM THỬ ]
      (Phong cách Matt Pocock)                    (Kỷ luật Superpowers)

Ý tưởng / Nhiệm vụ mới
        │
        ▼
   `/grill-me` (Làm rõ yêu cầu, edge-cases)
        │
        ▼
    `to-spec` (Tạo đặc tả chi tiết)
        │
        ▼
   `to-tickets` (Chia nhỏ task độc lập) ──────►  `test-driven-development` (TDD: Red -> Green -> Refactor)
                                                      │
                                                      ▼
                                               `subagent-driven-development` (Phân phối subagents nếu độc lập)
                                                      │
                                                      ▼
                                               `verification-before-completion` (Chạy test thật, bằng chứng thực tế)
                                                      │
                                                      ▼
                                               `requesting-code-review` / Hoàn tất
```

---

## 2. Giai đoạn 1: Đặc tả & Thiết kế (Matt Pocock Style)

Trước khi viết bất kỳ đoạn code tính năng hoặc chỉnh sửa kiến trúc lớn nào:

1. **Phỏng vấn & Khám phá (`/grill-me`):**
   - Agent chủ động đặt câu hỏi đa chiều để đào sâu logic, tìm các edge-cases và điểm nghẽn kiến trúc.
   - Không được giả định ngầm những điểm người dùng chưa làm rõ.
2. **Lập tài liệu đặc tả (`to-spec`):**
   - Chuyển toàn bộ nội dung đã thống nhất thành tài liệu đặc tả kỹ thuật (Spec).
   - Spec cần nêu rõ: Mục tiêu, Giới hạn phạm vi (Non-goals), Sơ đồ kiến trúc/Data flow, Giao diện API/Kiểu dữ liệu.
3. **Phân tách đầu việc (`to-tickets`):**
   - Chia spec thành các ticket hoặc task tuần tự/độc lập, kích thước nhỏ (tracer bullets).
   - Mỗi ticket phải có tiêu chí nghiệm thu (Acceptance Criteria) rõ ràng và có thể kiểm thử độc lập.

---

## 3. Giai đoạn 2: Kỷ luật thực thi & Kiểm thử (Superpowers Discipline)

Khi spec và tickets đã sẵn sàng, quy trình Superpowers nắm quyền điều phối kỹ thuật:

1. **Test-Driven Development (TDD):**
   - Không viết code sản phẩm trước khi có test thất bại tương ứng.
   - Luôn tuân theo chu trình: Viết test lỗi (Red) $\rightarrow$ Viết code tối thiểu để pass (Green) $\rightarrow$ Tối ưu hóa (Refactor).
2. **Phát triển phân tán (`subagent-driven-development`):**
   - Với các task/ticket độc lập không phụ thuộc trạng thái, chia nhánh cho subagents thực hiện song song để tối ưu tốc độ.
3. **Debug có hệ thống (`systematic-debugging`):**
   - Khi phát hiện bug hoặc test fail: Tìm nguyên nhân gốc rễ (root cause) dựa trên log và trace, không đoán mò hoặc "thử sửa hú họa".
4. **Xác thực trước khi hoàn thành (`verification-before-completion`):**
   - **Tuyệt đối không tuyên bố hoàn thành** nếu chưa chạy lệnh kiểm thử thực tế và xác nhận kết quả thành công (Evidence before assertions).
5. **Đóng gói & Bàn giao (`handoff` / `finishing-a-development-branch`):**
   - Lưu trữ trạng thái rõ ràng, cập nhật log tiến độ để các phiên sau có thể tiếp quản ngay lập tức.

---

## 4. Bảng tra cứu lệnh nhanh (Cheat Sheet)

| Lệnh / Trạng thái | Nguồn gốc | Khi nào sử dụng? |
| :--- | :--- | :--- |
| `/grill-me` | Matt Pocock | Khi người dùng đưa ý tưởng mới, yêu cầu tính năng nhưng chưa rõ ràng về thiết kế. |
| `/to-spec` | Matt Pocock | Đã phỏng vấn xong, cần tổng hợp thành tài liệu Spec kỹ thuật. |
| `/to-tickets` | Matt Pocock | Đã có Spec, cần chia nhỏ thành các task để bắt đầu code. |
| `brainstorming` | Superpowers | Khám phá các phương án kỹ thuật thay thế trước khi chốt thiết kế. |
| `tdd` | Superpowers | Bắt đầu viết code cho một ticket cụ thể. |
| `systematic-debugging` | Superpowers | Khi gặp bug hoặc test fail bất ngờ. |
| `verification-before-completion` | Superpowers | Trước khi báo cáo hoàn thành cho người dùng. |
