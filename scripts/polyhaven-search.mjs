#!/usr/bin/env node
/**
 * AI Animated Shorts Studio — Poly Haven asset discovery.
 * Uses the documented v2 semantic-search endpoint. This script discovers
 * candidate CC0 assets; it does not download or import them into a scene.
 */
import fs from "node:fs/promises";
import path from "node:path";

const API = "https://api.polyhaven.com/v2/search";
const USER_AGENT =
  "AI-Animated-Shorts-Studio/1.1 (https://github.com/ijul-arsy/yt-project; train-whistle scene asset discovery)";
const OUT = path.resolve("projects/train-whistle/assets/polyhaven-search-results.json");

const searches = [
  { purpose: "station masonry", type: "textures", q: "aged brick wall" },
  { purpose: "station plaster", type: "textures", q: "weathered plaster wall" },
  { purpose: "platform paving", type: "textures", q: "stone paving" },
  { purpose: "track ballast", type: "textures", q: "railway gravel ballast" },
  { purpose: "valley terrain", type: "textures", q: "green meadow grass" },
  { purpose: "crate and station trim", type: "textures", q: "aged wood planks" },
  { purpose: "locomotive metal", type: "textures", q: "painted worn metal" },
  { purpose: "valley daylight", type: "hdris", q: "cloudy mountain daylight" },
  { purpose: "soft outdoor lighting", type: "hdris", q: "overcast outdoor soft light" }
];

async function getJson(url) {
  const response = await fetch(url, {
    headers: { "User-Agent": USER_AGENT, "Accept": "application/json" }
  });
  if (!response.ok) {
    const body = await response.text().catch(() => "");
    throw new Error(`Poly Haven API ${response.status} for ${url}: ${body.slice(0, 300)}`);
  }
  return response.json();
}

async function main() {
  const results = [];
  for (const item of searches) {
    const url = new URL(API);
    url.searchParams.set("q", item.q.toLowerCase().trim());
    url.searchParams.set("type", item.type);
    url.searchParams.set("limit", "12");
    const raw = await getJson(url);
    const matches = raw?.data?.results ?? [];
    if (!Array.isArray(matches)) {
      throw new Error(`Unexpected Poly Haven response for "${item.q}"`);
    }
    results.push({
      purpose: item.purpose,
      query: item.q,
      type: item.type,
      total: raw?.data?.total ?? matches.length,
      matches
    });
    console.log(`Searched: ${item.purpose} — ${item.q} (${matches.length} candidates)`);
  }

  await fs.mkdir(path.dirname(OUT), { recursive: true });
  await fs.writeFile(OUT, JSON.stringify({
    generatedAt: new Date().toISOString(),
    source: "Poly Haven public API v2 semantic search",
    license: "Poly Haven assets are CC0",
    note: "Discovery candidates only. Review visual fit and download required maps before scene integration.",
    searches: results
  }, null, 2));
  console.log(`Saved ${OUT}`);
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
