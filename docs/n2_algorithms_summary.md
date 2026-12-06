# Tổng kết phần việc Người 2 (Bành Phát Thịnh) — RushHourAI

## 1. Phạm vi thực hiện
Hoàn thiện module thuật toán tìm kiếm và heuristic của **Người 2 (N2)** trong `Source/algorithms/` theo đúng hợp đồng API chung (`Source/search_utils.py`, `Source/engine.py`) cùng bộ unit test kiểm chứng riêng.

## 2. Các file đã tạo / cập nhật

### `Source/algorithms/heuristic.py`
- `blocking_cars_heuristic(board, state)`:
  - Trả về `0` khi `is_goal(state)` (`state.exited == True`).
  - Khi chưa `EXIT`, trả về `1 + blocking`, trong đó `blocking` là số xe chắn trực tiếp phía trước xe mục tiêu (`board.target`) trên hàng thoát (`board.exit_row`).
  - Là **lower bound hợp lệ (admissible)** cho cả 3 chế độ chi phí (`uniform`, `distance`, `vehicle_length`), vì mỗi xe chắn cần ít nhất 1 bước trượt (chi phí $\ge 1$) và xe mục tiêu cần thêm 1 bước `EXIT` (chi phí $= 1$).
- `zero_heuristic(board, state)`:
  - Luôn trả về `0`, dùng cho chế độ đối chứng $h = 0$ của thuật toán A*.

### `Source/algorithms/dfs.py`
- `solve(board, initial, cost_mode="uniform", limits=None) -> SearchResult`:
  - Cài đặt DFS lặp sử dụng stack rõ ràng, theo dõi `best_depth` để chống chu trình và giới hạn độ sâu theo `limits.max_depth`.
  - Duyệt ngược danh sách `actions(board, state)` khi đẩy vào stack để giữ thứ tự mở rộng nhất quán với tie-breaking của engine.
  - Kiểm tra giới hạn `TIMEOUT` / `OUT_OF_MEMORY` qua `ResourceTracker`; trả về `UNSOLVABLE` khi hết không gian tìm kiếm trong giới hạn độ sâu.

### `Source/algorithms/ucs.py`
- `solve(board, initial, cost_mode="uniform", limits=None) -> SearchResult`:
  - Cài đặt Uniform Cost Search bằng `heapq` với khóa `(g_cost, tie_counter, state)` và bảng `best_g`.
  - Kiểm tra điều kiện goal khi pop khỏi hàng đợi ưu tiên để đảm bảo chi phí tối ưu cho mọi chế độ chi phí dương (`uniform`, `distance`, `vehicle_length`) từ `action_cost`.

### `Source/algorithms/astar.py`
- `solve(board, initial, cost_mode="uniform", limits=None, heuristic_fn=None, use_heuristic=True) -> SearchResult`:
  - Cài đặt A* bằng `heapq` với khóa `(f_cost, h_cost, tie_counter, g_cost, state)`, ưu tiên `h` nhỏ hơn khi `f` bằng nhau.
  - Hỗ trợ bật/tắt heuristic qua `use_heuristic` (`blocking_cars_heuristic` vs `zero_heuristic`) hoặc truyền `heuristic_fn` tùy chỉnh.
  - Kiểm tra goal khi pop khỏi heap và cập nhật `best_g` tương tự UCS.

### `tests/test_n2_algorithms.py`
Bộ unit test kiểm chứng riêng cho phần N2 gồm 7 test cases:
- `test_heuristic_values_and_goal`: kiểm tra giá trị `blocking_cars_heuristic`, `zero_heuristic`, trạng thái goal và xe nằm phía sau xe mục tiêu.
- `test_all_solvers_on_sample_spec`: kiểm tra `dfs`, `ucs`, `astar` (`use_heuristic=True/False`) trên `tests/sample_spec.json` và xác nhận lời giải hợp lệ qua `verify_solution`.
- `test_medium_puzzle_optimality_and_expansion`: đối chiếu tính tối ưu giữa `ucs`, `astar(h)`, `astar(h=0)`, tính không tối ưu của `dfs`, và số node mở rộng (`expanded`) của `astar(h)` $\le$ `astar(h=0)` / `ucs`.
- `test_cost_modes_in_ucs_and_astar`: kiểm tra 3 chế độ `uniform`, `distance`, `vehicle_length`.
- `test_unsolvable_puzzle`: kiểm tra puzzle không có lời giải trả về `UNSOLVABLE`.
- `test_limits_timeout_and_dfs_max_depth`: kiểm tra giới hạn `TIMEOUT` và `max_depth`.
- `test_initial_goal_state`: kiểm tra trạng thái ban đầu đã `exited=True`.

## 3. Kết quả kiểm thử
Chạy lệnh `python -m unittest discover -s tests -v` tại `D:\IntroAI\RushHourAI`:
- Tổng số test: **16/16 PASSED** (`test_engine.py`: 6, `test_search_utils.py`: 3, `test_n2_algorithms.py`: 7).
