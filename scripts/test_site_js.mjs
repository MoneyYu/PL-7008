import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import test from "node:test";
import vm from "node:vm";

const require = createRequire(import.meta.url);
const layoutSource = readFileSync(
  new URL("../docs/_layouts/default.html", import.meta.url),
  "utf8",
);
const stylesheetSource = readFileSync(
  new URL("../docs/assets/site.css", import.meta.url),
  "utf8",
);
const {
  addCopyButtons,
  addTablePromptCopyButtons,
  applyTheme,
  copyText,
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
} = require("../docs/assets/site.js");

test("normalizes saved theme modes to system, light, or dark", () => {
  assert.equal(normalizeMode(null), "system");
  assert.equal(normalizeMode(""), "system");
  assert.equal(normalizeMode("system"), "system");
  assert.equal(normalizeMode("light"), "light");
  assert.equal(normalizeMode("dark"), "dark");
  assert.equal(normalizeMode("sepia"), "system");
});

test("cycles from the system preference to the opposite theme first", () => {
  assert.equal(getNextMode("system", false), "dark");
  assert.equal(getNextMode("dark", false), "light");
  assert.equal(getNextMode("light", false), "system");
  assert.equal(getNextMode("system", true), "light");
  assert.equal(getNextMode("light", true), "dark");
  assert.equal(getNextMode("dark", true), "system");
});

test("resolves system mode from the OS and preserves manual themes", () => {
  assert.equal(resolveEffectiveTheme("system", false), "light");
  assert.equal(resolveEffectiveTheme("system", true), "dark");
  assert.equal(resolveEffectiveTheme("light", true), "light");
  assert.equal(resolveEffectiveTheme("dark", false), "dark");
});

test("returns localized theme labels and status text", () => {
  const english = getThemeStrings("en");
  assert.deepEqual(english.names, {
    system: "Auto",
    light: "Light",
    dark: "Dark",
  });
  assert.equal(english.ariaLabel("system", "dark"), "Theme: Auto. Switch to Dark.");
  assert.equal(english.changed("dark"), "Theme changed to Dark");

  const traditionalChinese = getThemeStrings("zh-Hant");
  assert.equal(traditionalChinese.names.system, "自動");
  assert.equal(
    traditionalChinese.ariaLabel("light", "system"),
    "主題：淺色，切換為自動",
  );
  assert.equal(traditionalChinese.changed("light"), "主題已切換為淺色");

  const simplifiedChinese = getThemeStrings("zh-Hans");
  assert.equal(simplifiedChinese.names.dark, "深色");
  assert.equal(
    simplifiedChinese.ariaLabel("dark", "system"),
    "主题：深色，切换为自动",
  );
  assert.equal(simplifiedChinese.changed("system"), "主题已切换为自动");

  assert.equal(getThemeStrings("fr").ariaLabel("dark", "light"), english.ariaLabel("dark", "light"));
});

test("reads a valid saved theme and falls back safely when storage fails", () => {
  const validStorage = {
    getItem(key) {
      assert.equal(key, "pl7008-theme");
      return "dark";
    },
  };
  assert.equal(readStoredMode(validStorage), "dark");

  const invalidStorage = { getItem: () => "sepia" };
  assert.equal(readStoredMode(invalidStorage), "system");

  const blockedStorage = {
    getItem() {
      throw new Error("SecurityError");
    },
  };
  assert.equal(readStoredMode(blockedStorage), "system");
  assert.equal(readStoredMode(null), "system");
});

test("persists manual themes, clears system mode, and tolerates blocked storage", () => {
  const calls = [];
  const storage = {
    setItem(key, value) {
      calls.push(["setItem", key, value]);
    },
    removeItem(key) {
      calls.push(["removeItem", key]);
    },
  };

  saveStoredMode(storage, "dark");
  saveStoredMode(storage, "system");
  assert.deepEqual(calls, [
    ["setItem", "pl7008-theme", "dark"],
    ["removeItem", "pl7008-theme"],
  ]);

  const blockedStorage = {
    setItem() {
      throw new Error("SecurityError");
    },
    removeItem() {
      throw new Error("SecurityError");
    },
  };
  assert.doesNotThrow(() => saveStoredMode(blockedStorage, "light"));
  assert.doesNotThrow(() => saveStoredMode(blockedStorage, "system"));
  assert.doesNotThrow(() => saveStoredMode(null, "dark"));
});

test("normalizes clipboard payload line endings without changing content", () => {
  assert.equal(
    normalizeCopyText("Office/R&D\r\nproduction\r\n"),
    "Office/R&D\nproduction",
  );
  assert.equal(
    normalizeCopyText("我可以請幾天 marriage leave？"),
    "我可以請幾天 marriage leave？",
  );
});

test("falls back after Clipboard API rejection and restores focus", async () => {
  let focused = false;
  let captured = "";
  let textarea;
  const activeElement = { focus: () => { focused = true; } };
  const docFake = {
    activeElement,
    createElement(tag) {
      assert.equal(tag, "textarea");
      textarea = {
        style: {},
        setAttribute() {},
        focus() {},
        select() {},
        parentNode: null,
      };
      return textarea;
    },
    body: {
      appendChild(element) {
        element.parentNode = this;
      },
      removeChild(element) {
        element.parentNode = null;
      },
    },
    execCommand(command) {
      assert.equal(command, "copy");
      captured = textarea.value;
      return true;
    },
  };
  const winFake = {
    navigator: {
      clipboard: {
        writeText() {
          return Promise.reject(new Error("clipboard unavailable"));
        },
      },
    },
  };

  await copyText("Office/R&D", winFake, docFake);
  assert.equal(captured, "Office/R&D");
  assert.equal(focused, true);
  assert.equal(textarea.parentNode, null);
});

test("accepts only exact inline-code prompt cells without spans", () => {
  const code = {
    nodeType: 1,
    tagName: "CODE",
    textContent: "Office/R&D",
  };
  const whitespace = { nodeType: 3, nodeValue: " \n" };
  const exactCell = {
    childNodes: [whitespace, code],
    querySelector: () => null,
  };
  assert.equal(singlePromptCode(exactCell), code);

  const mixedCell = {
    childNodes: [code, { nodeType: 3, nodeValue: " plus instructions" }],
    querySelector: () => null,
  };
  assert.equal(singlePromptCode(mixedCell), null);
  assert.equal(
    tableHasSpans({
      querySelectorAll: () => [
        { colSpan: 1, rowSpan: 1 },
        { colSpan: 2, rowSpan: 1 },
      ],
    }),
    true,
  );
  assert.equal(
    tableHasSpans({
      querySelectorAll: () => [{ colSpan: 1, rowSpan: 1 }],
    }),
    false,
  );
});

test("adds Copy buttons to every rendered code block", () => {
  const button = {
    className: "",
    setAttribute() {},
    addEventListener() {},
  };
  const code = { innerText: "long-json-payload\n" };
  const children = [];
  const classes = [];
  const pre = {
    innerText: "long-json-payload\n",
    classList: {
      add(name) {
        classes.push(name);
      },
    },
    querySelector(selector) {
      if (selector === ".copy-btn") return null;
      if (selector === "code") return code;
      return null;
    },
    appendChild(child) {
      children.push(child);
    },
  };
  const existing = {
    classList: { add() { assert.fail("existing block was enhanced twice"); } },
    querySelector(selector) {
      return selector === ".copy-btn" ? {} : null;
    },
  };
  const docFake = {
    createElement(tag) {
      assert.equal(tag, "button");
      return button;
    },
    querySelectorAll(selector) {
      assert.equal(selector, ".markdown-body pre");
      return [pre, existing];
    },
  };

  addCopyButtons({}, docFake);
  assert.deepEqual(classes, ["copy-enabled"]);
  assert.deepEqual(children, [button]);
  assert.equal(button.textContent, "Copy");
  assert.match(stylesheetSource, /\.markdown-body pre\.copy-enabled\s*\{[^}]*white-space: pre-wrap;/s);
  assert.match(stylesheetSource, /\.markdown-body pre\.copy-enabled\s*\{[^}]*overflow-wrap: anywhere;/s);
});

test("adds table Copy buttons for Question and Message headers", () => {
  const supportedHeaders = ["Question", "問題", "问题", "Message"];
  for (const supportedHeader of supportedHeaders) {
    const makeElement = (tag, text = "") => {
      const element = {
        tagName: tag.toUpperCase(),
        textContent: text,
        nodeType: 1,
        className: "",
        children: [],
        childNodes: [],
        colSpan: 1,
        rowSpan: 1,
        classList: { add() {} },
        setAttribute() {},
        addEventListener() {},
        appendChild(child) {
          this.children.push(child);
          this.childNodes.push(child);
          child.parentNode = this;
          return child;
        },
        querySelector() {
          return null;
        },
      };
      return element;
    };
    const headerCell = makeElement("th", supportedHeader);
    const expectedHeader = makeElement("th", "Expected");
    const headerRow = { cells: [headerCell, expectedHeader] };
    const code = {
      nodeType: 1,
      tagName: "CODE",
      textContent: "What is the store code?",
    };
    const promptCell = makeElement("td");
    promptCell.childNodes = [code];
    const expectedCell = makeElement("td", "Store code");
    const row = { cells: [promptCell, expectedCell] };
    const table = {
      tHead: { rows: [headerRow] },
      rows: [headerRow, row],
      querySelectorAll() {
        return [headerCell, expectedHeader, promptCell, expectedCell];
      },
    };
    const docFake = {
      body: makeElement("body"),
      createElement: makeElement,
      getElementById: () => null,
      querySelectorAll(selector) {
        return selector === ".markdown-body table" ? [table] : [];
      },
    };
    const winFake = {
      location: { pathname: "/PL-7008/example/" },
      setTimeout() {},
      clearTimeout() {},
    };

    addTablePromptCopyButtons(winFake, docFake);
    assert.equal(
      promptCell.children.length,
      1,
      `${supportedHeader} header did not receive a Copy button`,
    );
  }
});

test("adds table Copy buttons only to eligible prompt columns", () => {
  const makeElement = (tag, text = "") => {
    const attributes = {};
    const listeners = {};
    return {
      tagName: tag.toUpperCase(),
      textContent: text,
      nodeType: 1,
      className: "",
      style: {},
      attributes,
      listeners,
      children: [],
      childNodes: [],
      setAttribute(name, value) {
        attributes[name] = value;
      },
      addEventListener(type, listener) {
        listeners[type] = listener;
      },
      appendChild(child) {
        this.children.push(child);
        this.childNodes.push(child);
        child.parentNode = this;
        return child;
      },
      classList: { add() {} },
      querySelector() {
        return null;
      },
    };
  };
  const promptHeader = makeElement("th", "Prompt");
  const expectedHeader = makeElement("th", "Expected");
  promptHeader.colSpan = expectedHeader.colSpan = 1;
  promptHeader.rowSpan = expectedHeader.rowSpan = 1;
  const headerRow = { cells: [promptHeader, expectedHeader] };

  const promptCode = {
    nodeType: 1,
    tagName: "CODE",
    textContent: "How many days of marriage leave are available?",
  };
  const promptCell = makeElement("td");
  promptCell.childNodes = [promptCode];
  promptCell.colSpan = 1;
  promptCell.rowSpan = 1;
  const expectedCell = makeElement("td", "5 paid days");
  expectedCell.colSpan = 1;
  expectedCell.rowSpan = 1;
  const expectedCode = {
    nodeType: 1,
    tagName: "CODE",
    textContent: "not a prompt",
  };
  expectedCell.childNodes = [expectedCode];
  const row = { cells: [promptCell, expectedCell] };

  const mixedCell = makeElement("td");
  mixedCell.childNodes = [
    { nodeType: 1, tagName: "CODE", textContent: "Send an alert..." },
    { nodeType: 3, nodeValue: " followed by a destination" },
  ];
  mixedCell.colSpan = 1;
  mixedCell.rowSpan = 1;
  const mixedRow = { cells: [mixedCell, makeElement("td", "mixed")] };
  mixedRow.cells[1].colSpan = 1;
  mixedRow.cells[1].rowSpan = 1;

  const table = {
    tHead: { rows: [headerRow] },
    rows: [headerRow, row, mixedRow],
    querySelectorAll() {
      return [
        promptHeader,
        expectedHeader,
        promptCell,
        expectedCell,
        mixedCell,
        mixedRow.cells[1],
      ];
    },
  };
  const docFake = {
    location: undefined,
    body: makeElement("body"),
    createElement: makeElement,
    getElementById: () => null,
    querySelectorAll(selector) {
      if (selector === ".markdown-body table") return [table];
      if (selector === ".markdown-body h2") return [];
      return [];
    },
  };
  const winFake = {
    location: { pathname: "/PL-7008/example/" },
    setTimeout() {},
    clearTimeout() {},
  };

  addTablePromptCopyButtons(winFake, docFake);
  assert.equal(promptCell.children.length, 1);
  assert.equal(promptCell.children[0].className, "prompt-cell-wrap");
  assert.equal(promptCell.children[0].children.length, 2);
  assert.equal(
    promptCell.children[0].children[1].className,
    "copy-btn table-copy-btn",
  );
  assert.equal(mixedCell.children.length, 0);
  assert.equal(expectedCell.children.length, 0);
});

test("applies system and manual themes to the document and browser chrome", () => {
  const root = { dataset: { theme: "light" } };
  const themeColor = { content: "#ffffff" };

  applyTheme(root, themeColor, "system", true);
  assert.equal(root.dataset.themeMode, "system");
  assert.equal(root.dataset.theme, undefined);
  assert.equal(themeColor.content, "#111827");

  applyTheme(root, themeColor, "light", true);
  assert.equal(root.dataset.themeMode, "light");
  assert.equal(root.dataset.theme, "light");
  assert.equal(themeColor.content, "#ffffff");
});

test("cycles the visible theme control and announces user changes", () => {
  const buttonListeners = {};
  const button = {
    attributes: {},
    addEventListener(type, listener) {
      buttonListeners[type] = listener;
    },
    setAttribute(name, value) {
      this.attributes[name] = value;
    },
  };
  const status = { textContent: "" };
  const themeColor = { content: "#ffffff" };
  const root = { dataset: {}, lang: "en" };
  const documentFake = {
    documentElement: root,
    getElementById(id) {
      return {
        "theme-toggle": button,
        "theme-status": status,
        "theme-color-meta": themeColor,
      }[id] ?? null;
    },
  };
  const storageCalls = [];
  const windowFake = {
    localStorage: {
      getItem: () => null,
      setItem(key, value) {
        storageCalls.push(["set", key, value]);
      },
      removeItem(key) {
        storageCalls.push(["remove", key]);
      },
    },
    matchMedia() {
      return { matches: false, addEventListener() {} };
    },
    addEventListener() {},
  };

  initThemeToggle(windowFake, documentFake);
  assert.equal(root.dataset.themeMode, "system");
  assert.equal(button.attributes["aria-label"], "Theme: Auto. Switch to Dark.");

  buttonListeners.click();
  assert.equal(root.dataset.themeMode, "dark");
  assert.equal(root.dataset.theme, "dark");
  assert.equal(button.attributes["aria-label"], "Theme: Dark. Switch to Light.");
  assert.equal(status.textContent, "Theme changed to Dark");

  buttonListeners.click();
  assert.equal(root.dataset.themeMode, "light");
  assert.equal(button.attributes["aria-label"], "Theme: Light. Switch to Auto.");

  buttonListeners.click();
  assert.equal(root.dataset.themeMode, "system");
  assert.deepEqual(storageCalls, [
    ["set", "pl7008-theme", "dark"],
    ["set", "pl7008-theme", "light"],
    ["remove", "pl7008-theme"],
  ]);
});

test("refreshes the next action for every mode when the OS theme changes", () => {
  let mediaListener;
  const media = {
    matches: false,
    addEventListener(type, listener) {
      if (type === "change") mediaListener = listener;
    },
  };
  let click;
  const button = {
    attributes: {},
    addEventListener(type, listener) {
      if (type === "click") click = listener;
    },
    setAttribute(name, value) {
      this.attributes[name] = value;
    },
  };
  const root = { dataset: {}, lang: "en" };
  const themeColor = { content: "" };
  const documentFake = {
    documentElement: root,
    getElementById(id) {
      return {
        "theme-toggle": button,
        "theme-color-meta": themeColor,
        "theme-status": null,
      }[id] ?? null;
    },
  };
  const windowFake = {
    localStorage: {
      getItem: () => null,
      setItem() {},
      removeItem() {},
    },
    matchMedia: () => media,
    addEventListener() {},
  };

  initThemeToggle(windowFake, documentFake);
  assert.equal(button.attributes["aria-label"], "Theme: Auto. Switch to Dark.");

  media.matches = true;
  mediaListener();
  assert.equal(root.dataset.themeMode, "system");
  assert.equal(button.attributes["aria-label"], "Theme: Auto. Switch to Light.");
  assert.equal(themeColor.content, "#111827");

  click();
  assert.equal(root.dataset.themeMode, "light");
  assert.equal(button.attributes["aria-label"], "Theme: Light. Switch to Dark.");
  media.matches = false;
  mediaListener();
  assert.equal(root.dataset.themeMode, "light");
  assert.equal(button.attributes["aria-label"], "Theme: Light. Switch to Auto.");
  assert.equal(themeColor.content, "#ffffff");

  click();
  assert.equal(root.dataset.themeMode, "system");
  media.matches = true;
  mediaListener();
  click();
  click();
  assert.equal(root.dataset.themeMode, "dark");
  assert.equal(button.attributes["aria-label"], "Theme: Dark. Switch to Auto.");
  media.matches = false;
  mediaListener();
  assert.equal(button.attributes["aria-label"], "Theme: Dark. Switch to Light.");
});

test("synchronizes theme changes from another browser tab", () => {
  const windowListeners = {};
  let savedMode = "light";
  const button = {
    attributes: {},
    addEventListener() {},
    setAttribute(name, value) {
      this.attributes[name] = value;
    },
  };
  const root = { dataset: {}, lang: "en" };
  const documentFake = {
    documentElement: root,
    getElementById(id) {
      return {
        "theme-toggle": button,
        "theme-color-meta": { content: "" },
        "theme-status": { textContent: "" },
      }[id] ?? null;
    },
  };
  const windowFake = {
    localStorage: {
      getItem: () => savedMode,
      setItem() {},
      removeItem() {},
    },
    matchMedia: () => ({ matches: false, addEventListener() {} }),
    addEventListener(type, listener) {
      windowListeners[type] = listener;
    },
  };

  initThemeToggle(windowFake, documentFake);
  assert.equal(root.dataset.themeMode, "light");

  windowListeners.storage({ key: "another-key", newValue: "dark" });
  assert.equal(root.dataset.themeMode, "light");

  savedMode = "dark";
  windowListeners.storage({ key: "pl7008-theme", newValue: "dark" });
  assert.equal(root.dataset.themeMode, "dark");
  assert.equal(button.attributes["aria-label"], "Theme: Dark. Switch to Light.");

  savedMode = null;
  windowListeners.storage({ key: null, newValue: null });
  assert.equal(root.dataset.themeMode, "system");
  assert.equal(button.attributes["aria-label"], "Theme: Auto. Switch to Dark.");
});

test("re-reads the stored theme when a page is restored from bfcache", () => {
  const windowListeners = {};
  let savedMode = "light";
  const button = {
    attributes: {},
    addEventListener() {},
    setAttribute(name, value) {
      this.attributes[name] = value;
    },
  };
  const root = { dataset: {}, lang: "en" };
  const documentFake = {
    documentElement: root,
    getElementById(id) {
      return {
        "theme-toggle": button,
        "theme-color-meta": { content: "" },
        "theme-status": null,
      }[id] ?? null;
    },
  };
  const windowFake = {
    localStorage: {
      getItem: () => savedMode,
      setItem() {},
      removeItem() {},
    },
    matchMedia: () => ({ matches: false, addEventListener() {} }),
    addEventListener(type, listener) {
      windowListeners[type] = listener;
    },
  };

  initThemeToggle(windowFake, documentFake);
  assert.equal(root.dataset.themeMode, "light");

  savedMode = "dark";
  windowListeners.pageshow({ persisted: false });
  assert.equal(root.dataset.themeMode, "light");

  windowListeners.pageshow({ persisted: true });
  assert.equal(root.dataset.themeMode, "dark");
  assert.equal(button.attributes["aria-label"], "Theme: Dark. Switch to Light.");
});

test("head bootstrap applies stored and system themes before the stylesheet", () => {
  const match = layoutSource.match(
    /<script id="theme-init">([\s\S]*?)<\/script>/,
  );
  assert.ok(match, "theme bootstrap script is missing");
  assert.ok(
    layoutSource.indexOf(match[0]) <
      layoutSource.indexOf('rel="stylesheet" href="{{ \'/assets/site.css'),
    "theme bootstrap must run before site.css loads",
  );

  const runBootstrap = ({ savedMode = null, osDark = false, blocked = false } = {}) => {
    const classes = new Set();
    const root = {
      classList: { add: (name) => classes.add(name) },
      dataset: {},
    };
    const themeColor = { content: "" };
    const documentFake = {
      documentElement: root,
      getElementById: (id) => (id === "theme-color-meta" ? themeColor : null),
    };
    const windowFake = {
      localStorage: {
        getItem() {
          if (blocked) throw new Error("SecurityError");
          return savedMode;
        },
      },
      matchMedia: () => ({ matches: osDark }),
    };

    vm.runInNewContext(match[1], {
      document: documentFake,
      window: windowFake,
    });
    return { classes, root, themeColor };
  };

  const storedDark = runBootstrap({ savedMode: "dark" });
  assert.deepEqual(storedDark.classes, new Set(["js"]));
  assert.equal(storedDark.root.dataset.themeMode, "dark");
  assert.equal(storedDark.root.dataset.theme, "dark");
  assert.equal(storedDark.themeColor.content, "#111827");

  const storedLight = runBootstrap({ savedMode: "light", osDark: true });
  assert.equal(storedLight.root.dataset.themeMode, "light");
  assert.equal(storedLight.root.dataset.theme, "light");
  assert.equal(storedLight.themeColor.content, "#ffffff");

  const systemDark = runBootstrap({ savedMode: "sepia", osDark: true });
  assert.equal(systemDark.root.dataset.themeMode, "system");
  assert.equal(systemDark.root.dataset.theme, undefined);
  assert.equal(systemDark.themeColor.content, "#111827");

  const systemLight = runBootstrap();
  assert.equal(systemLight.root.dataset.themeMode, "system");
  assert.equal(systemLight.root.dataset.theme, undefined);
  assert.equal(systemLight.themeColor.content, "#ffffff");

  const blockedStorage = runBootstrap({ blocked: true, osDark: true });
  assert.equal(blockedStorage.root.dataset.themeMode, "system");
  assert.equal(blockedStorage.root.dataset.theme, undefined);
  assert.equal(blockedStorage.themeColor.content, "#111827");
});

test("dark theme token blocks stay identical across manual and OS modes", () => {
  const manualMatch = stylesheetSource.match(
    /:root\[data-theme="dark"\]\s*\{([\s\S]*?)\}/,
  );
  const automaticMatch = stylesheetSource.match(
    /@media\s*\(prefers-color-scheme:\s*dark\)\s*\{\s*:root:not\(\[data-theme="light"\]\)\s*\{([\s\S]*?)\}\s*\}/,
  );
  assert.ok(manualMatch, "manual dark token block is missing");
  assert.ok(automaticMatch, "automatic dark token block is missing");

  const declarations = (source) =>
    Object.fromEntries(
      [...source.matchAll(/(--[\w-]+)\s*:\s*([^;]+);/g)].map(
        ([, property, value]) => [property, value.trim()],
      ),
    );
  assert.deepEqual(
    declarations(manualMatch[1]),
    declarations(automaticMatch[1]),
  );
});
