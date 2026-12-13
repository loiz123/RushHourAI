// Rush Hour AI — exact JS mirror of D:\Rushhour\RushHourAI (Source/engine.py, search_utils.py, algorithms/*)

export function parsePuzzle(spec) {
  const sorted = [...spec.vehicles].sort((a, b) => (a.id < b.id ? -1 : a.id > b.id ? 1 : 0));
  const vehicles = sorted.map((v) => ({
    id: v.id,
    orientation: v.orientation,
    length: v.length,
  }));
  const indexById = new Map(vehicles.map((v, i) => [v.id, i]));
  const board = {
    size: spec.size,
    target: spec.target,
    targetIndex: indexById.get(spec.target),
    exitEdge: spec.exit.edge,
    exitRow: spec.exit.row,
    vehicles,
    indexById,
  };
  const initial = {
    positions: sorted.map((v) => [v.row, v.col]),
    exited: false,
  };
  return { board, initial };
}

export function stateKey(state) {
  let s = state.exited ? "1|" : "0|";
  for (let i = 0; i < state.positions.length; i++) {
    s += state.positions[i][0] + "," + state.positions[i][1] + ";";
  }
  return s;
}

export function isGoal(state) {
  return state.exited === true;
}

export function buildGrid(board, state) {
  const size = board.size;
  const grid = Array.from({ length: size }, () => new Array(size).fill(null));
  for (let i = 0; i < board.vehicles.length; i++) {
    const v = board.vehicles[i];
    if (state.exited && v.id === board.target) continue;
    const [row, col] = state.positions[i];
    for (let d = 0; d < v.length; d++) {
      const r = v.orientation === "H" ? row : row + d;
      const c = v.orientation === "H" ? col + d : col;
      grid[r][c] = v.id;
    }
  }
  return grid;
}

export function actions(board, state) {
  if (state.exited) return [];
  const grid = buildGrid(board, state);
  const size = board.size;
  const out = [];

  for (let i = 0; i < board.vehicles.length; i++) {
    const v = board.vehicles[i];
    const [row, col] = state.positions[i];
    if (v.orientation === "H") {
      const leftCols = [];
      let c = col - 1;
      while (c >= 0 && grid[row][c] === null) {
        leftCols.push(c);
        c--;
      }
      for (let j = leftCols.length - 1; j >= 0; j--) {
        const tc = leftCols[j];
        out.push({ vehicleId: v.id, kind: "SLIDE", toRow: row, toCol: tc, steps: Math.abs(col - tc) });
      }
      c = col + 1;
      while (c + v.length - 1 < size && grid[row][c + v.length - 1] === null) {
        out.push({ vehicleId: v.id, kind: "SLIDE", toRow: row, toCol: c, steps: c - col });
        c++;
      }
      if (v.id === board.target && row === board.exitRow && col + v.length === size) {
        out.push({ vehicleId: v.id, kind: "EXIT", toRow: row, toCol: size, steps: 1 });
      }
    } else {
      const upRows = [];
      let r = row - 1;
      while (r >= 0 && grid[r][col] === null) {
        upRows.push(r);
        r--;
      }
      for (let j = upRows.length - 1; j >= 0; j--) {
        const tr = upRows[j];
        out.push({ vehicleId: v.id, kind: "SLIDE", toRow: tr, toCol: col, steps: Math.abs(row - tr) });
      }
      r = row + 1;
      while (r + v.length - 1 < size && grid[r + v.length - 1][col] === null) {
        out.push({ vehicleId: v.id, kind: "SLIDE", toRow: r, toCol: col, steps: r - row });
        r++;
      }
    }
  }
  return out;
}

export function result(board, state, act) {
  if (state.exited) throw new Error("Cannot apply action to goal state");
  if (act.kind === "EXIT") {
    return { positions: state.positions, exited: true };
  }
  const idx = board.indexById.get(act.vehicleId);
  const nextPos = state.positions.slice();
  nextPos[idx] = [act.toRow, act.toCol];
  return { positions: nextPos, exited: false };
}

export function actionCost(board, act, costMode = "uniform") {
  if (costMode === "uniform") return 1;
  if (costMode === "distance") return act.kind === "EXIT" ? 1 : act.steps;
  if (costMode === "vehicle_length") {
    if (act.kind === "EXIT") return 1;
    return board.vehicles[board.indexById.get(act.vehicleId)].length;
  }
  throw new Error(`Unknown costMode: ${costMode}`);
}

export function blockingCars(board, state) {
  if (isGoal(state)) return { h: 0, blockingIds: [] };
  const targetIdx = board.targetIndex;
  const targetSpec = board.vehicles[targetIdx];
  const [targetRow, targetCol] = state.positions[targetIdx];
  const frontCol = targetCol + targetSpec.length;
  const blockingIds = [];

  for (let i = 0; i < board.vehicles.length; i++) {
    if (i === targetIdx) continue;
    const v = board.vehicles[i];
    const [vr, vc] = state.positions[i];
    if (v.orientation === "H") {
      if (vr === targetRow && vc >= frontCol) blockingIds.push(v.id);
    } else {
      if (vc >= frontCol && vr <= targetRow && targetRow < vr + v.length) blockingIds.push(v.id);
    }
  }
  return { h: 1 + blockingIds.length, blockingIds };
}

export function blockingCarsHeuristic(board, state) {
  return blockingCars(board, state).h;
}

export function zeroHeuristic() {
  return 0;
}

function reconstructPath(parents, goalKey) {
  const path = [];
  let cur = goalKey;
  while (cur !== null) {
    const entry = parents.get(cur);
    if (!entry) break;
    if (entry.act !== null) path.push(entry.act);
    cur = entry.prevKey;
  }
  path.reverse();
  return path;
}

class MinHeap {
  constructor(cmp) {
    this.a = [];
    this.cmp = cmp;
  }
  get size() {
    return this.a.length;
  }
  push(x) {
    const a = this.a;
    a.push(x);
    let i = a.length - 1;
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (this.cmp(a[i], a[p]) < 0) {
        [a[i], a[p]] = [a[p], a[i]];
        i = p;
      } else break;
    }
  }
  pop() {
    const a = this.a;
    const top = a[0];
    const last = a.pop();
    if (a.length > 0) {
      a[0] = last;
      let i = 0;
      const n = a.length;
      while (true) {
        let best = i;
        const l = (i << 1) + 1;
        const r = l + 1;
        if (l < n && this.cmp(a[l], a[best]) < 0) best = l;
        if (r < n && this.cmp(a[r], a[best]) < 0) best = r;
        if (best !== i) {
          [a[i], a[best]] = [a[best], a[i]];
          i = best;
        } else break;
      }
    }
    return top;
  }
}

// shortcut: caps expanded nodes at maxExpanded (default 5000) so hard_04 BFS/UCS never freeze the browser tab; raise for offline full-space sweeps
export function solveBFS(board, initial, costMode = "uniform", { maxExpanded = 5000 } = {}) {
  const startKey = stateKey(initial);
  const visited = new Set([startKey]);
  const parents = new Map([[startKey, { prevKey: null, act: null }]]);
  const queue = [{ state: initial, key: startKey, g: 0 }];
  let head = 0;
  let expanded = 0;
  let generated = 0;

  while (head < queue.length) {
    const { state, key, g } = queue[head++];
    if (isGoal(state)) {
      const path = reconstructPath(parents, key);
      return { status: "SOLVED", actions: path, totalCost: g, pathLength: path.length, expanded, generated, costMode };
    }
    if (expanded >= maxExpanded) {
      return { status: "LIMIT", actions: [], totalCost: 0, pathLength: 0, expanded, generated, costMode };
    }
    expanded++;
    for (const act of actions(board, state)) {
      const next = result(board, state, act);
      const nk = stateKey(next);
      if (!visited.has(nk)) {
        visited.add(nk);
        parents.set(nk, { prevKey: key, act });
        generated++;
        queue.push({ state: next, key: nk, g: g + actionCost(board, act, costMode) });
      }
    }
  }
  return { status: "UNSOLVABLE", actions: [], totalCost: 0, pathLength: 0, expanded, generated, costMode };
}

export function solveDFS(board, initial, costMode = "uniform", { maxDepth = 80, maxExpanded = 5000 } = {}) {
  const startKey = stateKey(initial);
  const bestDepth = new Map([[startKey, 0]]);
  const parents = new Map([[startKey, { prevKey: null, act: null }]]);
  const stack = [{ state: initial, key: startKey, depth: 0, g: 0 }];
  let expanded = 0;
  let generated = 0;

  while (stack.length > 0) {
    const { state, key, depth, g } = stack.pop();
    if (depth > (bestDepth.get(key) ?? maxDepth + 1)) continue;
    if (isGoal(state)) {
      const path = reconstructPath(parents, key);
      return { status: "SOLVED", actions: path, totalCost: g, pathLength: path.length, expanded, generated, costMode };
    }
    if (depth >= maxDepth) continue;
    if (expanded >= maxExpanded) {
      return { status: "LIMIT", actions: [], totalCost: 0, pathLength: 0, expanded, generated, costMode };
    }
    expanded++;
    const legal = actions(board, state);
    for (let i = legal.length - 1; i >= 0; i--) {
      const act = legal[i];
      const next = result(board, state, act);
      const nk = stateKey(next);
      const nd = depth + 1;
      if (nd < (bestDepth.get(nk) ?? maxDepth + 1)) {
        bestDepth.set(nk, nd);
        parents.set(nk, { prevKey: key, act });
        generated++;
        stack.push({ state: next, key: nk, depth: nd, g: g + actionCost(board, act, costMode) });
      }
    }
  }
  return { status: "UNSOLVABLE", actions: [], totalCost: 0, pathLength: 0, expanded, generated, costMode };
}

export function solveUCS(board, initial, costMode = "uniform", { maxExpanded = 5000 } = {}) {
  const startKey = stateKey(initial);
  const bestG = new Map([[startKey, 0]]);
  const parents = new Map([[startKey, { prevKey: null, act: null }]]);
  let tie = 0;
  const pq = new MinHeap((a, b) => a.g - b.g || a.tie - b.tie);
  pq.push({ g: 0, tie: tie++, state: initial, key: startKey });
  let expanded = 0;
  let generated = 0;

  while (pq.size > 0) {
    const { g, state, key } = pq.pop();
    if (g > (bestG.get(key) ?? Infinity)) continue;
    if (isGoal(state)) {
      const path = reconstructPath(parents, key);
      return { status: "SOLVED", actions: path, totalCost: g, pathLength: path.length, expanded, generated, costMode };
    }
    if (expanded >= maxExpanded) {
      return { status: "LIMIT", actions: [], totalCost: 0, pathLength: 0, expanded, generated, costMode };
    }
    expanded++;
    for (const act of actions(board, state)) {
      const next = result(board, state, act);
      const nk = stateKey(next);
      const ng = g + actionCost(board, act, costMode);
      if (ng < (bestG.get(nk) ?? Infinity)) {
        bestG.set(nk, ng);
        parents.set(nk, { prevKey: key, act });
        generated++;
        pq.push({ g: ng, tie: tie++, state: next, key: nk });
      }
    }
  }
  return { status: "UNSOLVABLE", actions: [], totalCost: 0, pathLength: 0, expanded, generated, costMode };
}

export function solveAStar(
  board,
  initial,
  costMode = "uniform",
  { useHeuristic = true, maxExpanded = 5000 } = {}
) {
  const hFn = useHeuristic ? blockingCarsHeuristic : zeroHeuristic;
  const startKey = stateKey(initial);
  const bestG = new Map([[startKey, 0]]);
  const parents = new Map([[startKey, { prevKey: null, act: null }]]);
  let tie = 0;
  const h0 = hFn(board, initial);
  const pq = new MinHeap((a, b) => a.f - b.f || a.h - b.h || a.tie - b.tie);
  pq.push({ f: h0, h: h0, tie: tie++, g: 0, state: initial, key: startKey });
  let expanded = 0;
  let generated = 0;

  while (pq.size > 0) {
    const { g, state, key } = pq.pop();
    if (g > (bestG.get(key) ?? Infinity)) continue;
    if (isGoal(state)) {
      const path = reconstructPath(parents, key);
      return { status: "SOLVED", actions: path, totalCost: g, pathLength: path.length, expanded, generated, costMode };
    }
    if (expanded >= maxExpanded) {
      return { status: "LIMIT", actions: [], totalCost: 0, pathLength: 0, expanded, generated, costMode };
    }
    expanded++;
    for (const act of actions(board, state)) {
      const next = result(board, state, act);
      const nk = stateKey(next);
      const ng = g + actionCost(board, act, costMode);
      if (ng < (bestG.get(nk) ?? Infinity)) {
        bestG.set(nk, ng);
        parents.set(nk, { prevKey: key, act });
        const hv = hFn(board, next);
        generated++;
        pq.push({ f: ng + hv, h: hv, tie: tie++, g: ng, state: next, key: nk });
      }
    }
  }
  return { status: "UNSOLVABLE", actions: [], totalCost: 0, pathLength: 0, expanded, generated, costMode };
}

export function runSolver(algoId, board, initial, costMode, opts = {}) {
  switch (algoId) {
    case "BFS":
      return solveBFS(board, initial, costMode, opts);
    case "DFS":
      return solveDFS(board, initial, costMode, opts);
    case "UCS":
      return solveUCS(board, initial, costMode, opts);
    case "ASTAR_H":
      return solveAStar(board, initial, costMode, { ...opts, useHeuristic: true });
    case "ASTAR_H0":
      return solveAStar(board, initial, costMode, { ...opts, useHeuristic: false });
    default:
      throw new Error(`Unknown solver: ${algoId}`);
  }
}

export const ALGO_IDS = ["BFS", "DFS", "UCS", "ASTAR_H", "ASTAR_H0"];

// 6 curated levels copied verbatim from D:\Rushhour\RushHourAI\tests\
export const LEVELS = [
  {
    id: "L1",
    sourceFile: "sample_spec.json",
    costMode: "uniform",
    unsolvable: false,
    optimalCost: 3,
    dispatch: {
      requireOptimal: true,
      maxExpanded: 25,
      allowedAlgos: ["BFS", "DFS", "UCS", "ASTAR_H"],
    },
    spec: {
      size: 6,
      target: "X",
      exit: { edge: "right", row: 2 },
      vehicles: [
        { id: "X", orientation: "H", row: 2, col: 0, length: 2 },
        { id: "B", orientation: "V", row: 1, col: 2, length: 2 },
      ],
    },
    copy: {
      vi: {
        name: "Màn 1 · Trạng thái, EXIT & BFS",
        brief: "Trượt xe B khỏi hàng 2, đưa xe đỏ X chạm mép phải rồi bấm EXIT. Mỗi bước SLIDE/EXIT có chi phí = 1.",
        dispatchPrompt: "Chọn thuật toán đảm bảo chi phí tối ưu (cost = 3) trong ngân sách ≤ 25 node expanded.",
        takeaway: "Với chi phí đồng nhất (uniform = 1), BFS, UCS và A* đều tìm ra cost = 3, còn DFS đi vòng tới 6 bước (không tối ưu).",
      },
      en: {
        name: "Level 1 · States, EXIT & BFS",
        brief: "Slide B off row 2, move red X to the right edge, then EXIT. Every SLIDE/EXIT costs 1.",
        dispatchPrompt: "Dispatch an algorithm that guarantees optimal cost (3) within ≤ 25 expanded nodes.",
        takeaway: "Under uniform cost (=1), BFS, UCS and A* all find optimal cost 3, while DFS detours to 6 moves.",
      },
    },
  },
  {
    id: "L2",
    sourceFile: "easy_03.json",
    costMode: "uniform",
    unsolvable: false,
    optimalCost: 3,
    dispatch: {
      requireOptimal: true,
      maxExpanded: 55,
      allowedAlgos: ["BFS", "DFS", "UCS", "ASTAR_H"],
    },
    spec: {
      size: 6,
      target: "X",
      exit: { edge: "right", row: 2 },
      vehicles: [
        { id: "X", orientation: "H", row: 2, col: 0, length: 2 },
        { id: "A", orientation: "V", row: 2, col: 3, length: 2 },
        { id: "B", orientation: "H", row: 4, col: 2, length: 2 },
      ],
    },
    copy: {
      vi: {
        name: "Màn 2 · Bẫy đường dài của DFS",
        brief: "Bàn chỉ cần 3 bước! Hãy tự giải tối ưu trước, rồi xem DFS sa lầy tới 21 bước như thế nào.",
        dispatchPrompt: "Chọn thuật toán tìm lời giải tối ưu (cost = 3) với ≤ 55 node expanded — tránh bẫy DFS!",
        takeaway: "DFS chỉ mở 23 node nhưng trả về đường dài 21 bước! BFS mở 49 node để bảo đảm tối ưu, còn A* chỉ cần 10 node.",
      },
      en: {
        name: "Level 2 · The DFS Detour Trap",
        brief: "This board needs only 3 moves! Solve it optimally first, then watch DFS wander for 21 moves.",
        dispatchPrompt: "Dispatch an algorithm that finds optimal cost (3) within ≤ 55 expanded nodes — avoid DFS!",
        takeaway: "DFS expands 23 nodes but returns a 21-move path! BFS expands 49 for optimality, while A* needs only 10.",
      },
    },
  },
  {
    id: "L3",
    sourceFile: "medium_01.json",
    costMode: "distance",
    unsolvable: false,
    optimalCost: 11,
    dispatch: {
      requireOptimal: true,
      maxExpanded: 160,
      allowedAlgos: ["BFS", "DFS", "UCS", "ASTAR_H"],
    },
    spec: {
      size: 6,
      target: "X",
      exit: { edge: "right", row: 2 },
      vehicles: [
        { id: "X", orientation: "H", row: 2, col: 0, length: 2 },
        { id: "A", orientation: "V", row: 0, col: 2, length: 3 },
        { id: "B", orientation: "H", row: 3, col: 2, length: 2 },
        { id: "C", orientation: "V", row: 2, col: 4, length: 2 },
        { id: "D", orientation: "H", row: 4, col: 3, length: 3 },
      ],
    },
    copy: {
      vi: {
        name: "Màn 3 · Chi phí khoảng cách (distance) — BFS thua UCS",
        brief: "Trượt k ô tốn k chi phí (EXIT tốn 1). Trượt xa hơn sẽ đắt hơn — liệu ít bước nhất có rẻ nhất không?",
        dispatchPrompt: "Tìm lời giải có tổng chi phí distance thấp nhất (cost = 11) trong ≤ 160 node expanded.",
        takeaway: "BFS chỉ tối ưu số bước (5 bước, cost = 12) nên KHÔNG tối ưu theo distance! UCS và A* đều tìm đúng cost = 11.",
      },
      en: {
        name: "Level 3 · Distance Cost — Why BFS Loses to UCS",
        brief: "Sliding k cells costs k (EXIT costs 1). Fewer moves isn't always cheaper!",
        dispatchPrompt: "Find the true minimum distance cost (11) within ≤ 160 expanded nodes.",
        takeaway: "BFS minimizes step count (5 steps, cost 12) and misses optimal cost 11! UCS and A* both find cost 11.",
      },
    },
  },
  {
    id: "L4",
    sourceFile: "medium_02.json",
    costMode: "vehicle_length",
    unsolvable: false,
    optimalCost: 9,
    dispatch: {
      requireOptimal: true,
      maxExpanded: 220,
      allowedAlgos: ["BFS", "DFS", "UCS", "ASTAR_H", "ASTAR_H0"],
    },
    spec: {
      size: 6,
      target: "X",
      exit: { edge: "right", row: 2 },
      vehicles: [
        { id: "X", orientation: "H", row: 2, col: 1, length: 2 },
        { id: "A", orientation: "V", row: 0, col: 0, length: 2 },
        { id: "B", orientation: "H", row: 0, col: 1, length: 3 },
        { id: "C", orientation: "V", row: 1, col: 3, length: 3 },
        { id: "D", orientation: "H", row: 4, col: 1, length: 3 },
        { id: "E", orientation: "V", row: 3, col: 5, length: 3 },
      ],
    },
    copy: {
      vi: {
        name: "Màn 4 · Trọng tải xe (vehicle_length) & Heuristic Admissible",
        brief: "Trượt xe dài 3 ô (B, C, D, E) tốn 3 điểm, xe dài 2 ô tốn 2 điểm, EXIT tốn 1. Hạn chế dịch xe tải lớn!",
        dispatchPrompt: "Đạt cost tối ưu = 9 trong ngân sách ≤ 220 node expanded (BFS sẽ vượt ngân sách!).",
        takeaway: "BFS mở tới 411 node vì không xét trọng số xe; UCS/A*(h=0) mở 214; A*(h=blocking) vẫn admissible và chỉ mở 64 node!",
      },
      en: {
        name: "Level 4 · Vehicle Length Cost & Admissible Heuristic",
        brief: "Moving a length-3 truck costs 3, length-2 car costs 2, EXIT costs 1. Avoid needless truck moves!",
        dispatchPrompt: "Reach optimal cost 9 within ≤ 220 expanded nodes (BFS blows the budget!).",
        takeaway: "BFS expands 411 nodes ignoring weights; UCS/A*(h=0) expands 214; A*(h=blocking) stays admissible at just 64!",
      },
    },
  },
  {
    id: "L5",
    sourceFile: "hard_04.json",
    costMode: "uniform",
    unsolvable: false,
    optimalCost: 6,
    dispatch: {
      requireOptimal: true,
      maxExpanded: 100,
      allowedAlgos: ["BFS", "DFS", "UCS", "ASTAR_H", "ASTAR_H0"],
    },
    spec: {
      size: 6,
      target: "X",
      exit: { edge: "right", row: 2 },
      vehicles: [
        { id: "X", orientation: "H", row: 2, col: 0, length: 2 },
        { id: "A", orientation: "V", row: 0, col: 0, length: 2 },
        { id: "B", orientation: "H", row: 0, col: 1, length: 3 },
        { id: "C", orientation: "V", row: 0, col: 4, length: 2 },
        { id: "D", orientation: "V", row: 1, col: 2, length: 2 },
        { id: "E", orientation: "V", row: 2, col: 3, length: 3 },
        { id: "F", orientation: "H", row: 3, col: 0, length: 2 },
        { id: "G", orientation: "V", row: 4, col: 0, length: 2 },
        { id: "H", orientation: "H", row: 5, col: 2, length: 2 },
        { id: "I", orientation: "H", row: 4, col: 4, length: 2 },
        { id: "J", orientation: "V", row: 1, col: 5, length: 2 },
      ],
    },
    copy: {
      vi: {
        name: "Màn 5 · Sức mạnh A* (h = 1 + blocking) trên bàn 11 xe",
        brief: "11 xe chen chúc nhưng chỉ cần 6 bước để thoát! Hãy nhìn các xe chắn màu cam đang tăng h(s) như thế nào.",
        dispatchPrompt: "Ngân sách CỰC CHẶT: tối ưu cost = 6 với ≤ 100 node expanded. Chỉ 1 thuật toán làm nổi!",
        takeaway: "BFS, UCS, A*(h=0) đều bùng nổ hàng nghìn node, nhưng A* với blocking_cars_heuristic chỉ mở đúng 46 node để tìm lời giải tối ưu!",
      },
      en: {
        name: "Level 5 · A* Heuristic Power on an 11-Vehicle Jam",
        brief: "11 crowded vehicles, yet solvable in 6 moves! Watch the amber blocking cars drive h(s).",
        dispatchPrompt: "TIGHT BUDGET: optimal cost 6 in ≤ 100 expanded nodes. Only ONE algorithm survives!",
        takeaway: "BFS, UCS, and A*(h=0) explode to thousands of nodes, while A* with blocking_cars_heuristic solves it optimally in just 46!",
      },
    },
  },
  {
    id: "L6",
    sourceFile: "unsolvable_01.json",
    costMode: "uniform",
    unsolvable: true,
    optimalCost: 0,
    dispatch: {
      requireOptimal: false,
      expectUnsolvable: true,
      maxExpanded: 20,
      allowedAlgos: ["BFS", "DFS", "UCS", "ASTAR_H"],
    },
    spec: {
      size: 6,
      target: "X",
      exit: { edge: "right", row: 2 },
      vehicles: [
        { id: "X", orientation: "H", row: 2, col: 0, length: 2 },
        { id: "A", orientation: "H", row: 2, col: 3, length: 2 },
      ],
    },
    copy: {
      vi: {
        name: "Màn 6 · Không gian trạng thái bế tắc (UNSOLVABLE)",
        brief: "Quan sát xe A nằm ngang ngay trước mũi X trên cùng hàng 2. Thử trượt rồi bấm \"Báo bế tắc (UNSOLVABLE)\" khi bạn chắc chắn!",
        dispatchPrompt: "Chạy bất kỳ thuật toán tìm kiếm nào để chứng minh toàn bộ không gian trạng thái đều không có Goal.",
        takeaway: "Cả 4 thuật toán đều duyệt cạn toàn bộ 6 trạng thái khả dĩ và trả về UNSOLVABLE — minh họa tính đầy đủ (completeness).",
      },
      en: {
        name: "Level 6 · Unsolvable State Space",
        brief: "Notice horizontal car A sitting right in front of X on row 2. Test moves, then declare UNSOLVABLE!",
        dispatchPrompt: "Dispatch any complete solver to exhaust all reachable states and prove UNSOLVABLE.",
        takeaway: "All 4 solvers exhaust the entire 6-state reachable space and return UNSOLVABLE — demonstrating completeness.",
      },
    },
  },
];
