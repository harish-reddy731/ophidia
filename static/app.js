(() => {
  const STORAGE_CODE_PREFIX = "pyforge_code_";
  const STORAGE_SOLVED = "pyforge_solved_ids";
  const STORAGE_PLAYGROUND = "pyforge_playground_code";

  const PRESETS = [
    {
      title: "Hello & List Comprehensions",
      desc: "Quick Python 3.12 warm-up with f-strings and squares.",
      stdin: "",
      code: `name = "Ophidia"\nsquares = [x ** 2 for x in range(1, 8)]\nprint(f"Welcome to {name}!")\nprint("Squares:", squares)\n`,
    },
    {
      title: "Standard Input (stdin)",
      desc: "Read lines from stdin and compute summary stats.",
      stdin: "10\n25\n42\n8\n",
      code: `import sys\n\nnums = [int(line.strip()) for line in sys.stdin if line.strip()]\nprint(f"Count: {len(nums)}, Sum: {sum(nums)}, Max: {max(nums)}")\n`,
    },
    {
      title: "Fibonacci Generator",
      desc: "Yield Fibonacci numbers lazily using a generator.",
      stdin: "",
      code: `def fib(limit: int):\n    a, b = 0, 1\n    for _ in range(limit):\n        yield a\n        a, b = b, a + b\n\nprint(list(fib(12)))\n`,
    },
    {
      title: "QuickSort",
      desc: "Concise recursive QuickSort implementation.",
      stdin: "",
      code: `def quicksort(arr):\n    if len(arr) <= 1:\n        return arr\n    pivot = arr[len(arr) // 2]\n    left = [x for x in arr if x < pivot]\n    mid = [x for x in arr if x == pivot]\n    right = [x for x in arr if x > pivot]\n    return quicksort(left) + mid + quicksort(right)\n\ndata = [34, 7, 23, 32, 5, 62, 12]\nprint("Sorted:", quicksort(data))\n`,
    },
  ];

  const state = {
    mode: "challenges",
    challenges: [],
    currentChallenge: null,
    difficultyFilter: "All",
    solvedIds: new Set(JSON.parse(localStorage.getItem(STORAGE_SOLVED) || "[]")),
    running: false,
  };

  // DOM Elements
  const el = {
    tabChallenges: document.getElementById("tab-challenges"),
    tabPlayground: document.getElementById("tab-playground"),
    challengesPanel: document.getElementById("challenges-panel"),
    playgroundPanel: document.getElementById("playground-panel"),
    solvedBadge: document.getElementById("solved-badge"),
    pythonVersion: document.getElementById("python-version"),
    filterBtns: document.querySelectorAll(".filter-btn"),
    challengeSelect: document.getElementById("challenge-select"),
    challengeList: document.getElementById("challenge-list"),
    problemTitle: document.getElementById("problem-title"),
    problemDifficulty: document.getElementById("problem-difficulty"),
    problemTags: document.getElementById("problem-tags"),
    problemDescription: document.getElementById("problem-description"),
    problemExamples: document.getElementById("problem-examples"),
    problemConstraints: document.getElementById("problem-constraints"),
    problemHints: document.getElementById("problem-hints"),
    presetList: document.getElementById("preset-list"),
    playgroundStdin: document.getElementById("playground-stdin"),
    editorFilename: document.getElementById("editor-filename"),
    codeEditor: document.getElementById("code-editor"),
    lineNumbers: document.getElementById("line-numbers"),
    btnReset: document.getElementById("btn-reset"),
    btnCopy: document.getElementById("btn-copy"),
    btnRun: document.getElementById("btn-run"),
    btnSubmit: document.getElementById("btn-submit"),
    execMeta: document.getElementById("exec-meta"),
    consoleBody: document.getElementById("console-body"),
  };

  function escapeHtml(text) {
    return String(text)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function formatInlineCode(text) {
    return escapeHtml(text).replace(/`([^`]+)`/g, "<code>$1</code>");
  }

  function updateLineNumbers() {
    const lines = el.codeEditor.value.split("\n").length;
    const nums = [];
    for (let i = 1; i <= lines; i += 1) {
      nums.push(i);
    }
    el.lineNumbers.textContent = nums.join("\n");
  }

  function updateSolvedBadge() {
    el.solvedBadge.textContent = `${state.solvedIds.size} / ${state.challenges.length} Solved`;
  }

  function saveCurrentCode() {
    if (state.mode === "challenges" && state.currentChallenge) {
      localStorage.setItem(STORAGE_CODE_PREFIX + state.currentChallenge.id, el.codeEditor.value);
    } else if (state.mode === "playground") {
      localStorage.setItem(STORAGE_PLAYGROUND, el.codeEditor.value);
    }
  }

  function setEditorValue(code) {
    el.codeEditor.value = code;
    updateLineNumbers();
  }

  function renderChallengeSelectors() {
    const filtered = state.challenges.filter(
      (c) => state.difficultyFilter === "All" || c.difficulty === state.difficultyFilter
    );

    el.challengeSelect.innerHTML = filtered
      .map((c) => {
        const mark = state.solvedIds.has(c.id) ? "✓ " : "";
        return `<option value="${escapeHtml(c.id)}">${mark}${escapeHtml(c.title)} (${escapeHtml(c.difficulty)})</option>`;
      })
      .join("");

    if (state.currentChallenge && filtered.some((c) => c.id === state.currentChallenge.id)) {
      el.challengeSelect.value = state.currentChallenge.id;
    }

    el.challengeList.innerHTML = filtered
      .map((c) => {
        const active = state.currentChallenge && c.id === state.currentChallenge.id ? "active" : "";
        const solved = state.solvedIds.has(c.id) ? '<span class="check">✓</span>' : "";
        return `<button class="challenge-chip ${active}" data-id="${escapeHtml(c.id)}">${solved}${escapeHtml(c.title)}</button>`;
      })
      .join("");

    el.challengeList.querySelectorAll(".challenge-chip").forEach((btn) => {
      btn.addEventListener("click", () => loadChallenge(btn.dataset.id));
    });
  }

  function renderProblem(challenge) {
    el.problemTitle.textContent = challenge.title;
    el.problemDifficulty.textContent = challenge.difficulty;
    el.problemDifficulty.className = `diff-badge diff-${challenge.difficulty}`;
    el.problemTags.innerHTML = challenge.tags
      .map((t) => `<span class="tag">${escapeHtml(t)}</span>`)
      .join("");

    el.problemDescription.innerHTML = formatInlineCode(challenge.description);

    el.problemExamples.innerHTML =
      `<h2 class="section-heading">Examples</h2>` +
      challenge.examples
        .map(
          (ex, idx) => `
          <div class="example-card">
            <div class="example-row"><span class="example-label">Example ${idx + 1}:</span></div>
            <div class="example-row"><span class="example-label">Input:</span> ${escapeHtml(ex.input)}</div>
            <div class="example-row"><span class="example-label">Output:</span> ${escapeHtml(ex.output)}</div>
            ${ex.explanation ? `<div class="example-row"><span class="example-label">Explanation:</span> ${escapeHtml(ex.explanation)}</div>` : ""}
          </div>`
        )
        .join("");

    el.problemConstraints.innerHTML =
      `<h2 class="section-heading">Constraints</h2><ul class="constraint-list">` +
      challenge.constraints.map((c) => `<li>${formatInlineCode(c)}</li>`).join("") +
      `</ul>`;

    if (challenge.hints && challenge.hints.length > 0) {
      el.problemHints.innerHTML =
        `<h2 class="section-heading">Hints</h2>` +
        challenge.hints
          .map(
            (h, i) => `
            <div>
              <button class="hint-toggle" data-hint="${i}">Show Hint ${i + 1}</button>
              <div class="hint-body hidden" id="hint-body-${i}">${formatInlineCode(h)}</div>
            </div>`
          )
          .join("");

      el.problemHints.querySelectorAll(".hint-toggle").forEach((btn) => {
        btn.addEventListener("click", () => {
          const body = document.getElementById(`hint-body-${btn.dataset.hint}`);
          const isHidden = body.classList.toggle("hidden");
          btn.textContent = `${isHidden ? "Show" : "Hide"} Hint ${Number(btn.dataset.hint) + 1}`;
        });
      });
    } else {
      el.problemHints.innerHTML = "";
    }
  }

  async function loadChallenge(challengeId) {
    const res = await fetch(`/api/challenges/${encodeURIComponent(challengeId)}`);
    if (!res.ok) return;
    const challenge = await res.json();
    state.currentChallenge = challenge;

    renderChallengeSelectors();
    renderProblem(challenge);

    const saved = localStorage.getItem(STORAGE_CODE_PREFIX + challenge.id);
    setEditorValue(saved !== null ? saved : challenge.starter_code);
    el.editorFilename.textContent = `${challenge.id.replace(/-/g, "_")}.py`;
    el.execMeta.textContent = `${challenge.total_tests} tests`;
    el.consoleBody.innerHTML = `<div class="console-empty">Click <strong>Run Samples</strong> (<code>Ctrl+Enter</code>) or <strong>Submit</strong> (<code>Ctrl+Shift+Enter</code>) to test your solution.</div>`;
  }

  function renderPresets() {
    el.presetList.innerHTML = PRESETS.map(
      (p, idx) => `
      <button class="preset-btn" data-preset="${idx}">
        <div class="preset-title">${escapeHtml(p.title)}</div>
        <div class="preset-desc">${escapeHtml(p.desc)}</div>
      </button>`
    ).join("");

    el.presetList.querySelectorAll(".preset-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const preset = PRESETS[Number(btn.dataset.preset)];
        setEditorValue(preset.code);
        el.playgroundStdin.value = preset.stdin;
        saveCurrentCode();
      });
    });
  }

  function switchMode(mode) {
    if (state.mode === mode) return;
    saveCurrentCode();
    state.mode = mode;

    const isChallenges = mode === "challenges";
    el.tabChallenges.classList.toggle("active", isChallenges);
    el.tabChallenges.setAttribute("aria-selected", String(isChallenges));
    el.tabPlayground.classList.toggle("active", !isChallenges);
    el.tabPlayground.setAttribute("aria-selected", String(!isChallenges));

    el.challengesPanel.classList.toggle("hidden", !isChallenges);
    el.playgroundPanel.classList.toggle("hidden", isChallenges);

    el.btnSubmit.classList.toggle("hidden", !isChallenges);
    el.btnReset.classList.toggle("hidden", !isChallenges);
    el.btnRun.textContent = isChallenges ? "Run Samples" : "Run Code";
    el.btnRun.className = isChallenges ? "btn btn-secondary" : "btn btn-primary";

    if (isChallenges) {
      if (state.currentChallenge) {
        const saved = localStorage.getItem(STORAGE_CODE_PREFIX + state.currentChallenge.id);
        setEditorValue(saved !== null ? saved : state.currentChallenge.starter_code);
        el.editorFilename.textContent = `${state.currentChallenge.id.replace(/-/g, "_")}.py`;
      }
    } else {
      const saved = localStorage.getItem(STORAGE_PLAYGROUND);
      setEditorValue(saved !== null ? saved : PRESETS[0].code);
      el.editorFilename.textContent = "playground.py";
      el.execMeta.textContent = "Ready";
      el.consoleBody.innerHTML = `<div class="console-empty">Press <strong>Run Code</strong> (<code>Ctrl+Enter</code>) to execute Python in an isolated subprocess.</div>`;
    }
  }

  function setRunning(isRunning) {
    state.running = isRunning;
    el.btnRun.disabled = isRunning;
    el.btnSubmit.disabled = isRunning;
    if (isRunning) {
      el.execMeta.textContent = "Running...";
    }
  }

  function renderChallengeResult(data, isSubmit) {
    el.execMeta.textContent = `${data.passed_count}/${data.total_count} passed • ${data.duration_ms} ms`;

    if (data.error) {
      el.consoleBody.innerHTML = `
        <div class="status-banner status-failed">
          <span>${escapeHtml(data.status.replace(/_/g, " ").toUpperCase())}</span>
          <span>${data.duration_ms} ms</span>
        </div>
        <pre class="output-block output-error">${escapeHtml(data.error)}</pre>
      `;
      return;
    }

    const allPassed = data.status === "passed";
    if (isSubmit && allPassed && state.currentChallenge) {
      state.solvedIds.add(state.currentChallenge.id);
      localStorage.setItem(STORAGE_SOLVED, JSON.stringify(Array.from(state.solvedIds)));
      updateSolvedBadge();
      renderChallengeSelectors();
    }

    const bannerTitle = allPassed
      ? isSubmit
        ? "Accepted — All Test Cases Passed!"
        : "Sample Tests Passed!"
      : `${data.passed_count} / ${data.total_count} Tests Passed`;

    const cards = (data.results || [])
      .map((r) => {
        const statusClass = r.passed ? "test-pass" : "test-fail";
        const statusLabel = r.passed ? "PASS" : "FAIL";
        const label = r.description ? `Test ${r.index}: ${r.description}` : `Test ${r.index}`;

        let body = "";
        if (r.hidden) {
          body = `<div class="test-detail">${r.passed ? "Hidden test case passed." : "Hidden test case failed."}</div>`;
          if (r.error) {
            body += `<pre class="output-block output-error">${escapeHtml(r.error)}</pre>`;
          }
        } else {
          body = `
            <div class="test-detail">Input:    ${escapeHtml(JSON.stringify(r.args))}</div>
            <div class="test-detail">Expected: ${escapeHtml(JSON.stringify(r.expected))}</div>
            <div class="test-detail">Actual:   ${escapeHtml(JSON.stringify(r.actual))}</div>
          `;
          if (r.stdout) {
            body += `<div class="test-detail">Stdout:   ${escapeHtml(r.stdout)}</div>`;
          }
          if (r.error) {
            body += `<pre class="output-block output-error">${escapeHtml(r.error)}</pre>`;
          }
        }

        return `
          <div class="test-card">
            <div class="test-card-header">
              <span>${escapeHtml(label)}</span>
              <span class="${statusClass}">${statusLabel} (${r.duration_ms} ms)</span>
            </div>
            ${body}
          </div>
        `;
      })
      .join("");

    el.consoleBody.innerHTML = `
      <div class="status-banner ${allPassed ? "status-passed" : "status-failed"}">
        <span>${escapeHtml(bannerTitle)}</span>
        <span>${data.duration_ms} ms</span>
      </div>
      ${cards}
    `;
  }

  function renderPlaygroundResult(data) {
    el.execMeta.textContent = `Exit ${data.exit_code} • ${data.duration_ms} ms`;

    const ok = data.status === "ok";
    const banner = `
      <div class="status-banner ${ok ? "status-passed" : "status-failed"}">
        <span>${ok ? "Execution Finished" : data.status.toUpperCase()}</span>
        <span>${data.duration_ms} ms</span>
      </div>
    `;

    let blocks = "";
    if (data.stdout) {
      blocks += `<pre class="output-block">${escapeHtml(data.stdout)}</pre>`;
    }
    if (data.stderr) {
      blocks += `<pre class="output-block output-error">${escapeHtml(data.stderr)}</pre>`;
    }
    if (!data.stdout && !data.stderr) {
      blocks += `<div class="console-empty">Program exited with no output.</div>`;
    }

    el.consoleBody.innerHTML = banner + blocks;
  }

  async function execute(isSubmit = false) {
    if (state.running) return;
    saveCurrentCode();
    setRunning(true);

    try {
      if (state.mode === "challenges" && state.currentChallenge) {
        const endpoint = isSubmit ? "submit" : "run";
        const res = await fetch(
          `/api/challenges/${encodeURIComponent(state.currentChallenge.id)}/${endpoint}`,
          {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ code: el.codeEditor.value }),
          }
        );
        const data = await res.json();
        renderChallengeResult(data, isSubmit);
      } else {
        const res = await fetch("/api/playground/run", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            code: el.codeEditor.value,
            stdin: el.playgroundStdin.value,
          }),
        });
        const data = await res.json();
        renderPlaygroundResult(data);
      }
    } catch (err) {
      el.consoleBody.innerHTML = `<pre class="output-block output-error">Request failed: ${escapeHtml(err.message)}</pre>`;
    } finally {
      setRunning(false);
    }
  }

  // Editor keyboard enhancements
  el.codeEditor.addEventListener("input", () => {
    updateLineNumbers();
    saveCurrentCode();
  });

  el.codeEditor.addEventListener("scroll", () => {
    el.lineNumbers.scrollTop = el.codeEditor.scrollTop;
  });

  el.codeEditor.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      e.preventDefault();
      execute(e.shiftKey && state.mode === "challenges");
      return;
    }

    if (e.key === "Tab") {
      e.preventDefault();
      const start = el.codeEditor.selectionStart;
      const end = el.codeEditor.selectionEnd;
      const value = el.codeEditor.value;

      if (e.shiftKey) {
        const lineStart = value.lastIndexOf("\n", start - 1) + 1;
        if (value.slice(lineStart, lineStart + 4) === "    ") {
          el.codeEditor.value = value.slice(0, lineStart) + value.slice(lineStart + 4);
          el.codeEditor.selectionStart = Math.max(lineStart, start - 4);
          el.codeEditor.selectionEnd = Math.max(lineStart, end - 4);
        }
      } else {
        el.codeEditor.value = value.slice(0, start) + "    " + value.slice(end);
        el.codeEditor.selectionStart = el.codeEditor.selectionEnd = start + 4;
      }
      updateLineNumbers();
      saveCurrentCode();
    }
  });

  // Event listeners
  el.tabChallenges.addEventListener("click", () => switchMode("challenges"));
  el.tabPlayground.addEventListener("click", () => switchMode("playground"));
  el.btnRun.addEventListener("click", () => execute(false));
  el.btnSubmit.addEventListener("click", () => execute(true));

  el.btnReset.addEventListener("click", () => {
    if (state.mode === "challenges" && state.currentChallenge) {
      setEditorValue(state.currentChallenge.starter_code);
      saveCurrentCode();
    }
  });

  el.btnCopy.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(el.codeEditor.value);
      const prev = el.btnCopy.textContent;
      el.btnCopy.textContent = "Copied!";
      setTimeout(() => {
        el.btnCopy.textContent = prev;
      }, 1200);
    } catch {
      // Ignore clipboard errors in restricted contexts
    }
  });

  el.challengeSelect.addEventListener("change", (e) => {
    loadChallenge(e.target.value);
  });

  el.filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      el.filterBtns.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.difficultyFilter = btn.dataset.diff;
      renderChallengeSelectors();
    });
  });

  async function init() {
    renderPresets();
    const [healthRes, listRes] = await Promise.all([
      fetch("/api/health"),
      fetch("/api/challenges"),
    ]);

    if (healthRes.ok) {
      const h = await healthRes.json();
      el.pythonVersion.textContent = `Python ${h.python_version}`;
    }

    if (listRes.ok) {
      const data = await listRes.json();
      state.challenges = data.challenges || [];
      updateSolvedBadge();
      if (state.challenges.length > 0) {
        await loadChallenge(state.challenges[0].id);
      }
    }
  }

  init();
})();
