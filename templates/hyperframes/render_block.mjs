#!/usr/bin/env node
/**
 * Fórmula Contada — HyperFrames Block Render CLI
 *
 * Usage:
 *   node render_block.mjs \
 *     --block <mapa|card_financeiro|timeline|foto_paralaxe|manchete|capitulo> \
 *     --props '<json-string-or-file-path>' \
 *     --duration <seconds> \
 *     --out <output.mp4> \
 *     [--fps 30] \
 *     [--quality draft|looks|delivery] \
 *     [--snapshot-dir <dir>] \
 *     [--keep-stage]
 */

import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import crypto from "node:crypto";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const VALID_BLOCKS = new Set([
  "mapa",
  "card_financeiro",
  "timeline",
  "foto_paralaxe",
  "manchete",
  "capitulo",
]);

const VALID_QUALITIES = new Set(["draft", "looks", "delivery"]);

function parseArgs(argv) {
  const args = {
    block: null,
    props: "{}",
    duration: 12,
    fps: 30,
    quality: "looks",
    out: null,
    snapshotDir: null,
    keepStage: false,
  };

  for (let i = 0; i < argv.length; i++) {
    const token = argv[i];
    if (token === "--block") args.block = argv[++i];
    else if (token === "--props") args.props = argv[++i];
    else if (token === "--duration") args.duration = Number(argv[++i]);
    else if (token === "--fps") args.fps = Number(argv[++i]);
    else if (token === "--quality") args.quality = argv[++i];
    else if (token === "--out" || token === "-o") args.out = argv[++i];
    else if (token === "--snapshot-dir") args.snapshotDir = argv[++i];
    else if (token === "--keep-stage") args.keepStage = true;
    else if (token === "--help" || token === "-h") {
      console.log(
        "Usage: node render_block.mjs --block <name> --props <json|file> --duration <sec> --out <mp4> [--fps 30] [--quality draft|looks|delivery] [--snapshot-dir <dir>] [--keep-stage]"
      );
      process.exit(0);
    } else {
      throw new Error(`Unknown argument: ${token}`);
    }
  }
  return args;
}

function loadProps(rawProps) {
  if (!rawProps || rawProps.trim() === "") return {};
  const maybePath = path.resolve(rawProps);
  if (fs.existsSync(maybePath) && fs.statSync(maybePath).isFile()) {
    const content = fs.readFileSync(maybePath, "utf8");
    return JSON.parse(content);
  }
  return JSON.parse(rawProps);
}

function resolveBrowserEnv(baseEnv) {
  const env = { ...baseEnv };
  if (
    !env.HYPERFRAMES_BROWSER_PATH &&
    !env.PRODUCER_HEADLESS_SHELL_PATH &&
    !env.PUPPETEER_EXECUTABLE_PATH
  ) {
    if (fs.existsSync("/usr/bin/google-chrome")) {
      env.HYPERFRAMES_BROWSER_PATH = "/usr/bin/google-chrome";
    }
  }
  return env;
}

function main() {
  const args = parseArgs(process.argv.slice(2));

  if (!args.block || !VALID_BLOCKS.has(args.block)) {
    throw new Error(
      `Invalid --block "${args.block}". Expected one of: ${Array.from(VALID_BLOCKS).join(", ")}`
    );
  }
  if (!Number.isFinite(args.duration) || args.duration <= 0) {
    throw new Error(`Invalid --duration "${args.duration}". Must be a positive number.`);
  }
  if (!Number.isFinite(args.fps) || args.fps <= 0) {
    throw new Error(`Invalid --fps "${args.fps}". Must be a positive number.`);
  }
  if (!VALID_QUALITIES.has(args.quality)) {
    throw new Error(
      `Invalid --quality "${args.quality}". Expected one of: draft, looks, delivery`
    );
  }
  if (!args.out) {
    throw new Error("Missing required --out <output.mp4> argument.");
  }

  const outPath = path.resolve(args.out);
  fs.mkdirSync(path.dirname(outPath), { recursive: true });

  const props = loadProps(args.props);
  if (typeof props !== "object" || props === null || Array.isArray(props)) {
    throw new Error("--props must resolve to a JSON object.");
  }

  const stageId = crypto.randomBytes(6).toString("hex");
  const stageDir = path.join(os.tmpdir(), `hf-stage-${args.block}-${stageId}`);
  const sharedSrcDir = path.join(__dirname, "shared");
  const blockSrcHtml = path.join(__dirname, args.block, "index.html");

  if (!fs.existsSync(blockSrcHtml)) {
    throw new Error(`Block template not found: ${blockSrcHtml}`);
  }

  try {
    // 1. Stage shared helpers
    const stageSharedDir = path.join(stageDir, "shared");
    fs.mkdirSync(stageSharedDir, { recursive: true });
    for (const file of ["style.js", "canvas-utils.js"]) {
      fs.copyFileSync(path.join(sharedSrcDir, file), path.join(stageSharedDir, file));
    }

    // 2. Stage local media asset if provided (e.g., foto_paralaxe photo_path / image_path)
    const stagedProps = { ...props };
    const mediaCandidate = stagedProps.photo_path || stagedProps.image_path || "";
    if (typeof mediaCandidate === "string" && mediaCandidate.trim() !== "") {
      const resolvedMedia = path.resolve(mediaCandidate);
      if (fs.existsSync(resolvedMedia) && fs.statSync(resolvedMedia).isFile()) {
        const ext = path.extname(resolvedMedia) || ".jpg";
        const assetsDir = path.join(stageDir, "assets");
        fs.mkdirSync(assetsDir, { recursive: true });
        const destName = `media${ext}`;
        fs.copyFileSync(resolvedMedia, path.join(assetsDir, destName));
        stagedProps.photo_path = `./assets/${destName}`;
        stagedProps.image_path = `./assets/${destName}`;
      }
    }

    // 3. Inject duration, fps, and props into staged index.html
    let html = fs.readFileSync(blockSrcHtml, "utf8");
    html = html.replace(/data-duration="[^"]*"/, `data-duration="${args.duration}"`);
    html = html.replace(/data-fps="[^"]*"/, `data-fps="${args.fps}"`);
    const safeJson = JSON.stringify(stagedProps).replace(/<\/script>/gi, "<\\/script>");
    const injectScript = `<script>window.__BLOCK_PROPS__ = ${safeJson};</script>`;
    if (html.includes("<!-- __PROPS_INJECT__ -->")) {
      html = html.replace("<!-- __PROPS_INJECT__ -->", injectScript);
    } else {
      html = html.replace('<script type="module">', `${injectScript}\n  <script type="module">`);
    }
    fs.writeFileSync(path.join(stageDir, "index.html"), html, "utf8");

    const childEnv = resolveBrowserEnv(process.env);
    const hfBin = path.join(__dirname, "node_modules", ".bin", "hyperframes");
    const useDirectBin = fs.existsSync(hfBin);
    const cmd = useDirectBin ? hfBin : "npx";
    const prefixArgs = useDirectBin ? [] : ["--no-install", "hyperframes"];

    // 4. Optional snapshot capture before/alongside render
    if (args.snapshotDir) {
      const snapOut = path.resolve(args.snapshotDir);
      fs.mkdirSync(snapOut, { recursive: true });
      const tStart = Math.min(0.25, args.duration * 0.1).toFixed(2);
      const tMid = (args.duration * 0.5).toFixed(2);
      const tEnd = Math.max(0.1, args.duration - Math.min(0.25, args.duration * 0.1)).toFixed(2);
      const snapRes = spawnSync(
        cmd,
        [...prefixArgs, "snapshot", stageDir, "--at", `${tStart},${tMid},${tEnd}`, "--output", snapOut, "--json"],
        { cwd: __dirname, env: childEnv, stdio: "inherit" }
      );
      if (snapRes.status !== 0) {
        throw new Error(`hyperframes snapshot failed with exit code ${snapRes.status}`);
      }
    }

    // 5. Render MP4 via HyperFrames (VM-safe: --workers 1 --no-browser-gpu --strict)
    const renderArgs = [
      ...prefixArgs,
      "render",
      stageDir,
      "--quality",
      args.quality,
      "--workers",
      "1",
      "--no-browser-gpu",
      "--strict",
      "-o",
      outPath,
    ];

    const res = spawnSync(cmd, renderArgs, {
      cwd: __dirname,
      env: childEnv,
      stdio: "inherit",
    });

    if (res.status !== 0) {
      throw new Error(`hyperframes render failed with exit code ${res.status}`);
    }

    if (!fs.existsSync(outPath) || fs.statSync(outPath).size === 0) {
      throw new Error(`Expected non-empty output video at ${outPath}`);
    }

    console.log(`[render_block] OK -> ${outPath} (${fs.statSync(outPath).size} bytes)`);
  } finally {
    if (!args.keepStage && fs.existsSync(stageDir)) {
      fs.rmSync(stageDir, { recursive: true, force: true });
    }
  }
}

try {
  main();
} catch (err) {
  console.error(`[render_block] ERROR: ${err.message}`);
  process.exit(1);
}
