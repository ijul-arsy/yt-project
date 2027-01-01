#!/usr/bin/env node
/**
 * Roblox/AI Animated Shorts Studio — Poly Haven search helper
 * Searches the public Poly Haven API for scene materials and HDRIs.
 * API use requires a descriptive User-Agent. Assets are CC0; live API use
 * must visibly credit Poly Haven in the product/UI.
 */
import fs from "node:fs/promises";
import path from "node:path";

const API = "https://api.polyhaven.com";
const USER_AGENT =
  "AI-Animated-Shorts-Studio/1.0 (https://github.com/ijul-arsy/yt-project; scene asset preparation)";
const OUT = path.resolve("projects/train-whistle/assets/polyhaven-search-results.json");

const searches = [
  { purpose: "station masonry", type: "textures", q: "aged brick wall" },
  { purpose: "station plaster", type: "textures", q: "plaster wall" },
  { purpose: "platform paving", type: "textures", q: "concrete floor" },
  { purpose: "track ballast", type: "textures", q: "gravel ground" },
  { purpose: "valley terrain", type: "textures", q: "grass meadow" },
  { purpose: "crate and station trim", type: "textures", q: "aged wood" },
  { purpose: "locomotive metal", type: "textures", q: "painted metal" },
  { purpose: "valley daylight", type: "hdris", q: "mountain cloudy" },
  { purpose: "soft outdoor lighting", type: "hdris", q: "overcast outdoor" }
];

async function getJson(url) {
  const response = await fetch(url, {
    headers: { "User-Agent": USER_AGENT, "Accept": "application/json" }
  });
  if (!response.ok) {
    throw new Error(`Poly Haven API ${response.status} for ${url}`);
  }
  return response.json();
}

function normalizeResults(data) {
  if (Array.isArray(data)) return data;
  if (data && Array.isArray(data.results)) return data.results;
  if (data && data.data && Array.isArray(data.data)) return data.data;
  if (data && typeof data === "object") {
    return Object.entries(data).map(([id, value]) =>
      typeof value === "object" && value !== null ? { id, ...value } : { id, value }
    );
  }
  return [];
}

async function main() {
  const results = [];
  for (const item of searches) {
    const url = new URL(`${API}/search`);
    url.searchParams.set("q", item.q.toLowerCase().trim());
    url.searchParams.set("t", item.type);
    const raw = await getJson(url);
    results.push({
      purpose: item.purpose,
      query: item.q,
      type: item.type,
      matches: normalizeResults(raw)
    });
    console.log(`Searched: ${item.purpose} — ${item.q}`);
  }

  await fs.mkdir(path.dirname(OUT), { recursive: true });
  await fs.writeFile(OUT, JSON.stringify({
    generatedAt: new Date().toISOString(),
    source: "Poly Haven public API",
    license: "CC0",
    searches: results
  }, null, 2));
  console.log(`Saved ${OUT}`);
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
