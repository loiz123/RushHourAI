# Tổng hợp những gì đã hoàn thành — RushHourAI (P01)

*Cập nhật ngày: 09/12/2026*

Tài liệu này tổng hợp toàn bộ mã nguồn, bộ kiểm thử và kết quả thực nghiệm đã hoàn thành tính đến hiện tại trong dự án **RushHourAI** (đồ án môn Nhập môn Trí tuệ nhân tạo — P01: Rush Hour Puzzle Solver).

---

## 1. Cấu trúc mã nguồn cốt lõi (`Source/`)

### 1.1. Mô hình hóa, Kiểm tra dữ liệu & Game Engine (Người 1 — Trần Đại Phát)
- `Source/vehicle.py`: Định nghĩa `VehicleSpec`, `BoardSpec` với thứ tự ID xe được chuẩn hóa.
- `Source/state.py`: Định nghĩa `State` bất biến (`positions`, `exited`) và `canonical_key()` phục vụ lưu vết và kiểm tra trùng lặp trạng thái.
- `Source/validator.py` & `Source/parser.py`: Hiện thực `validate_puzzle`, `parse_puzzle`, `load_puzzle` hỗ trợ bàn cờ `6x6` và `7x7`, kiểm tra schema và luật hợp lệ (ném `ValidationError` cho dữ liệu `INVALID`).
- `Source/engine.py`: Hiện thực `Action`, `is_goal`, `build_grid`, `actions` (tie-breaking cố định), `result`, và bộ kiểm chứng độc lập `verify_solution`.
- `Source/search_utils.py`: Hợp đồng dùng chung gồm `SearchLimits`, `SearchResult`, `action_cost` (hỗ trợ 3 chế độ `uniform`, `distance`, `vehicle_length`), `reconstruct_path`, và `ResourceTracker` (`TIMEOUT`, `OUT_OF_MEMORY`).

### 1.2. Các thuật toán tìm kiếm & Heuristic (`Source/algorithms/`)
- `Source/algorithms/bfs.py` *(Người 1)*: Breadth-First Search dùng `collections.deque`, `visited`, `reconstruct_path`, đếm `expanded`/`generated`, kiểm tra `TIMEOUT`/`OUT_OF_MEMORY`.
- `Source/algorithms/heuristic.py` *(Người 2 — Bành Phát Thịnh)*:
  - `blocking_cars_heuristic`: Trả `0` khi đạt goal (`exited == True`), ngược lại trả `1 + blocking` (số xe chắn trực tiếp phía trước xe mục tiêu trên hàng thoát) — là *admissible lower bound* cho cả 3 chế độ chi phí.
  - `zero_heuristic`: Trả `0` phục vụ chế độ đối chứng $A^*(h=0)$.
- `Source/algorithms/dfs.py` *(Người 2)*: DFS lặp dùng stack rõ ràng, chống chu trình bằng `best_depth`, giới hạn độ sâu `max_depth`, theo dõi `TIMEOUT`/`OUT_OF_MEMORY`, và gắn cờ `depth_limited` (`error="Depth limit reached without finding solution."`) để phân biệt với vô nghiệm tuyệt đối.
- `Source/algorithms/ucs.py` *(Người 2)*: Uniform Cost Search dùng `heapq` với khóa `(g_cost, tie_counter, state)`, cập nhật `best_g`, kiểm tra goal khi pop, hỗ trợ cả 3 `cost_mode`.
- `Source/algorithms/astar.py` *(Người 2)*: A\* Search dùng `heapq` với khóa `(f_cost, h_cost, tie_counter, g_cost, state)`, tie-breaking ưu tiên `h` nhỏ hơn, hỗ trợ bật/tắt heuristic (`use_heuristic`) và `heuristic_fn` tùy chỉnh.

---

## 2. Giao diện dòng lệnh CLI (`main.py`) — Người 3 (Trần Gia Bảo)
- `main.py`: Đã hoàn thiện CLI chạy 4 thuật toán (`BFS`, `DFS`, `UCS`, `ASTAR`) với các tham số `--input`, `--algo`, `--cost-mode`, `--no-heuristic`, `--output`, `--timeout`, `--mem-limit`, `--max-depth`.
- Tự động bắt `ValidationError` thành trạng thái `INVALID`, tích hợp bộ kiểm chứng `verify_solution` cho lời giải `SOLVED`, và xuất kết quả JSON vào thư mục `outputs/`.

---

## 3. Kiểm thử & Dữ liệu test (`tests/`)

### 3.1. Bộ Unit Tests (22/22 PASSED)
Chạy bằng lệnh `python -m unittest discover -s tests -v`:
- `tests/test_engine.py` (6 tests): Kiểm tra mô hình hóa, parser, validator, luật trượt & `EXIT`, `7x7`, tie-breaking.
- `tests/test_search_utils.py` (3 tests): Kiểm tra `action_cost`, `reconstruct_path`, `SearchResult.to_dict()`, `ResourceTracker`.
- `tests/test_bfs.py` (6 tests): Kiểm tra BFS và đối chiếu chéo 4 solver trên các edge cases.
- `tests/test_n2_algorithms.py` (7 tests): Kiểm tra heuristic, DFS, UCS, A\*, 3 `cost_mode`, `UNSOLVABLE`, `TIMEOUT`, `max_depth`, `initial_goal`.

### 3.2. Bộ dữ liệu test JSON hiện có
- `tests/sample_spec.json`
- `tests/easy_01.json` – `tests/easy_04.json` kèm `tests/expected_easy.json`

---

## 4. Thực nghiệm & Kiểm chứng tối ưu (`experiments/`)
- `experiments/run_experiments.py`: Script tự động duyệt toàn bộ file test hợp lệ trong `tests/`, chạy 5 cấu hình (`BFS`, `DFS`, `UCS`, `ASTAR_H`, `ASTAR_H0`) trên cả 3 chế độ chi phí (`uniform`, `distance`, `vehicle_length`), xác minh lời giải qua `verify_solution` và xuất báo cáo.
- `experiments/results.csv`: Bảng số liệu gồm **75 lượt chạy** (`5 tests × 5 cấu hình × 3 cost_mode`), **`0` lỗi `INVALID_SOLUTION`**.
- `experiments/n2_verification_notes.md`: Kết quả đối chiếu tự động cho thấy:
  - `BFS ≡ UCS` (`uniform`) khớp hoàn toàn về `path_length` và `total_cost` trên cả 5 test.
  - `A*(h)` giữ nguyên `total_cost` tối ưu như `UCS` và `A*(h=0)` nhưng giảm đáng kể số node mở rộng (`expanded`).
  - `DFS` cho thấy rõ tính không tối ưu về độ dài/chi phí trên `easy_02.json` – `easy_04.json` và `sample_spec.json`.

---

## 5. Các hạng mục còn lại đến Deadline (13/12/2026)
1. Bổ sung bộ test `medium`, `hard`, `INVALID`, `UNSOLVABLE` vào `tests/` và chạy lại `python experiments/run_experiments.py`.
2. Vẽ biểu đồ so sánh từ `experiments/results.csv` và cập nhật `requirements.txt`, `README.md`.
3. Hoàn thiện báo cáo `Report.pdf` (10–15 trang), Slide thuyết trình (15 phút), chuẩn bị Demo và đóng gói `.zip`.
