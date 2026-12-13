# P01 — Rush Hour Puzzle Solver

Đồ án môn **Nhập môn Trí tuệ nhân tạo**: mô hình hóa trò chơi **Rush Hour** thành bài toán tìm kiếm không gian trạng thái và tự hiện thực, so sánh 4 chiến lược tìm kiếm **BFS**, **DFS**, **UCS** và **A\***.

---

## 1. Giới thiệu nhóm thực hiện

- **Thời gian thực hiện:** 02/12/2026 – 13/12/2026
- **Repository:** https://github.com/loiz123/RushHourAI
- **Ngôn ngữ:** Python 3.10+ (thư viện chuẩn cho toàn bộ solver/CLI/test; `pillow` tùy chọn để vẽ lại biểu đồ PNG)

| Vai trò | Thành viên | Phụ trách chính |
| :--- | :--- | :--- |
| **Người 1 (N1)** | Trần Đại Phát | Mô hình hóa (`vehicle.py`, `state.py`), đọc/kiểm tra dữ liệu (`parser.py`, `validator.py`), Game Engine (`engine.py`), thuật toán `bfs.py` |
| **Người 2 (N2)** | Bành Phát Thịnh | Thuật toán `dfs.py`, `ucs.py`, `astar.py`, hàm đánh giá `heuristic.py` và chứng minh tính admissible |
| **Người 3 (N3)** | Trần Gia Bảo | CLI `main.py`, bộ test (`tests/`), tích hợp `verify_solution`, benchmark & biểu đồ (`experiments/`), `outputs/` |

---

## 2. Đặc tả bài toán (P01)

- Bảng lưới kích thước $N \times N$ ($N = 6$ hoặc $N = 7$), tọa độ đánh số từ `0`.
- Mỗi xe dài `2` hoặc `3` ô, nằm ngang (`"H"`) hoặc dọc (`"V"`), chỉ trượt theo trục cố định qua các ô trống liên tiếp, không xoay và không chồng lấp.
- Xe mục tiêu (mặc định `"X"`) nằm ngang trên hàng thoát (`exit.row`) có cổng thoát ở mép phải (`exit.edge = "right"`).
- Trạng thái thắng (`Goal`): xe mục tiêu thực hiện hành động `EXIT` ra khỏi bảng qua cổng thoát.

---

## 3. Cấu trúc dự án

```text
RushHourAI/
├── Source/
│   ├── vehicle.py                     # VehicleSpec, BoardSpec (chuẩn hóa thứ tự ID)
│   ├── state.py                       # State bất biến & canonical_key()
│   ├── validator.py                   # Kiểm tra schema & luật hợp lệ (INVALID)
│   ├── parser.py                      # Đọc & parse JSON thành (BoardSpec, State)
│   ├── engine.py                      # actions(), result(), is_goal(), verify_solution()
│   ├── search_utils.py                # SearchLimits, SearchResult, action_cost(), ResourceTracker
│   └── algorithms/
│       ├── bfs.py                     # Breadth-First Search (N1)
│       ├── dfs.py                     # Depth-First Search chống chu trình & giới hạn độ sâu (N2)
│       ├── ucs.py                     # Uniform Cost Search với heapq & đa chế độ cost (N2)
│       ├── astar.py                   # A* Search hỗ trợ h(s) và h=0 (N2)
│       └── heuristic.py               # blocking_cars_heuristic & zero_heuristic (N2)
├── tests/
│   ├── sample_spec.json               # Cấu hình mẫu từ đề P01
│   ├── easy_01..04.json               # 4 test dễ (kèm expected_easy.json)
│   ├── medium_01..04.json             # 4 test trung bình
│   ├── hard_01..04.json               # 4 test khó
│   ├── unsolvable_01..02.json         # 2 test vô nghiệm (đã xác nhận bằng BFS)
│   ├── invalid_01..02.json            # 2 test sai luật/schema (INVALID)
│   ├── run_all_tests.py               # Chạy kiểm chứng toàn bộ 17 test case
│   ├── test_engine.py                 # Unit test engine, parser, validator (6 tests)
│   ├── test_search_utils.py           # Unit test search_utils (3 tests)
│   ├── test_bfs.py                    # Unit test BFS & đối chiếu 4 solver (6 tests)
│   └── test_n2_algorithms.py          # Unit test DFS, UCS, A*, Heuristic (7 tests)
├── experiments/
│   ├── run_experiments.py             # Chạy benchmark tự động 5 cấu hình x 3 cost_mode
│   ├── results.csv                    # Bảng số liệu 225 lượt chạy (15 test hợp lệ x 15 cấu hình)
│   ├── n2_verification_notes.md       # Bảng đối chiếu tối ưu BFS/UCS/A*/DFS
│   ├── plot_charts.py                 # Script vẽ 4 biểu đồ PNG từ results.csv
│   └── chart_*.png                    # 4 biểu đồ so sánh phục vụ báo cáo & slide
├── outputs/                           # Các file JSON kết quả mẫu xuất từ main.py
├── gui/                               # Giao diện web tương tác (Game-Anything neon-instrument)
├── gui.py                             # Khởi chạy server cục bộ mở GUI tương tác trên trình duyệt
├── main.py                            # CLI chạy thuật toán & xác minh lời giải
└── requirements.txt                   # Thư viện phụ thuộc
```

---

## 4. Schema Input JSON

```json
{
  "size": 6,
  "target": "X",
  "exit": {"edge": "right", "row": 2},
  "vehicles": [
    {"id": "X", "orientation": "H", "row": 2, "col": 0, "length": 2},
    {"id": "B", "orientation": "V", "row": 1, "col": 2, "length": 2}
  ]
}
```

- `size`: số nguyên `6` hoặc `7`.
- `target`: ID xe mục tiêu (bắt buộc hướng `"H"` và nằm cùng hàng với `exit.row`).
- `exit`: `{"edge": "right", "row": <0..size-1>}`.
- `vehicles`: danh sách xe gồm `id`, `orientation` (`"H"`/`"V"`), `row`, `col`, `length` (`2`/`3`), không trùng ID, không vượt biên và không chồng lấp.

---

## 5. Hướng dẫn cài đặt & chạy chương trình

Toàn bộ solver, CLI, unit test và script thực nghiệm chỉ dùng **thư viện chuẩn Python 3.10+**. Nếu muốn vẽ lại biểu đồ PNG:

```bash
pip install -r requirements.txt
```

### 5.1. Chạy giải từng bài qua CLI (`main.py`)

```bash
# Giải bằng BFS (mặc định cost_mode = uniform, tự động lưu JSON vào outputs/)
python main.py --input tests/easy_01.json --algo BFS

# Giải bằng A* với blocking_cars_heuristic
python main.py --input tests/medium_04.json --algo ASTAR

# Giải bằng A* tắt heuristic (h = 0) để đối chứng với UCS
python main.py --input tests/medium_04.json --algo ASTAR --no-heuristic

# Giải bằng UCS với chế độ chi phí theo khoảng cách trượt
python main.py --input tests/hard_02.json --algo UCS --cost-mode distance

# Giải bằng DFS tùy chỉnh giới hạn độ sâu và thời gian
python main.py --input tests/easy_02.json --algo DFS --max-depth 80 --timeout 30
```

Các tham số hỗ trợ: `--input/-i`, `--algo/-a` (`BFS|DFS|UCS|ASTAR`), `--cost-mode/-c` (`uniform|distance|vehicle_length`), `--no-heuristic`, `--output/-o`, `--timeout/-t`, `--mem-limit/-m`, `--max-depth/-d`.

### 5.2. Chạy kiểm thử

```bash
# Bộ unit test (22/22 PASSED)
python -m unittest discover -s tests -v

# Bộ kiểm thử tích hợp 17 test case (sample_spec, easy, medium, hard, unsolvable, invalid)
python tests/run_all_tests.py
```

### 5.3. Tái lập thực nghiệm & biểu đồ

```bash
# Chạy lại toàn bộ 225 lượt benchmark và cập nhật experiments/results.csv + n2_verification_notes.md
python experiments/run_experiments.py

# Vẽ lại 4 biểu đồ PNG vào experiments/
python experiments/plot_charts.py
```

### 5.4. Chạy giao diện đồ họa tương tác (`gui.py` — điểm cộng tùy chọn)

```bash
python gui.py
# Tùy chọn đổi cổng: python gui.py --port 8080
```

Trình duyệt sẽ mở giao diện tương tác (mặc định tiếng Việt, thêm `?lang=en` cho tiếng Anh), kết nối trực tiếp với bộ giải Python `Source/` qua API cục bộ:
- **Import JSON & chọn 17 bộ test có sẵn** (hỗ trợ cả bàn cờ `6×6` và `7×7`, tự kiểm tra đầu vào bằng `Source/validator.py` và hiển thị rõ lỗi `INVALID`).
- **Tương tác trực tiếp & theo dõi `g(n)`, `h(n)`, `f(n)`:** kéo/trượt xe (hoặc phím mũi tên), chọn cả 3 chế độ chi phí (`uniform`, `distance`, `vehicle_length`), tô sáng xe chắn trực tiếp.
- **Chạy đối chiếu 5 cấu hình thuật toán thật (`BFS`, `DFS`, `UCS`, `A*(h)`, `A*(h=0)`):** hiển thị đủ 7 chỉ số (`status`, `steps`, `cost`, `expanded`, `generated`, `runtime_ms`, `peak_memory_mb`) kèm trạng thái xác minh `verify_solution` và **phát lại từng bước lời giải** trên bàn cờ.
- Chỉ dùng thư viện chuẩn Python, không cần cài Node/npm.

---

## 6. Tóm tắt kết quả thực nghiệm

Chạy trên **17 file test** (15 hợp lệ + 2 `INVALID`) × 5 cấu hình (`BFS`, `DFS`, `UCS`, `ASTAR_H`, `ASTAR_H0`) × 3 `cost_mode`:

- **Tổng lượt chạy:** **225/225** (`195 SOLVED`, `30 UNSOLVABLE`), **`0` lỗi `INVALID_SOLUTION`**, **`0` `TIMEOUT` / `OUT_OF_MEMORY`**.
- **`BFS ≡ UCS` (`uniform`):** Khớp 100% về `status`, `path_length` và `total_cost` trên cả 15 test hợp lệ.
- **`A*(h)` vs `UCS` / `A*(h=0)`:** Luôn giữ nguyên chi phí tối ưu trên cả 3 `cost_mode` và cắt giảm số node mở rộng (`expanded`) dao động từ `0%` (`easy_01.json`: 5 vs 5) đến `98.7%` (`hard_04.json`: 3,610 xuống 46 node) ở chế độ `uniform` (trên các bài nhiều xe chắn gián tiếp như `hard_02.json` giảm `10.0%` và `hard_03.json` giảm `35.7%`).
- **`UCS` theo 3 chế độ chi phí:** Trên `hard_02.json` (`uniform`: 20 bước / cost 20 vs `distance`: 21 bước / cost 35) và `hard_03.json` (`uniform`: 11 bước / cost 11 vs `distance`: 12 bước / cost 20) thể hiện rõ sự khác biệt giữa tối ưu số bước và tối ưu tổng quãng đường trượt.
- **`DFS`:** Giải được cả 13 bài có nghiệm nhưng lời giải không tối ưu (nhiều bài `medium`/`hard` lên tới 80 bước do chạm `max_depth`).

Chi tiết xem tại [experiments/results.csv](experiments/results.csv), [experiments/n2_verification_notes.md](experiments/n2_verification_notes.md) và các biểu đồ:
- `experiments/chart_expanded_uniform.png`
- `experiments/chart_runtime_uniform.png`
- `experiments/chart_total_cost_uniform.png`
- `experiments/chart_cost_modes_ucs.png`

---

## 7. Video Demo

- **Link video demo:** https://drive.google.com/drive/folders/1YTZUSIBOtPr2woxeNZT97Ycu6v4VMifu?usp=sharing
