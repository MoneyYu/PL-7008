#!/usr/bin/env node

import assert from "node:assert/strict";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join, relative, resolve } from "node:path";
import vm from "node:vm";

const SCRIPT_RE = /<script\b[^>]*>([\s\S]*?)<\/script>/gi;
const ENHANCER_RE = /\bfunction\s+enhanceFileDownloadLinks\s*\(/;

function parseArgs(argv) {
  const options = { docsDir: "docs", siteDir: "" };
  for (let index = 0; index < argv.length; index += 1) {
    const argument = argv[index];
    if (argument === "--docs-dir") {
      options.docsDir = argv[index + 1] ?? "";
      index += 1;
    } else if (argument === "--site-dir") {
      options.siteDir = argv[index + 1] ?? "";
      index += 1;
    } else {
      throw new Error(`unknown argument: ${argument}`);
    }
  }
  if (!options.docsDir || (argv.includes("--site-dir") && !options.siteDir)) {
    throw new Error("--docs-dir and --site-dir require non-empty paths");
  }
  return options;
}

function extractScripts(html, source) {
  const scripts = [];
  for (const match of html.matchAll(SCRIPT_RE)) {
    if (ENHANCER_RE.test(match[1])) scripts.push(match[1]);
  }
  assert.notEqual(scripts.length, 0, `${source}: missing file-download enhancer script`);
  return scripts;
}

function htmlFiles(root) {
  const found = [];
  function visit(directory) {
    for (const entry of readdirSync(directory, { withFileTypes: true })) {
      const path = join(directory, entry.name);
      if (entry.isDirectory()) visit(path);
      else if (entry.isFile() && entry.name.endsWith(".html")) found.push(path);
    }
  }
  visit(root);
  return found.sort();
}

class FakeAnchor {
  constructor(
    href,
    {
      rel = "",
      download = false,
      target = "",
      inMarkdownBody = true,
      shouldEnhance = true,
    } = {},
  ) {
    this.inMarkdownBody = inMarkdownBody;
    this.shouldEnhance = shouldEnhance;
    this.originalTarget = target || null;
    this.originalRel = rel || null;
    this.originalDownload = download;
    this.attributes = new Map([["href", href]]);
    if (rel) this.attributes.set("rel", rel);
    if (download) this.attributes.set("download", "");
    if (target) this.attributes.set("target", target);
  }

  getAttribute(name) {
    return this.attributes.has(name) ? this.attributes.get(name) : null;
  }

  setAttribute(name, value) {
    this.attributes.set(name, String(value));
  }

  removeAttribute(name) {
    this.attributes.delete(name);
  }

  hasAttribute(name) {
    return this.attributes.has(name);
  }
}

function fixtures() {
  return [
    new FakeAnchor("/PL-7008/retail/", { shouldEnhance: false }),
    new FakeAnchor(
      "/PL-7008/retail/assets/en/Employee-Leave-and-Benefits-Guide.pdf",
      { download: true },
    ),
    new FakeAnchor("./Guide.PDF?download=1#page=2"),
    new FakeAnchor("./Store%20Guide.pdf"),
    new FakeAnchor("./Guide%2Epdf"),
    new FakeAnchor("./Guide.doc"),
    new FakeAnchor("./Guide.docx", { rel: "nofollow NoOpener noopener" }),
    new FakeAnchor("./Inventory.csv", { download: true, target: "_self" }),
    new FakeAnchor("./Tracker.xls"),
    new FakeAnchor("./Tracker.xlsx"),
    new FakeAnchor("./Deck.ppt"),
    new FakeAnchor("./Deck.pptx"),
    new FakeAnchor("./Skill.zip"),
    new FakeAnchor("https://example.com/assets/Policy.pdf"),
    new FakeAnchor("./broken%ZZ.pdf"),
    new FakeAnchor("#download", { shouldEnhance: false }),
    new FakeAnchor("/PL-7008/retail/index.html", { shouldEnhance: false }),
    new FakeAnchor("./Guide.pdf.html", { shouldEnhance: false }),
    new FakeAnchor("mailto:course@example.com?subject=Guide.pdf", { shouldEnhance: false }),
    new FakeAnchor("javascript:alert('Guide.pdf')", { shouldEnhance: false }),
    new FakeAnchor("https://learn.microsoft.com/page", { shouldEnhance: false }),
    new FakeAnchor("/outside.pdf", { inMarkdownBody: false, shouldEnhance: false }),
  ];
}

function execute(script, anchors, readyState) {
  let domReady = null;
  const document = {
    readyState,
    querySelectorAll(selector) {
      return selector === ".markdown-body a[href]"
        ? anchors.filter((anchor) => anchor.inMarkdownBody)
        : [];
    },
    addEventListener(event, callback) {
      assert.equal(event, "DOMContentLoaded");
      domReady = callback;
    },
  };
  const context = vm.createContext({
    URL,
    console,
    document,
    navigator: {},
    Promise,
    setTimeout,
    window: {
      location: {
        href: "https://moneyyu.github.io/PL-7008/retail/copilot-01-policy-agent/en/",
      },
    },
  });
  vm.runInContext(script, context, { filename: "default-layout-script" });
  if (readyState === "loading") {
    assert.equal(typeof domReady, "function", "script did not register DOMContentLoaded handler");
    domReady();
  }
}

function assertEnhanced(anchors) {
  for (const anchor of anchors) {
    if (anchor.shouldEnhance) {
      assert.equal(anchor.getAttribute("target"), "_blank", anchor.getAttribute("href"));
      const rel =
        anchor.getAttribute("rel")?.split(/\s+/).map((token) => token.toLowerCase()) ?? [];
      assert.ok(rel.includes("noopener"), anchor.getAttribute("href"));
      assert.ok(rel.includes("noreferrer"), anchor.getAttribute("href"));
      assert.equal(rel.filter((token) => token === "noopener").length, 1);
      assert.equal(rel.filter((token) => token === "noreferrer").length, 1);
      assert.equal(anchor.hasAttribute("download"), false, anchor.getAttribute("href"));
    } else {
      assert.equal(anchor.getAttribute("target"), anchor.originalTarget);
      assert.equal(anchor.getAttribute("rel"), anchor.originalRel);
      assert.equal(anchor.hasAttribute("download"), anchor.originalDownload);
    }
  }
  assert.equal(
    anchors.find((anchor) => anchor.getAttribute("href") === "./Guide.docx").getAttribute("rel"),
    "nofollow NoOpener noreferrer",
    "existing rel tokens must be preserved case-insensitively",
  );
}

function testScript(script, source) {
  for (const readyState of ["loading", "complete"]) {
    const anchors = fixtures();
    execute(script, anchors, readyState);
    assertEnhanced(anchors);
    const snapshot = anchors.map((anchor) => [
      anchor.getAttribute("target"),
      anchor.getAttribute("rel"),
      anchor.hasAttribute("download"),
    ]);
    execute(script, anchors, readyState);
    assertEnhanced(anchors);
    assert.deepEqual(
      anchors.map((anchor) => [
        anchor.getAttribute("target"),
        anchor.getAttribute("rel"),
        anchor.hasAttribute("download"),
      ]),
      snapshot,
      `${source}: enhancer is not idempotent in ${readyState} ready state`,
    );
  }
}

function main() {
  const options = parseArgs(process.argv.slice(2));
  const scripts = [];
  if (options.siteDir) {
    const siteDir = resolve(options.siteDir);
    assert.ok(existsSync(siteDir), `missing site directory: ${siteDir}`);
    const pages = htmlFiles(siteDir);
    assert.notEqual(pages.length, 0, `no HTML pages found under ${siteDir}`);
    const unique = new Set();
    for (const page of pages) {
      const found = extractScripts(readFileSync(page, "utf8"), page);
      for (const script of found) unique.add(script);
    }
    for (const script of unique) scripts.push([script, `${relative(siteDir, resolve(pages[0]))} scripts`]);
  } else {
    const layout = resolve(options.docsDir, "_layouts", "default.html");
    assert.ok(existsSync(layout), `missing layout: ${layout}`);
    for (const script of extractScripts(readFileSync(layout, "utf8"), layout)) {
      scripts.push([script, layout]);
    }
  }

  for (const [script, source] of scripts) testScript(script, source);
  console.log(
    `PASS: file-download enhancer (${scripts.length} unique script${scripts.length === 1 ? "" : "s"})`,
  );
}

try {
  main();
} catch (error) {
  console.error(`FAIL: ${error.stack ?? error}`);
  process.exitCode = 1;
}
