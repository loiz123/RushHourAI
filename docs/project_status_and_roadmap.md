# Trạng thái dự án & Việc cần làm — RushHourAI (P01)

Tài liệu tổng hợp dựa trên `P01.pdf`, `P01 Rush Hour — Gantt Chart & Checklist.xlsx` và hiện trạng mã nguồn trong `RushHourAI`.

---

## 1. Khả năng chạy hiện tại
- **Chạy qua CLI (`main.py`) / GUI:** Chưa chạy được (`main.py` đang trống, chưa có GUI).
- **Chạy qua Python API & Unit tests:** Đã chạy được phần engine và đủ cả 4 thuật toán (`bfs`, `dfs`, `ucs`, `astar`) với **22/22 unit tests PASSED** (`python -m unittest discover -s tests -v`).

---

## 2. Những gì ĐÃ LÀM

### Phần Người 1 (Trần Đại Phát) & Hợp đồng chung
- `Source/vehicle.py`: `VehicleSpec`, `BoardSpec` chuẩn hóa thứ tự xe theo `id`.
- `Source/state.py`: `State(positions, exited)` bất biến và `canonical_key()`.
- `Source/validator.py`, `Source/parser.py`: `validate_puzzle`, `parse_puzzle`, `load_puzzle` (hỗ trợ bảng 6x6, 7x7 và kiểm tra lỗi `INVALID`).
- `Source/engine.py`: `Action`, `is_goal`, `build_grid`, `actions` (tie-breaking cố định), `result`, `verify_solution`.
- `Source/search_utils.py`: `SearchLimits`, `SearchResult`, `action_cost` (`uniform`, `distance`, `vehicle_length`), `reconstruct_path`, `ResourceTracker` (`TIMEOUT`, `OUT_OF_MEMORY`).
- `Source/algorithms/bfs.py`: BFS dùng `collections.deque`, `visited`, `reconstruct_path`, đếm `expanded`/`generated`, kiểm tra `TIMEOUT`/`OUT_OF_MEMORY`.
- `tests/test_engine.py` (6 tests), `tests/test_search_utils.py` (3 tests), `tests/test_bfs.py` (6 tests, gồm đối chiếu 4 solver & edge cases), `tests/sample_spec.json`.

### Phần Người 2 (Bành Phát Thịnh)
- `Source/algorithms/heuristic.py`: `blocking_cars_heuristic` ($h = 1 + \text{số xe chắn trực tiếp } X$, $h(\text{goal}) = 0$) và `zero_heuristic` ($h = 0$).
- `Source/algorithms/dfs.py`: DFS lặp chống chu trình bằng `best_depth`, giới hạn `max_depth`, theo dõi `TIMEOUT`/`OUT_OF_MEMORY`.
- `Source/algorithms/ucs.py`: UCS dùng `heapq`, `best_g`, kiểm tra goal khi pop, hỗ trợ cả 3 `cost_mode`.
- `Source/algorithms/astar.py`: A* dùng `heapq` với $f = g + h$, tie-breaking theo `h` nhỏ hơn, hỗ trợ bật/tắt heuristic (`h` vs `h=0`).
- `tests/test_n2_algorithms.py` (7 tests) và `docs/n2_algorithms_summary.md`.

---

## 3. Những gì CẦN LÀM TIẾP

### Người 1 (Trần Đại Phát)
- *(Đã hoàn thành toàn bộ phần code & unit test)*
- Viết báo cáo phần Tổng quan, Mô hình hóa (`State`, `Action`, `Result`, `Goal`), Validator, Engine, BFS và chuẩn bị slide (~4 phút).

### Người 2 (Bành Phát Thịnh)
- Ghép & kiểm chứng chéo với BFS sau khi N1 xong `bfs.py`:
  - Đối chiếu `BFS ≡ UCS` khi `cost_mode = "uniform"`.
  - So sánh thực nghiệm `A*(h)` vs `A*(h=0)` vs `UCS` (`expanded`, `generated`, `runtime_ms`, `peak_memory_mb`).
  - Thử nghiệm & phân tích `UCS` với các `cost_mode` khác nhau (`uniform`, `distance`, `vehicle_length`).
  - Lưu kết quả/ghi chú đối chiếu vào `experiments/`.
- Lưu ý trong báo cáo/CLI trường hợp DFS dừng do `max_depth` (`error="Depth limit reached..."`) khác với kết luận vô nghiệm tuyệt đối.
- Viết báo cáo phần DFS, UCS, A*, pseudocode, chứng minh heuristic là admissible (lower bound), giải thích khi nào DFS không tối ưu, ghi tóm tắt cách sử dụng AI hỗ trợ và chuẩn bị slide (~6 phút).

### Người 3
- Hoàn thiện `main.py`: CLI chạy 4 thuật toán, xuất kết quả JSON đủ metric vào `outputs/`, tích hợp checker `verify_solution`.
- Chuẩn bị bộ dữ liệu test trong `tests/`:
  - Tối thiểu **12 cấu hình hợp lệ** (4 dễ, 4 trung bình, 4 khó).
  - Tối thiểu **2 test INVALID**.
  - Cố gắng thêm **2 test UNSOLVABLE** (chỉ gắn nhãn sau khi xác nhận bằng tìm kiếm đầy đủ như BFS).
- Chạy benchmark toàn bộ `test × thuật toán` trên cùng 1 máy & cùng giới hạn; xuất CSV/JSON và vẽ biểu đồ so sánh BFS/UCS/A* vào `experiments/`.
- Hoàn thiện `README.md` (schema JSON, lệnh chạy tái lập thí nghiệm từ đầu, benchmark, link video) và `requirements.txt`.
- Viết báo cáo phần bộ test, benchmark, biểu đồ, giới hạn, kết luận và chuẩn bị slide (~5 phút).

### Cả nhóm (Deadline: 13/12/2026)
- Ghép `Report.pdf` (10–15 trang không tính phụ lục), soát đủ nội dung bắt buộc, phân công đóng góp từng thành viên, khai báo sử dụng AI và tài liệu tham khảo.
- Làm Slide thuyết trình (15 phút) và chuẩn bị Demo (3–5 phút, chạy tối thiểu 3 test tăng dần độ khó có trace thuật toán rõ ràng).
- *(Tùy chọn +10% điểm cộng):* GUI trực quan, tương tác và phát lại bước tìm kiếm — chỉ thực hiện sau khi phần bắt buộc ổn định.
- Đóng gói `StudentID1_StudentID2_StudentID3.zip` và chạy kiểm tra sạch trên máy khác trước khi nộp.
