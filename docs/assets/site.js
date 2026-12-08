(function () {
  "use strict";

  const STORAGE_KEY = "pl7008-theme";
  const DOWNLOAD_FILE_EXT_RE = /\.(?:csv|docx?|pdf|pptx?|xlsx?|zip)$/i;

  function normalizeMode(value) {
    return value === "light" || value === "dark" || value === "system"
      ? value
      : "system";
  }

  function getNextMode(mode, osDark) {
    const current = normalizeMode(mode);
    if (osDark) {
      if (current === "system") return "light";
      if (current === "light") return "dark";
      return "system";
    }
    if (current === "system") return "dark";
    if (current === "dark") return "light";
    return "system";
  }

  function resolveEffectiveTheme(mode, osDark) {
    const current = normalizeMode(mode);
    return current === "system" ? (osDark ? "dark" : "light") : current;
  }

  function getThemeStrings(language) {
    let strings;
    if (language === "zh-Hant") {
      strings = {
        names: { system: "自動", light: "淺色", dark: "深色" },
        ariaLabel: (current, next) =>
          `主題：${strings.names[normalizeMode(current)]}，切換為${strings.names[normalizeMode(next)]}`,
        changed: (current) =>
          `主題已切換為${strings.names[normalizeMode(current)]}`,
      };
    } else if (language === "zh-Hans") {
      strings = {
        names: { system: "自动", light: "浅色", dark: "深色" },
        ariaLabel: (current, next) =>
          `主题：${strings.names[normalizeMode(current)]}，切换为${strings.names[normalizeMode(next)]}`,
        changed: (current) =>
          `主题已切换为${strings.names[normalizeMode(current)]}`,
      };
    } else {
      strings = {
        names: { system: "Auto", light: "Light", dark: "Dark" },
        ariaLabel: (current, next) =>
          `Theme: ${strings.names[normalizeMode(current)]}. Switch to ${strings.names[normalizeMode(next)]}.`,
        changed: (current) =>
          `Theme changed to ${strings.names[normalizeMode(current)]}`,
      };
    }
    return strings;
  }

  function readStoredMode(storage) {
    if (!storage || typeof storage.getItem !== "function") return "system";
    try {
      return normalizeMode(storage.getItem(STORAGE_KEY));
    } catch (_error) {
      return "system";
    }
  }

  function saveStoredMode(storage, mode) {
    if (!storage) return;
    const normalized = normalizeMode(mode);
    try {
      if (normalized === "system") {
        if (typeof storage.removeItem === "function") storage.removeItem(STORAGE_KEY);
      } else if (typeof storage.setItem === "function") {
        storage.setItem(STORAGE_KEY, normalized);
      }
    } catch (_error) {
      // The in-memory mode remains usable when browser storage is blocked.
    }
  }

  function applyTheme(root, themeColor, mode, osDark) {
    const normalized = normalizeMode(mode);
    const effectiveTheme = resolveEffectiveTheme(normalized, osDark);
    if (root && root.dataset) {
      root.dataset.themeMode = normalized;
      if (normalized === "system") {
        delete root.dataset.theme;
      } else {
        root.dataset.theme = normalized;
      }
    }
    if (themeColor) {
      themeColor.content = effectiveTheme === "dark" ? "#111827" : "#ffffff";
    }
  }

  function initThemeToggle(win, doc) {
    if (!win || !doc || !doc.documentElement) return;
    const root = doc.documentElement;
    const button = doc.getElementById("theme-toggle");
    if (!button) return;

    const themeColor = doc.getElementById("theme-color-meta");
    const status = doc.getElementById("theme-status");
    const strings = getThemeStrings(root.lang);
    const media = win.matchMedia("(prefers-color-scheme: dark)");
    let storage = null;
    try {
      storage = win.localStorage;
    } catch (_error) {
      storage = null;
    }
    let mode = readStoredMode(storage);

    function render(announce) {
      applyTheme(root, themeColor, mode, media.matches);
      const nextMode = getNextMode(mode, media.matches);
      button.setAttribute("aria-label", strings.ariaLabel(mode, nextMode));
      if (announce && status) status.textContent = strings.changed(mode);
    }

    button.addEventListener("click", () => {
      mode = getNextMode(mode, media.matches);
      saveStoredMode(storage, mode);
      render(true);
    });
    if (typeof media.addEventListener === "function") {
      media.addEventListener("change", () => render(false));
    } else if (typeof media.addListener === "function") {
      media.addListener(() => render(false));
    }
    if (typeof win.addEventListener === "function") {
      win.addEventListener("storage", (event) => {
        if (!event || (event.key !== STORAGE_KEY && event.key !== null)) return;
        mode = event.key === null || event.newValue === undefined
          ? readStoredMode(storage)
          : normalizeMode(event.newValue);
        render(false);
      });
      win.addEventListener("pageshow", (event) => {
        if (!event || !event.persisted) return;
        mode = readStoredMode(storage);
        render(false);
      });
    }
    render(false);
  }

  function copyWithTextarea(text, doc) {
    return new Promise((resolve, reject) => {
      const activeElement = doc.activeElement;
      const textarea = doc.createElement("textarea");
      try {
        textarea.value = text;
        textarea.style.position = "fixed";
        textarea.style.opacity = "0";
        textarea.style.top = "-1000px";
        textarea.setAttribute("readonly", "");
        doc.body.appendChild(textarea);
        textarea.focus();
        textarea.select();
        const copied = doc.execCommand("copy");
        if (!copied) throw new Error("copy failed");
        resolve();
      } catch (error) {
        reject(error);
      } finally {
        if (textarea && textarea.parentNode) textarea.parentNode.removeChild(textarea);
        if (activeElement && typeof activeElement.focus === "function") {
          activeElement.focus();
        }
      }
    });
  }

  function copyText(text, win, doc) {
    const nav = win && win.navigator;
    if (!nav || !nav.clipboard || typeof nav.clipboard.writeText !== "function") {
      return copyWithTextarea(text, doc);
    }
    try {
      return Promise.resolve(nav.clipboard.writeText(text)).catch(() =>
        copyWithTextarea(text, doc));
    } catch (_error) {
      return copyWithTextarea(text, doc);
    }
  }

  function normalizeCopyText(text) {
    return String(text).replace(/\r\n?/g, "\n").replace(/\n$/, "");
  }

  function ensureCopyStatus(doc) {
    let status = doc.getElementById("copy-status");
    if (status) return status;
    status = doc.createElement("div");
    status.id = "copy-status";
    status.className = "sr-only";
    status.setAttribute("role", "status");
    status.setAttribute("aria-live", "polite");
    status.setAttribute("aria-atomic", "true");
    doc.body.appendChild(status);
    return status;
  }

  function announceCopyStatus(message, win, doc) {
    const status = ensureCopyStatus(doc);
    status.textContent = "";
    win.setTimeout(() => {
      status.textContent = message;
    }, 0);
  }

  function createCopyButton(getText, extraClass, win, doc) {
    const button = doc.createElement("button");
    let resetTimer;
    button.type = "button";
    button.className = extraClass ? `copy-btn ${extraClass}` : "copy-btn";
    button.textContent = "Copy";
    button.setAttribute("aria-label", "Copy prompt");
    button.addEventListener("click", () => {
      let copying;
      try {
        copying = copyText(getText(), win, doc);
      } catch (error) {
        copying = Promise.reject(error);
      }
      copying
        .then(() => {
          button.textContent = "Copied";
          announceCopyStatus("Prompt copied", win, doc);
        })
        .catch(() => {
          button.textContent = "Failed";
          announceCopyStatus("Copy failed", win, doc);
        })
        .then(() => {
          win.clearTimeout(resetTimer);
          resetTimer = win.setTimeout(() => {
            button.textContent = "Copy";
          }, 1200);
        });
    });
    return button;
  }

  function addCopyButtons(win, doc) {
    doc.querySelectorAll(".language-text pre").forEach((pre) => {
      if (pre.querySelector(".copy-btn")) return;
      pre.classList.add("copy-enabled");
      const code = pre.querySelector("code");
      const initialText = pre.innerText;
      pre.appendChild(createCopyButton(
        () => normalizeCopyText(code ? code.innerText : initialText),
        "",
        win,
        doc,
      ));
    });
  }

  function headerRowFor(table) {
    if (table.tHead && table.tHead.rows.length) return table.tHead.rows[0];
    if (table.rows.length < 2) return null;
    const row = table.rows[0];
    return Array.from(row.cells).every((cell) => cell.tagName === "TH")
      ? row
      : null;
  }

  function tableHasSpans(table) {
    return Array.from(table.querySelectorAll("th, td")).some(
      (cell) => cell.colSpan !== 1 || cell.rowSpan !== 1,
    );
  }

  function normalizedTableText(element) {
    return element.textContent.replace(/\s+/g, " ").trim().toLowerCase();
  }

  function precedingSectionHeading(table, doc) {
    let preceding = null;
    doc.querySelectorAll(".markdown-body h2").forEach((heading) => {
      if (
        heading.compareDocumentPosition
        && heading.compareDocumentPosition(table) & 4
      ) {
        preceding = heading;
      }
    });
    return preceding;
  }

  function isRetailRegressionPromptTable(table, win, doc) {
    const pathname = ((win.location && win.location.pathname) || "")
      .replace(/\/index\.html$/, "")
      .replace(/\/+$/, "");
    const retailRegressionPath = "/retail/copilot-03-workflow-automation/en";
    if (!pathname.endsWith(retailRegressionPath)) return false;
    const heading = precedingSectionHeading(table, doc);
    if (!heading) return false;
    return heading.id === "exercise-4---run-cumulative-regression-checks"
      || normalizedTableText(heading)
        === "exercise 4 - run cumulative regression checks";
  }

  function singlePromptCode(cell) {
    if (cell.querySelector(".copy-btn")) return null;
    let code = null;
    for (const node of cell.childNodes) {
      if (node.nodeType === 3) {
        if (node.nodeValue.trim()) return null;
      } else if (
        node.nodeType === 1
        && node.tagName === "CODE"
        && code === null
      ) {
        code = node;
      } else {
        return null;
      }
    }
    return code && normalizeCopyText(code.textContent).trim() ? code : null;
  }

  function addTablePromptCopyButtons(win, doc) {
    const promptHeaders = [
      "prompt",
      "提示",
      "user prompt",
      "user question",
      "exact question",
      "conversation",
    ];
    doc.querySelectorAll(".markdown-body table").forEach((table) => {
      if (tableHasSpans(table)) return;
      const headerRow = headerRowFor(table);
      if (!headerRow) return;
      const retailRegression = isRetailRegressionPromptTable(table, win, doc);
      const promptColumns = [];
      Array.from(headerRow.cells).forEach((headerCell, index) => {
        const header = normalizedTableText(headerCell);
        if (
          promptHeaders.includes(header)
          || (retailRegression && header === "check")
        ) {
          promptColumns.push(index);
        }
      });
      if (!promptColumns.length) return;
      Array.from(table.rows).forEach((row) => {
        if (row === headerRow || row.cells.length !== headerRow.cells.length) {
          return;
        }
        promptColumns.forEach((columnIndex) => {
          const cell = row.cells[columnIndex];
          if (!cell || cell.tagName !== "TD") return;
          const code = singlePromptCode(cell);
          if (!code) return;
          const wrapper = doc.createElement("div");
          wrapper.className = "prompt-cell-wrap";
          wrapper.appendChild(code);
          wrapper.appendChild(createCopyButton(
            () => normalizeCopyText(code.textContent),
            "table-copy-btn",
            win,
            doc,
          ));
          cell.classList.add("prompt-copy-cell");
          cell.textContent = "";
          cell.appendChild(wrapper);
        });
      });
    });
  }

  function enhanceCallouts(doc) {
    const calloutTypes = ["NOTE", "TIP", "IMPORTANT", "WARNING", "CAUTION"];
    const pattern = new RegExp(`^\\s*\\[!(${calloutTypes.join("|")})\\]\\s*`, "i");
    doc.querySelectorAll(".markdown-body blockquote").forEach((blockquote) => {
      const firstParagraph = blockquote.querySelector("p");
      if (!firstParagraph) return;
      const text = firstParagraph.textContent.trim();
      const match = text.match(pattern);
      if (!match) return;

      const type = match[1].toLowerCase();
      firstParagraph.innerHTML = firstParagraph.innerHTML.replace(pattern, "");

      const wrapper = doc.createElement("div");
      wrapper.className = `callout callout-${type}`;
      const title = doc.createElement("div");
      title.className = "callout-title";
      title.textContent = match[1].toUpperCase();
      wrapper.appendChild(title);

      while (blockquote.firstChild) {
        wrapper.appendChild(blockquote.firstChild);
      }
      blockquote.replaceWith(wrapper);
    });
  }

  function enhanceFileDownloadLinks(win, doc) {
    doc.querySelectorAll(".markdown-body a[href]").forEach((anchor) => {
      const href = (anchor.getAttribute("href") || "").trim();
      if (!href || href.startsWith("#")) return;

      let url;
      try {
        url = new win.URL(href, win.location.href);
      } catch (_error) {
        return;
      }
      if (!["http:", "https:", "file:"].includes(url.protocol)) return;

      let pathname = url.pathname;
      try {
        pathname = decodeURIComponent(pathname);
      } catch (_error) {
        // Keep the browser-normalized path when percent-decoding fails.
      }
      if (!DOWNLOAD_FILE_EXT_RE.test(pathname)) return;

      anchor.setAttribute("target", "_blank");
      anchor.removeAttribute("download");

      const seenRel = new Set();
      const relTokens = (anchor.getAttribute("rel") || "")
        .split(/\s+/)
        .filter((token) => {
          const key = token.toLowerCase();
          if (!token || seenRel.has(key)) return false;
          seenRel.add(key);
          return true;
        });
      for (const token of ["noopener", "noreferrer"]) {
        if (!seenRel.has(token)) {
          relTokens.push(token);
          seenRel.add(token);
        }
      }
      anchor.setAttribute("rel", relTokens.join(" "));
    });
  }

  function enhanceDoneCells(doc) {
    doc.querySelectorAll(".markdown-body table td").forEach((cell) => {
      const raw = cell.textContent.trim().toLowerCase();
      if (raw === "[ ]") {
        cell.innerHTML = '<span class="todo-box" role="img" aria-label="not checked"></span>';
      } else if (raw === "[x]" || raw === "[✓]") {
        cell.innerHTML = '<span class="todo-box done" role="img" aria-label="checked"></span>';
      }
    });
  }

  function runSafely(win, label, operation) {
    try {
      operation();
    } catch (error) {
      if (win.console && typeof win.console.error === "function") {
        win.console.error(`PL-7008 Pages: ${label}`, error);
      }
    }
  }

  function initializePage(win, doc) {
    runSafely(win, "theme toggle initialization failed", () =>
      initThemeToggle(win, doc));
    runSafely(win, "copy status initialization failed", () =>
      ensureCopyStatus(doc));
    runSafely(win, "copy button enhancement failed", () =>
      addCopyButtons(win, doc));
    runSafely(win, "file download link enhancement failed", () =>
      enhanceFileDownloadLinks(win, doc));
    runSafely(win, "table prompt Copy enhancement failed", () =>
      addTablePromptCopyButtons(win, doc));
    runSafely(win, "callout enhancement failed", () =>
      enhanceCallouts(doc));
    runSafely(win, "todo enhancement failed", () =>
      enhanceDoneCells(doc));
  }

  function boot(win, doc) {
    const initialize = () => initializePage(win, doc);
    if (doc.readyState === "loading") {
      doc.addEventListener("DOMContentLoaded", initialize, { once: true });
    } else {
      initialize();
    }
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      addCopyButtons,
      addTablePromptCopyButtons,
      applyTheme,
      boot,
      copyText,
      ensureCopyStatus,
      enhanceCallouts,
      enhanceDoneCells,
      enhanceFileDownloadLinks,
      getNextMode,
      getThemeStrings,
      initThemeToggle,
      normalizeCopyText,
      normalizeMode,
      readStoredMode,
      resolveEffectiveTheme,
      saveStoredMode,
      singlePromptCode,
      tableHasSpans,
    };
  }

  if (typeof window !== "undefined" && typeof document !== "undefined") {
    boot(window, document);
  }
})();
