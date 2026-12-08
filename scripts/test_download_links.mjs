#!/usr/bin/env node

import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { createRequire } from "node:module";
import { resolve } from "node:path";

const require = createRequire(import.meta.url);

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
    new FakeAnchor("mailto:course@example.com?subject=Guide.pdf", {
      shouldEnhance: false,
    }),
    new FakeAnchor("javascript:alert('Guide.pdf')", { shouldEnhance: false }),
    new FakeAnchor("https://learn.microsoft.com/page", { shouldEnhance: false }),
    new FakeAnchor("/outside.pdf", {
      inMarkdownBody: false,
      shouldEnhance: false,
    }),
  ];
}

function bootPage(api, anchors, readyState) {
  let domReady = null;
  const errors = [];
  const body = {
    appendChild(element) {
      element.parentNode = this;
    },
  };
  const document = {
    readyState,
    documentElement: { lang: "en" },
    body,
    createElement() {
      return {
        id: "",
        className: "",
        textContent: "",
        parentNode: null,
        setAttribute() {},
      };
    },
    getElementById() {
      return null;
    },
    querySelectorAll(selector) {
      if (selector === ".markdown-body a[href]") {
        return anchors.filter((anchor) => anchor.inMarkdownBody);
      }
      return [];
    },
    addEventListener(event, callback) {
      assert.equal(event, "DOMContentLoaded");
      domReady = callback;
    },
  };
  const window = {
    URL,
    location: {
      href: "https://moneyyu.github.io/PL-7008/retail/copilot-01-policy-agent/en/",
    },
    console: {
      error(...values) {
        errors.push(values);
      },
    },
  };

  api.boot(window, document);
  if (readyState === "loading") {
    assert.equal(typeof domReady, "function", "boot did not register DOMContentLoaded");
    domReady();
  }
  assert.deepEqual(errors, [], "page initialization reported a runtime error");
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
    anchors
      .find((anchor) => anchor.getAttribute("href") === "./Guide.docx")
      .getAttribute("rel"),
    "nofollow NoOpener noreferrer",
    "existing rel tokens must be preserved case-insensitively",
  );
}

function testApi(api, source) {
  assert.equal(typeof api.boot, "function", `${source}: missing boot export`);
  assert.equal(
    typeof api.enhanceFileDownloadLinks,
    "function",
    `${source}: missing file-download enhancer export`,
  );

  for (const readyState of ["loading", "complete"]) {
    const anchors = fixtures();
    bootPage(api, anchors, readyState);
    assertEnhanced(anchors);
    const snapshot = anchors.map((anchor) => [
      anchor.getAttribute("target"),
      anchor.getAttribute("rel"),
      anchor.hasAttribute("download"),
    ]);
    bootPage(api, anchors, readyState);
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
  const root = resolve(options.siteDir || options.docsDir);
  const siteJs = resolve(root, "assets", "site.js");
  assert.ok(existsSync(siteJs), `missing site script: ${siteJs}`);
  delete require.cache[require.resolve(siteJs)];
  testApi(require(siteJs), siteJs);
  console.log("PASS: file-download enhancer in site.js");
}

try {
  main();
} catch (error) {
  console.error(`FAIL: ${error.stack ?? error}`);
  process.exitCode = 1;
}
