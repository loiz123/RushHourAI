import {
  LEVELS,
  parsePuzzle,
  actions,
  result,
  isGoal,
  actionCost,
  blockingCars,
  runSolver,
} from "./rules.js";

const COPY = {
  vi: {
    readyTitle: "Rush Hour AI — Đấu trường Tìm kiếm & Heuristic",
    readySub: "Học trọn bộ đồ án P01 (BFS, DFS, UCS, A*, 3 chế độ chi phí & blocking_cars_heuristic) qua 6 màn thật từ RushHourAI/tests/.",
    readyRules: [
      "<strong>Pha 1 · Tự trượt xe & soi g / h / f:</strong> Kéo xe (hoặc chọn xe + phím mũi tên / bấm ô sáng). Các xe chắn trước X sẽ phát sáng cam để minh họa <code>h(s) = 1 + blocking</code>.",
      "<strong>Pha 2 · Điều phối Solver:</strong> Sau khi giải bàn (hoặc phát hiện <code>UNSOLVABLE</code>), chọn đúng thuật toán (BFS / DFS / UCS / A*) đạt tối ưu trong ngân sách node <code>expanded</code>.",
      "<strong>Mục tiêu:</strong> Chinh phục cả 6 màn — cảm nhận tận tay vì sao DFS đi vòng, BFS thua UCS khi chi phí không đều, và A* cắt giảm hàng nghìn node nhờ heuristic admissible.",
    ],
    startBtn: "Bắt đầu chiến dịch →",
    pauseTitle: "Tạm dừng",
    pauseNote: "Tiến độ chiến dịch của bạn vẫn được giữ nguyên.",
    resumeBtn: "Tiếp tục",
    restartLevelBtn: "Chơi lại màn này",
    pauseBtn: "Tạm dừng",
    langBtn: "EN",
    scoreLabel: "Điểm",
    phase1: "Pha 1 · Trượt xe & Quan sát",
    phase2: "Pha 2 · Điều phối Thuật toán",
    undo: "Hoàn tác",
    reset: "Đặt lại",
    hint: "Gợi ý A* (1 bước)",
    declareUnsolvable: "Báo bế tắc (UNSOLVABLE)",
    skipToPhase2: "Sang Pha 2 →",
    telemetryHeading: "Chỉ số trạng thái hiện tại",
    moves: (n) => `${n} bước`,
    subG: (cm, opt) => (opt ? `Tối ưu: ${opt} (${cm})` : `Chế độ: ${cm}`),
    subH: (ids) => (ids.length ? `Chắn X: ${ids.join(", ")}` : "Đường tới EXIT trống!"),
    subF: "Cận dưới tổng chi phí",
    hExplain: (h, ids, exited, exitRow = 2) =>
      exited
        ? "Goal đạt được (exited = true) → h(s) = 0."
        : `blocking_cars_heuristic: 1 (bước EXIT) + ${ids.length} (xe chắn trên hàng ${exitRow}) = ${h}. Luôn ≤ chi phí thật (admissible)!`,
    budget: (n, reqOpt, expUns) =>
      expUns ? `Mục tiêu: chứng minh UNSOLVABLE (≤ ${n} node)` : `${reqOpt ? "Tối ưu + " : ""}Ngân sách ≤ ${n} expanded`,
    phase1LockMsg: "Hoàn thành Pha 1 (hoặc bấm 'Sang Pha 2') để mở khóa bảng điều phối Solver.",
    dragTip: "Kéo xe hoặc bấm vào xe rồi chọn ô đích / dùng phím mũi tên.",
    exitReady: "Xe X đã chạm mép phải! Bấm nút EXIT đỏ bên phải (hoặc nhấn Enter).",
    solvedOptimal: (c) => `Xuất sắc! Bạn giải đúng chi phí tối ưu (cost = ${c}). Mở khóa Pha 2!`,
    solvedSuboptimal: (c, opt) => `Đã thoát (cost = ${c}, tối ưu là ${opt}). Bạn có thể thử lại hoặc sang Pha 2 ngay!`,
    unsolvableRight: "Chính xác! X và A nằm cùng hàng ngang — không bao giờ vượt qua được. Mở khóa Pha 2 để chứng minh!",
    unsolvableWrong: "Bàn này VẪN GIẢI ĐƯỢC! Hãy thử trượt xe khác hoặc dùng Gợi ý A*.",
    hintPrefix: "Gợi ý A*: ",
    noHintUnsolvable: "A* xác nhận bàn này KHÔNG CÓ LỜI GIẢI (UNSOLVABLE)!",
    verdictPass: (algo, res) =>
      `ĐẠT YÊU CẦU! ${algo} trả về ${res.status} · cost = ${res.totalCost} · expanded = ${res.expanded}.`,
    verdictFailOpt: (algo, res, opt) =>
      `CHƯA ĐẠT: ${algo} có cost = ${res.totalCost} (không tối ưu, cần ${opt}). Hãy thử thuật toán khác!`,
    verdictFailBudget: (algo, res, maxE) =>
      `VƯỢT NGÂN SÁCH: ${algo} mở tới ${res.status === "LIMIT" ? `>${res.expanded}` : res.expanded} node (giới hạn ≤ ${maxE}). Hãy thử thuật toán thông minh hơn!`,
    thAlgo: "Thuật toán",
    thStatus: "Trạng thái",
    thSteps: "Bước",
    thCost: "Chi phí",
    thExpanded: "Expanded",
    replayBtn: "Xem Solver chạy lại",
    replaying: "Đang phát lại...",
    nextLevel: "Màn tiếp theo →",
    finishCampaign: "Tổng kết chiến dịch →",
    endBadge: "HOÀN THÀNH 6/6 MÀN",
    endTitle: "Bạn đã làm chủ Rush Hour AI!",
    endSummary: (score) => `Tổng điểm chiến dịch: ${score}. Bạn đã thực hành đủ 4 chiến lược tìm kiếm, 3 mô hình chi phí và heuristic admissible của đồ án P01.`,
    playAgain: "Chơi lại từ Màn 1",
    algos: {
      BFS: { label: "BFS", desc: "Duyệt theo tầng (FIFO) — tối ưu số bước khi uniform." },
      DFS: { label: "DFS", desc: "Duyệt sâu (Stack, max_depth=80) — nhanh nhưng không tối ưu." },
      UCS: { label: "UCS", desc: "Ưu tiên g(n) nhỏ nhất (MinHeap) — tối ưu mọi chi phí dương." },
      ASTAR_H: { label: "A* (h=blocking)", desc: "Ưu tiên f(n) = g + (1 + blocking) — tối ưu & ít expanded nhất." },
      ASTAR_H0: { label: "A* (h=0)", desc: "Đối chứng không heuristic — tương đương UCS." },
    },
  },
  en: {
    readyTitle: "Rush Hour AI — Search & Heuristic Lab",
    readySub: "Master P01 (BFS, DFS, UCS, A*, 3 cost modes & blocking_cars_heuristic) across 6 real puzzles from RushHourAI/tests/.",
    readyRules: [
      "<strong>Phase 1 · Slide & Inspect g / h / f:</strong> Drag vehicles (or click + Arrow/WASD keys). Cars blocking X glow amber to show <code>h(s) = 1 + blocking</code> live.",
      "<strong>Phase 2 · Dispatch Solver:</strong> After solving (or declaring <code>UNSOLVABLE</code>), pick the right algorithm (BFS / DFS / UCS / A*) that meets optimality within the <code>expanded</code> budget.",
      "<strong>Goal:</strong> Clear all 6 levels — experience firsthand why DFS detours, why BFS loses to UCS on weighted costs, and how A* slashes thousands of expansions.",
    ],
    startBtn: "Start Campaign →",
    pauseTitle: "Paused",
    pauseNote: "Your campaign progress is preserved.",
    resumeBtn: "Resume",
    restartLevelBtn: "Restart Level",
    pauseBtn: "Pause",
    langBtn: "VI",
    scoreLabel: "Score",
    phase1: "Phase 1 · Slide & Inspect",
    phase2: "Phase 2 · Solver Dispatch",
    undo: "Undo",
    reset: "Reset",
    hint: "A* Hint (1 step)",
    declareUnsolvable: "Declare UNSOLVABLE",
    skipToPhase2: "Jump to Phase 2 →",
    telemetryHeading: "Live State Telemetry",
    moves: (n) => `${n} moves`,
    subG: (cm, opt) => (opt ? `Optimal: ${opt} (${cm})` : `Mode: ${cm}`),
    subH: (ids) => (ids.length ? `Blocking X: ${ids.join(", ")}` : "Clear path to EXIT!"),
    subF: "Admissible lower bound",
    hExplain: (h, ids, exited, exitRow = 2) =>
      exited
        ? "Goal reached (exited = true) → h(s) = 0."
        : `blocking_cars_heuristic: 1 (EXIT) + ${ids.length} (blocking cars on row ${exitRow}) = ${h}. Always ≤ true cost (admissible)!`,
    budget: (n, reqOpt, expUns) =>
      expUns ? `Goal: prove UNSOLVABLE (≤ ${n} nodes)` : `${reqOpt ? "Optimal + " : ""}Budget ≤ ${n} expanded`,
    phase1LockMsg: "Clear Phase 1 (or click 'Jump to Phase 2') to unlock Solver Dispatch.",
    dragTip: "Drag a vehicle, or click it then pick a highlighted cell / use Arrow keys.",
    exitReady: "Target X reached the right edge! Click the glowing EXIT gate (or press Enter).",
    solvedOptimal: (c) => `Optimal solve (cost = ${c})! Phase 2 unlocked.`,
    solvedSuboptimal: (c, opt) => `Solved (cost = ${c}, optimal is ${opt}). Retry or move to Phase 2!`,
    unsolvableRight: "Spot on! X and A share row 2 horizontally — impossible to pass. Phase 2 unlocked!",
    unsolvableWrong: "This board IS solvable! Try another move or use A* Hint.",
    hintPrefix: "A* Hint: ",
    noHintUnsolvable: "A* confirms this board is UNSOLVABLE!",
    verdictPass: (algo, res) =>
      `PASSED! ${algo} returned ${res.status} · cost = ${res.totalCost} · expanded = ${res.expanded}.`,
    verdictFailOpt: (algo, res, opt) =>
      `NOT OPTIMAL: ${algo} got cost = ${res.totalCost} (optimal is ${opt}). Try another solver!`,
    verdictFailBudget: (algo, res, maxE) =>
      `OVER BUDGET: ${algo} expanded ${res.status === "LIMIT" ? `>${res.expanded}` : res.expanded} nodes (limit ≤ ${maxE}). Try a smarter search!`,
    thAlgo: "Algorithm",
    thStatus: "Status",
    thSteps: "Steps",
    thCost: "Cost",
    thExpanded: "Expanded",
    replayBtn: "Replay Solver Path",
    replaying: "Replaying...",
    nextLevel: "Next Level →",
    finishCampaign: "Campaign Summary →",
    endBadge: "6/6 LEVELS CLEARED",
    endTitle: "Rush Hour AI Mastered!",
    endSummary: (score) => `Total campaign score: ${score}. You practiced all 4 search strategies, 3 cost models, and the admissible heuristic from P01.`,
    playAgain: "Play Again from Level 1",
    algos: {
      BFS: { label: "BFS", desc: "Breadth-first (FIFO) — optimal steps under uniform cost." },
      DFS: { label: "DFS", desc: "Depth-first (Stack, max_depth=80) — fast but non-optimal." },
      UCS: { label: "UCS", desc: "Lowest g(n) first (MinHeap) — optimal for all positive costs." },
      ASTAR_H: { label: "A* (h=blocking)", desc: "Lowest f = g + (1 + blocking) — optimal & minimal nodes." },
      ASTAR_H0: { label: "A* (h=0)", desc: "Zero-heuristic baseline — equivalent to UCS." },
    },
  },
};

const VEHICLE_PALETTE = [
  "#66d9ef",
  "#a6e22e",
  "#c792ea",
  "#82aaff",
  "#89ddff",
  "#f78c6c",
  "#c3e88d",
  "#ffcb6b",
  "#b2ccd6",
  "#80cbc4",
  "#f07178",
];

function colorForVehicle(id, idx) {
  if (id === "X") return null;
  return VEHICLE_PALETTE[idx % VEHICLE_PALETTE.length];
}

// App State
const params = new URLSearchParams(window.location.search);
let lang = params.get("lang") === "en" ? "en" : "vi";
let levelIdx = 0;
let customLevel = null;
let board = null;
let initialState = null;
let state = null;
let history = []; // [{ state, g, steps }]
let gCost = 0;
let stepCount = 0;
let selectedId = null;
let phase1Cleared = false;
let dispatchResults = null;
let pickedAlgo = null;
let dispatchPassed = false;
let completedLevels = new Set();
let score = 0;
let scoredEvents = new Set();
let replayTimer = null;

function currentLevel() {
  return customLevel || LEVELS[levelIdx];
}

// DOM refs
const $ = (id) => document.getElementById(id);

function t() {
  return COPY[lang];
}

function getCellMetrics() {
  const rootStyle = getComputedStyle(document.documentElement);
  const cell = parseFloat(rootStyle.getPropertyValue("--cell")) || 66;
  const gap = parseFloat(rootStyle.getPropertyValue("--gap")) || 4;
  return { cell, gap, stride: cell + gap };
}

function setFeedback(msg, tone = "") {
  const bar = $("feedback-bar");
  bar.textContent = msg;
  bar.className = "feedback-bar" + (tone ? " " + tone : "");
}

function stopReplay() {
  if (replayTimer) {
    clearInterval(replayTimer);
    replayTimer = null;
  }
}

function loadLevel(idx) {
  stopReplay();
  customLevel = null;
  levelIdx = idx;
  const lvl = currentLevel();
  const parsed = parsePuzzle(lvl.spec);
  board = parsed.board;
  initialState = parsed.initial;
  state = parsed.initial;
  history = [];
  gCost = 0;
  stepCount = 0;
  selectedId = board.target;
  phase1Cleared = false;
  dispatchResults = null;
  pickedAlgo = null;
  dispatchPassed = false;

  if ($("test-picker")) $("test-picker").value = "";
  renderStaticGrid();
  setFeedback(t().dragTip);
  renderAll();
}

async function loadCustomSpec(name, spec, costMode) {
  stopReplay();
  const mode = costMode || ($("cost-mode-select") ? $("cost-mode-select").value : "uniform");
  try {
    const resp = await fetch("/api/validate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ spec }),
    });
    const data = await resp.json();
    if (!data.valid) {
      $("ready-screen").hidden = true;
      setFeedback(`INVALID (${name}): ${data.error}`, "warn");
      return;
    }
  } catch (_) {
    // Fallback basic check if running without gui.py backend
    if (!spec || ![6, 7].includes(spec.size) || !Array.isArray(spec.vehicles)) {
      setFeedback(`INVALID (${name}): Invalid puzzle JSON schema.`, "warn");
      return;
    }
  }

  customLevel = {
    id: "CUSTOM",
    isCustom: true,
    sourceFile: name,
    costMode: mode,
    optimalCost: null,
    unsolvable: false,
    spec,
    dispatch: {
      allowedAlgos: ["BFS", "DFS", "UCS", "ASTAR_H", "ASTAR_H0"],
      requireOptimal: true,
      maxExpanded: 50000,
      expectUnsolvable: false,
    },
    copy: {
      vi: {
        name: `JSON: ${name}`,
        brief: `Bàn cờ ${spec.size}×${spec.size} (${spec.vehicles.length} xe, hàng thoát ${spec.exit.row}). Trượt xe trực tiếp hoặc chọn thuật toán bên phải để chạy bộ giải Python thật và phát lại lời giải.`,
        dispatchPrompt: `Chọn thuật toán để chạy bộ giải Python (Source/algorithms) ở chế độ ${mode} kèm kiểm chứng verify_solution:`,
        takeaway: `Kết quả chạy trực tiếp bằng bộ giải Python Source/ trên ${name} (chế độ ${mode}).`,
      },
      en: {
        name: `JSON: ${name}`,
        brief: `${spec.size}×${spec.size} board (${spec.vehicles.length} vehicles, exit row ${spec.exit.row}). Slide manually or run the real Python solvers on the right and replay.`,
        dispatchPrompt: `Pick an algorithm to run real Python Source/algorithms under ${mode} cost with verify_solution:`,
        takeaway: `Solved directly by Python Source/ backend on ${name} (${mode} cost).`,
      },
    },
  };

  const parsed = parsePuzzle(spec);
  board = parsed.board;
  initialState = parsed.initial;
  state = parsed.initial;
  history = [];
  gCost = 0;
  stepCount = 0;
  selectedId = board.target;
  phase1Cleared = true;
  dispatchResults = null;
  pickedAlgo = null;
  dispatchPassed = false;
  $("ready-screen").hidden = true;

  renderStaticGrid();
  setFeedback(`Loaded ${name} (${board.size}×${board.size}, ${board.vehicles.length} vehicles) — VALID.`, "ok");
  renderAll();
}

function renderStaticGrid() {
  const size = board.size;
  document.documentElement.style.setProperty("--grid-size", String(size));
  document.documentElement.style.setProperty("--cell", size >= 7 ? "56px" : "66px");
  const top = $("grid-coords-top");
  const left = $("grid-coords-left");
  const cells = $("board-cells");
  top.innerHTML = "";
  left.innerHTML = "";
  cells.innerHTML = "";

  for (let i = 0; i < size; i++) {
    const ct = document.createElement("span");
    ct.textContent = i;
    top.appendChild(ct);
    const cl = document.createElement("span");
    cl.textContent = i;
    left.appendChild(cl);
  }
  for (let r = 0; r < size; r++) {
    for (let c = 0; c < size; c++) {
      const div = document.createElement("div");
      div.className = "cell" + (r === board.exitRow ? " exit-row" : "");
      cells.appendChild(div);
    }
  }
  const { stride } = getCellMetrics();
  $("exit-btn").style.top = `${6 + board.exitRow * stride}px`;
}

function applyAction(act) {
  stopReplay();
  const lvl = currentLevel();
  history.push({ state, g: gCost, steps: stepCount });
  state = result(board, state, act);
  gCost += actionCost(board, act, lvl.costMode);
  stepCount += 1;

  if (isGoal(state)) {
    phase1Cleared = true;
    if (lvl.optimalCost === null || gCost === lvl.optimalCost) {
      if (!lvl.isCustom) awardOnce(`${lvl.id}:p1-opt`, 100);
      setFeedback(t().solvedOptimal(gCost), "ok");
    } else {
      if (!lvl.isCustom) awardOnce(`${lvl.id}:p1-clear`, 60);
      setFeedback(t().solvedSuboptimal(gCost, lvl.optimalCost), "ok");
    }
  } else {
    const legal = actions(board, state);
    const canExit = legal.some((a) => a.kind === "EXIT");
    if (canExit) {
      setFeedback(t().exitReady, "ok");
    } else {
      setFeedback(`${act.vehicleId}: ${act.kind} → (${act.toRow}, ${act.toCol}) (+${actionCost(board, act, lvl.costMode)})`);
    }
  }
  renderAll();
}

function awardOnce(key, pts) {
  if (!scoredEvents.has(key)) {
    scoredEvents.add(key);
    score += pts;
  }
}

function renderBoard() {
  const { cell, gap, stride } = getCellMetrics();
  const vehLayer = $("board-vehicles");
  const targetLayer = $("board-targets");
  vehLayer.innerHTML = "";
  targetLayer.innerHTML = "";

  const { blockingIds } = blockingCars(board, state);
  const blockingSet = new Set(blockingIds);
  const legal = actions(board, state);
  const exitAct = legal.find((a) => a.kind === "EXIT");

  const exitBtn = $("exit-btn");
  exitBtn.disabled = !exitAct;

  // Render legal destination markers for selected vehicle
  if (selectedId && !state.exited) {
    const selIdx = board.indexById.get(selectedId);
    const selSpec = board.vehicles[selIdx];
    const [curR, curC] = state.positions[selIdx];
    const lvl = currentLevel();

    for (const act of legal) {
      if (act.vehicleId !== selectedId || act.kind !== "SLIDE") continue;
      // Place clickable marker at the far end of the slide so it never overlaps the vehicle
      let mr = act.toRow;
      let mc = act.toCol;
      if (selSpec.orientation === "H" && act.toCol > curC) {
        mc = act.toCol + selSpec.length - 1;
      } else if (selSpec.orientation === "V" && act.toRow > curR) {
        mr = act.toRow + selSpec.length - 1;
      }
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "move-target";
      btn.style.left = `${mc * stride}px`;
      btn.style.top = `${mr * stride}px`;
      btn.style.width = `${cell}px`;
      btn.style.height = `${cell}px`;
      btn.textContent = `+${actionCost(board, act, lvl.costMode)}`;
      btn.addEventListener("click", () => applyAction(act));
      targetLayer.appendChild(btn);
    }
  }

  // Render vehicles
  for (let i = 0; i < board.vehicles.length; i++) {
    const v = board.vehicles[i];
    if (state.exited && v.id === board.target) continue;
    const [row, col] = state.positions[i];
    const w = v.orientation === "H" ? v.length * cell + (v.length - 1) * gap : cell;
    const h = v.orientation === "V" ? v.length * cell + (v.length - 1) * gap : cell;

    const el = document.createElement("div");
    el.className = "vehicle";
    if (v.id === board.target) el.classList.add("is-target");
    if (blockingSet.has(v.id)) el.classList.add("is-blocking");
    if (v.id === selectedId) el.classList.add("selected");

    const bg = colorForVehicle(v.id, i);
    if (bg) el.style.background = bg;
    el.style.left = `${col * stride}px`;
    el.style.top = `${row * stride}px`;
    el.style.width = `${w}px`;
    el.style.height = `${h}px`;

    const label = document.createElement("span");
    label.textContent = v.id;
    el.appendChild(label);

    if (v.length === 3) {
      const lenTag = document.createElement("span");
      lenTag.className = "veh-len";
      lenTag.textContent = "L3";
      el.appendChild(lenTag);
    }

    if (blockingSet.has(v.id)) {
      const badge = document.createElement("span");
      badge.className = "veh-badge";
      badge.textContent = "BLOCK";
      el.appendChild(badge);
    }

    // Pointer drag & click selection
    el.addEventListener("pointerdown", (ev) => {
      if (state.exited) return;
      ev.preventDefault();
      selectedId = v.id;
      const startX = ev.clientX;
      const startY = ev.clientY;
      let moved = false;

      const onMove = (mev) => {
        const dx = mev.clientX - startX;
        const dy = mev.clientY - startY;
        const deltaPx = v.orientation === "H" ? dx : dy;
        if (Math.abs(deltaPx) > 10) moved = true;
      };

      const onUp = (uev) => {
        window.removeEventListener("pointermove", onMove);
        window.removeEventListener("pointerup", onUp);
        if (!moved) {
          renderBoard();
          return;
        }
        const dx = uev.clientX - startX;
        const dy = uev.clientY - startY;
        const deltaCells = Math.round((v.orientation === "H" ? dx : dy) / stride);
        if (deltaCells === 0) {
          renderBoard();
          return;
        }
        // Check EXIT if dragging target X past right edge
        if (v.id === board.target && deltaCells > 0 && exitAct) {
          applyAction(exitAct);
          return;
        }
        const desiredRow = v.orientation === "V" ? row + deltaCells : row;
        const desiredCol = v.orientation === "H" ? col + deltaCells : col;
        // Clamp to furthest legal slide in that direction
        const dir = Math.sign(deltaCells);
        const dirActs = legal.filter((a) => {
          if (a.vehicleId !== v.id || a.kind !== "SLIDE") return false;
          return v.orientation === "H"
            ? Math.sign(a.toCol - col) === dir
            : Math.sign(a.toRow - row) === dir;
        });
        if (dirActs.length === 0) {
          renderBoard();
          return;
        }
        let best = dirActs[0];
        let bestDist = Infinity;
        for (const a of dirActs) {
          const d = Math.abs((v.orientation === "H" ? a.toCol - desiredCol : a.toRow - desiredRow));
          if (d < bestDist) {
            bestDist = d;
            best = a;
          }
        }
        applyAction(best);
      };

      window.addEventListener("pointermove", onMove);
      window.addEventListener("pointerup", onUp);
    });

    vehLayer.appendChild(el);
  }
}

function renderTelemetry() {
  const lvl = currentLevel();
  const { h, blockingIds } = blockingCars(board, state);
  const f = gCost + h;

  $("telemetry-heading").textContent = t().telemetryHeading;
  $("moves-pill").textContent = t().moves(stepCount);
  $("val-g").textContent = gCost;
  $("val-h").textContent = h;
  $("val-f").textContent = f;
  $("sub-g").textContent = t().subG(lvl.costMode, lvl.unsolvable ? null : lvl.optimalCost);
  $("sub-h").textContent = t().subH(blockingIds);
  $("sub-f").textContent = t().subF;
  $("heuristic-explain").textContent = t().hExplain(h, blockingIds, state.exited, board.exitRow);
}

function normalizePyResult(raw) {
  const acts = (raw.actions || []).map((a) => ({
    vehicleId: a.vehicle,
    kind: a.action,
    toRow: a.to ? a.to[0] : board.exitRow,
    toCol: a.to ? a.to[1] : board.size,
    steps: a.steps || 1,
  }));
  return {
    status: raw.status,
    actions: acts,
    pathLength: raw.path_length,
    totalCost: raw.total_cost,
    expanded: raw.expanded,
    generated: raw.generated,
    runtimeMs: raw.runtime_ms,
    peakMemoryMb: raw.peak_memory_mb,
    verified: raw.verified,
    verifyMessage: raw.verify_message,
    error: raw.error,
  };
}

async function evaluateDispatch(algoId) {
  const lvl = currentLevel();
  if (!dispatchResults) {
    setFeedback(lang === "vi" ? "Đang chạy bộ giải Python..." : "Running Python solvers...");
    let usedApi = false;
    try {
      const resp = await fetch("/api/solve", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ spec: lvl.spec, cost_mode: lvl.costMode }),
      });
      if (resp.ok) {
        const data = await resp.json();
        if (data.valid && data.results) {
          dispatchResults = {};
          for (const id of lvl.dispatch.allowedAlgos) {
            if (data.results[id]) dispatchResults[id] = normalizePyResult(data.results[id]);
          }
          usedApi = true;
        }
      }
    } catch (_) {
      usedApi = false;
    }

    if (!usedApi) {
      dispatchResults = {};
      for (const id of lvl.dispatch.allowedAlgos) {
        dispatchResults[id] = runSolver(id, board, initialState, lvl.costMode, { maxExpanded: 2500 });
      }
    }

    if (lvl.isCustom) {
      const ref = dispatchResults.UCS || dispatchResults.ASTAR_H;
      if (ref && ref.status === "UNSOLVABLE") {
        lvl.unsolvable = true;
        lvl.dispatch.expectUnsolvable = true;
      } else if (ref && ref.status === "SOLVED") {
        lvl.optimalCost = ref.totalCost;
      }
    }
  }
  pickedAlgo = algoId;
  const res = dispatchResults[algoId];

  if (lvl.dispatch.expectUnsolvable) {
    dispatchPassed = res.status === "UNSOLVABLE" && res.expanded <= lvl.dispatch.maxExpanded;
  } else {
    const optOk = !lvl.dispatch.requireOptimal || (res.status === "SOLVED" && res.totalCost === lvl.optimalCost);
    const budgetOk = res.status === "SOLVED" && res.expanded <= lvl.dispatch.maxExpanded;
    dispatchPassed = optOk && budgetOk;
  }

  if (dispatchPassed && !lvl.isCustom) {
    completedLevels.add(lvl.id);
    awardOnce(`${lvl.id}:p2`, 100);
  }
  setFeedback(
    res.status === "SOLVED"
      ? `[${algoId}] ${res.status} · cost=${res.totalCost} · expanded=${res.expanded} · verified=${res.verified ?? "JS"}`
      : `[${algoId}] ${res.status}${res.error ? ` — ${res.error}` : ""}`,
    res.status === "SOLVED" ? "ok" : "warn"
  );
  renderDispatch();
  renderHeader();
  renderTelemetry();
}

function renderDispatch() {
  const lvl = currentLevel();
  const c = lvl.copy[lang];
  const panel = $("dispatch-panel");
  panel.classList.toggle("locked", !phase1Cleared);

  $("phase2-tag").textContent = t().phase2;
  $("budget-pill").textContent = lvl.isCustom
    ? `Python Source/ · ${lvl.costMode}`
    : t().budget(lvl.dispatch.maxExpanded, lvl.dispatch.requireOptimal, lvl.dispatch.expectUnsolvable);
  $("dispatch-prompt").textContent = phase1Cleared ? c.dispatchPrompt : t().phase1LockMsg;

  const grid = $("algo-buttons");
  grid.innerHTML = "";
  for (const algoId of lvl.dispatch.allowedAlgos) {
    const meta = t().algos[algoId];
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "algo-card" + (pickedAlgo === algoId ? " picked" : "");
    btn.disabled = !phase1Cleared;
    btn.innerHTML = `<strong>${meta.label}</strong><span>${meta.desc}</span>`;
    btn.addEventListener("click", () => evaluateDispatch(algoId));
    grid.appendChild(btn);
  }

  const resBox = $("dispatch-result");
  if (!pickedAlgo || !dispatchResults) {
    resBox.hidden = true;
    return;
  }
  resBox.hidden = false;

  const res = dispatchResults[pickedAlgo];
  const banner = $("verdict-banner");
  if (dispatchPassed) {
    banner.className = "verdict-banner pass";
    banner.textContent = t().verdictPass(t().algos[pickedAlgo].label, res);
  } else if (res.status === "SOLVED" && lvl.dispatch.requireOptimal && res.totalCost !== lvl.optimalCost) {
    banner.className = "verdict-banner fail";
    banner.textContent = t().verdictFailOpt(t().algos[pickedAlgo].label, res, lvl.optimalCost);
  } else {
    banner.className = "verdict-banner fail";
    banner.textContent = t().verdictFailBudget(t().algos[pickedAlgo].label, res, lvl.dispatch.maxExpanded);
  }

  $("th-algo").textContent = t().thAlgo;
  $("th-status").textContent = t().thStatus;
  $("th-steps").textContent = t().thSteps;
  $("th-cost").textContent = t().thCost;
  $("th-expanded").textContent = t().thExpanded;

  const maxExp = Math.max(
    lvl.isCustom ? 1 : lvl.dispatch.maxExpanded,
    ...Object.values(dispatchResults).map((r) => r.expanded)
  );
  const tbody = $("cmp-body");
  tbody.innerHTML = "";
  for (const id of lvl.dispatch.allowedAlgos) {
    const r = dispatchResults[id];
    const tr = document.createElement("tr");
    if (id === pickedAlgo) tr.className = "is-picked";
    const pct = Math.max(4, Math.round((r.expanded / Math.max(1, maxExp)) * 48));
    const over = !lvl.isCustom && (r.expanded > lvl.dispatch.maxExpanded || r.status === "LIMIT");
    const expLabel = r.status === "LIMIT" ? `>${r.expanded}` : String(r.expanded);
    const genLabel = r.generated !== undefined ? String(r.generated) : "—";
    const msLabel = r.runtimeMs !== undefined ? `${Number(r.runtimeMs).toFixed(1)}ms` : "—";
    const ramLabel = r.peakMemoryMb !== undefined ? `${Number(r.peakMemoryMb).toFixed(3)}MB` : "—";
    const verLabel = r.status === "SOLVED" ? (r.verified === true ? "✓" : r.verified === false ? "✗" : "—") : "—";
    tr.innerHTML = `
      <td><strong>${t().algos[id].label}</strong></td>
      <td>${r.status}</td>
      <td>${r.status === "SOLVED" ? r.pathLength : "—"}</td>
      <td>${r.status === "SOLVED" ? r.totalCost : "—"}</td>
      <td>${expLabel}<span class="exp-bar ${over ? "over" : ""}" style="width:${pct}px"></span></td>
      <td>${genLabel}</td>
      <td>${msLabel}</td>
      <td>${ramLabel}</td>
      <td>${verLabel}</td>
    `;
    tbody.appendChild(tr);
  }

  $("takeaway-box").textContent = c.takeaway;

  const replayBtn = $("replay-btn");
  replayBtn.textContent = replayTimer ? t().replaying : t().replayBtn;
  replayBtn.disabled = res.status !== "SOLVED" || res.actions.length === 0;

  const nextBtn = $("next-level-btn");
  nextBtn.hidden = !!lvl.isCustom;
  nextBtn.textContent = levelIdx < LEVELS.length - 1 ? t().nextLevel : t().finishCampaign;
  nextBtn.disabled = !dispatchPassed;
}

function renderHeader() {
  const lvl = currentLevel();
  $("level-title").textContent = `${lvl.copy[lang].name} (${lvl.sourceFile})`;
  $("cost-mode-pill").textContent = `cost: ${lvl.costMode}`;
  if ($("cost-mode-select")) $("cost-mode-select").value = lvl.costMode;
  $("score-pill").textContent = `${t().scoreLabel}: ${score}`;
  $("lang-btn").textContent = t().langBtn;
  $("ready-lang-btn").textContent = t().langBtn;
  $("pause-btn").textContent = t().pauseBtn;

  const tabs = $("level-tabs");
  tabs.innerHTML = "";
  LEVELS.forEach((l, i) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "lvl-tab" + (!customLevel && i === levelIdx ? " active" : "") + (completedLevels.has(l.id) ? " done" : "");
    btn.textContent = completedLevels.has(l.id) ? `${l.id} ✓` : l.id;
    btn.addEventListener("click", () => loadLevel(i));
    tabs.appendChild(btn);
  });
}

function renderStaticCopy() {
  document.documentElement.lang = lang;
  $("ready-title").textContent = t().readyTitle;
  $("ready-subtitle").textContent = t().readySub;
  $("ready-rules").innerHTML = t().readyRules.map((r) => `<div class="rule-row">${r}</div>`).join("");
  $("start-btn").textContent = t().startBtn;
  $("pause-title").textContent = t().pauseTitle;
  $("pause-note").textContent = t().pauseNote;
  $("resume-btn").textContent = t().resumeBtn;
  $("restart-level-btn").textContent = t().restartLevelBtn;

  const lvl = currentLevel();
  $("phase1-tag").textContent = t().phase1;
  $("level-brief").textContent = lvl.copy[lang].brief;
  $("undo-btn").textContent = t().undo;
  $("reset-btn").textContent = t().reset;
  $("hint-btn").textContent = t().hint;
  $("unsolvable-btn").textContent = t().declareUnsolvable;
  $("skip-phase-btn").textContent = t().skipToPhase2;
  $("skip-phase-btn").hidden = phase1Cleared;
  $("undo-btn").disabled = history.length === 0;
}

function renderAll() {
  renderHeader();
  renderStaticCopy();
  renderBoard();
  renderTelemetry();
  renderDispatch();
}

function showEndScreen() {
  $("end-badge").textContent = t().endBadge;
  $("end-title").textContent = t().endTitle;
  $("end-summary").textContent = t().endSummary(score);
  $("play-again-btn").textContent = t().playAgain;
  $("end-recap").innerHTML = LEVELS.map(
    (l) => `<div class="recap-item"><strong>${l.id} (${l.costMode})</strong><br>${l.copy[lang].takeaway}</div>`
  ).join("");
  $("end-screen").hidden = false;
}

function toggleLang() {
  lang = lang === "vi" ? "en" : "vi";
  renderAll();
}

// Wire controls
$("start-btn").addEventListener("click", () => {
  $("ready-screen").hidden = true;
});
$("ready-lang-btn").addEventListener("click", toggleLang);
$("lang-btn").addEventListener("click", toggleLang);

$("pause-btn").addEventListener("click", () => {
  $("pause-screen").hidden = false;
});
$("resume-btn").addEventListener("click", () => {
  $("pause-screen").hidden = true;
});
$("restart-level-btn").addEventListener("click", () => {
  $("pause-screen").hidden = true;
  loadLevel(levelIdx);
});

$("exit-btn").addEventListener("click", () => {
  const exitAct = actions(board, state).find((a) => a.kind === "EXIT");
  if (exitAct) applyAction(exitAct);
});

$("undo-btn").addEventListener("click", () => {
  if (history.length === 0) return;
  stopReplay();
  const prev = history.pop();
  state = prev.state;
  gCost = prev.g;
  stepCount = prev.steps;
  renderAll();
});

$("reset-btn").addEventListener("click", () => {
  stopReplay();
  state = initialState;
  history = [];
  gCost = 0;
  stepCount = 0;
  setFeedback(t().dragTip);
  renderAll();
});

$("hint-btn").addEventListener("click", () => {
  if (state.exited) return;
  const lvl = currentLevel();
  const res = runSolver("ASTAR_H", board, state, lvl.costMode, { maxExpanded: 2500 });
  if (res.status !== "SOLVED" || res.actions.length === 0) {
    setFeedback(t().noHintUnsolvable, "warn");
    return;
  }
  const nextAct = res.actions[0];
  selectedId = nextAct.vehicleId;
  const desc =
    nextAct.kind === "EXIT"
      ? `${nextAct.vehicleId}: EXIT`
      : `${nextAct.vehicleId} → (${nextAct.toRow}, ${nextAct.toCol})`;
  setFeedback(t().hintPrefix + desc, "ok");
  renderBoard();
});

$("unsolvable-btn").addEventListener("click", () => {
  const lvl = currentLevel();
  if (lvl.unsolvable) {
    phase1Cleared = true;
    if (!lvl.isCustom) awardOnce(`${lvl.id}:p1-unsolv`, 100);
    setFeedback(t().unsolvableRight, "ok");
    renderAll();
  } else {
    setFeedback(t().unsolvableWrong, "warn");
  }
});

$("skip-phase-btn").addEventListener("click", () => {
  phase1Cleared = true;
  renderAll();
});

$("replay-btn").addEventListener("click", () => {
  if (!pickedAlgo || !dispatchResults) return;
  const res = dispatchResults[pickedAlgo];
  if (res.status !== "SOLVED" || res.actions.length === 0) return;
  stopReplay();
  state = initialState;
  history = [];
  gCost = 0;
  stepCount = 0;
  renderAll();

  let i = 0;
  replayTimer = setInterval(() => {
    if (i >= res.actions.length) {
      stopReplay();
      renderDispatch();
      return;
    }
    const act = res.actions[i++];
    const lvl = currentLevel();
    state = result(board, state, act);
    gCost += actionCost(board, act, lvl.costMode);
    stepCount += 1;
    selectedId = act.vehicleId;
    setFeedback(`[${pickedAlgo}] #${i}: ${act.vehicleId} ${act.kind}${act.kind === "SLIDE" ? ` → (${act.toRow},${act.toCol})` : ""}`);
    renderBoard();
    renderTelemetry();
  }, 420);
  renderDispatch();
});

// Wire Import JSON, built-in tests/ picker, and cost_mode selector
$("import-json-btn").addEventListener("click", () => $("json-file-input").click());
$("json-file-input").addEventListener("change", (ev) => {
  const file = ev.target.files && ev.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    try {
      const spec = JSON.parse(String(reader.result));
      loadCustomSpec(file.name, spec);
    } catch (err) {
      $("ready-screen").hidden = true;
      setFeedback(`INVALID (${file.name}): JSON syntax error — ${err.message}`, "warn");
    }
    ev.target.value = "";
  };
  reader.readAsText(file);
});

$("cost-mode-select").addEventListener("change", (ev) => {
  const mode = ev.target.value;
  const lvl = currentLevel();
  if (lvl.isCustom) {
    loadCustomSpec(lvl.sourceFile, lvl.spec, mode);
  } else {
    loadCustomSpec(lvl.sourceFile, lvl.spec, mode);
  }
});

async function populateTestPicker() {
  const picker = $("test-picker");
  if (!picker) return;
  picker.innerHTML = `<option value="">tests/ (17)</option>`;
  try {
    const resp = await fetch("/api/tests");
    if (!resp.ok) return;
    const data = await resp.json();
    for (const name of data.tests || []) {
      const opt = document.createElement("option");
      opt.value = name;
      opt.textContent = name;
      picker.appendChild(opt);
    }
  } catch (_) {
    picker.hidden = true;
  }
}

$("test-picker").addEventListener("change", async (ev) => {
  const name = ev.target.value;
  if (!name) return;
  try {
    const resp = await fetch(`/api/tests/${encodeURIComponent(name)}`);
    const data = await resp.json();
    if (!resp.ok || !data.spec) {
      setFeedback(`INVALID (${name}): ${data.error || "Cannot load file."}`, "warn");
      return;
    }
    await loadCustomSpec(name, data.spec);
  } catch (err) {
    setFeedback(`Error loading ${name}: ${err.message}`, "warn");
  }
});

$("next-level-btn").addEventListener("click", () => {
  if (levelIdx < LEVELS.length - 1) {
    loadLevel(levelIdx + 1);
  } else {
    showEndScreen();
  }
});

$("play-again-btn").addEventListener("click", () => {
  $("end-screen").hidden = true;
  completedLevels.clear();
  scoredEvents.clear();
  score = 0;
  loadLevel(0);
});

// Keyboard support (Arrow / WASD for selected vehicle, Enter for EXIT, Esc for Pause)
window.addEventListener("keydown", (ev) => {
  if (!$("ready-screen").hidden) {
    if (ev.key === "Enter") $("ready-screen").hidden = true;
    return;
  }
  if (ev.key === "Escape") {
    $("pause-screen").hidden = !$("pause-screen").hidden;
    return;
  }
  if (!$("pause-screen").hidden || !$("end-screen").hidden || state.exited) return;

  const legal = actions(board, state);
  if (ev.key === "Enter") {
    const exitAct = legal.find((a) => a.kind === "EXIT");
    if (exitAct) {
      ev.preventDefault();
      applyAction(exitAct);
    }
    return;
  }

  if (!selectedId) return;
  const idx = board.indexById.get(selectedId);
  const v = board.vehicles[idx];
  const [r, c] = state.positions[idx];

  let dr = 0;
  let dc = 0;
  if (ev.key === "ArrowLeft" || ev.key === "a" || ev.key === "A") dc = -1;
  else if (ev.key === "ArrowRight" || ev.key === "d" || ev.key === "D") dc = 1;
  else if (ev.key === "ArrowUp" || ev.key === "w" || ev.key === "W") dr = -1;
  else if (ev.key === "ArrowDown" || ev.key === "s" || ev.key === "S") dr = 1;
  else return;

  ev.preventDefault();
  if (v.id === board.target && dc === 1) {
    const exitAct = legal.find((a) => a.kind === "EXIT");
    if (exitAct) {
      applyAction(exitAct);
      return;
    }
  }
  const match = legal.find(
    (a) => a.vehicleId === selectedId && a.kind === "SLIDE" && a.toRow === r + dr && a.toCol === c + dc
  );
  if (match) applyAction(match);
});

// Init
populateTestPicker();
loadLevel(0);
