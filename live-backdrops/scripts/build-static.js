#!/usr/bin/env node
"use strict";

const fs = require("node:fs/promises");
const path = require("node:path");
const { LANGUAGES, STYLES, getBackdrop } = require("../lib/renderer");

async function main() {
  const publicRoot = path.resolve(__dirname, "../public");
  let built = 0;
  let totalBytes = 0;
  const expectedCount = Object.keys(LANGUAGES).reduce((sum) => {
    return sum + STYLES.movies.length + STYLES.series.length + STYLES.combined.length;
  }, 0);

  for (const lang of Object.keys(LANGUAGES)) {
    for (const kind of ["movies", "series", "combined"]) {
      for (const style of STYLES[kind]) {
        const result = await getBackdrop(lang, kind, style);
        const imagePath = path.join(publicRoot, "backdrops", lang, kind, style + ".jpg");
        const statusPath = path.join(publicRoot, "status", lang, kind, style + ".json");
        await fs.mkdir(path.dirname(imagePath), { recursive: true });
        await fs.mkdir(path.dirname(statusPath), { recursive: true });
        await fs.writeFile(imagePath, result.image);
        await fs.writeFile(statusPath, JSON.stringify(result.status) + "\n");
        built += 1;
        totalBytes += result.image.length;
        if (built % 10 === 0) console.log("Generated " + built + "/" + expectedCount + " backdrop pairs.");
      }
    }
  }

  if (built !== 160) throw new Error("Expected 160 backdrop/status pairs, generated " + built);
  console.log(JSON.stringify({
    renderVersion: "catalog-head-v2",
    generatedPairs: built,
    generatedJpegs: built,
    generatedStatusFiles: built,
    totalJpegBytes: totalBytes,
    deploymentSha: process.env.VERCEL_GIT_COMMIT_SHA || null
  }, null, 2));
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
