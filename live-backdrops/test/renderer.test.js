const test = require("node:test");
const assert = require("node:assert/strict");
const { LANGUAGES, STYLES, validateRoute, selectTitles } = require("../lib/renderer");

test("exposes the four original languages", () => {
  assert.deepEqual(Object.keys(LANGUAGES), ["hindi", "tamil", "malayalam", "telugu"]);
});

test("preserves 10 movie/series styles and 20 combined styles", () => {
  for (const kind of ["movies", "series"]) assert.equal(STYLES[kind].length, 10);
  assert.equal(STYLES.combined.length, 20);
});

test("validates all 160 status route combinations", () => {
  let count = 0;
  for (const lang of Object.keys(LANGUAGES)) {
    for (const kind of ["movies", "series", "combined"]) {
      for (const style of STYLES[kind]) {
        assert.equal(validateRoute(lang, kind, style), true);
        count++;
      }
    }
  }
  assert.equal(count, 160);
});

test("rejects unsupported routes", () => {
  assert.equal(validateRoute("punjabi", "movies", "wall"), false);
  assert.equal(validateRoute("tamil", "series", "orbit"), false);
  assert.equal(validateRoute("tamil", "movies", "../index"), false);
});

test("movie centre is the first eligible catalogue movie and supports TMDB IDs", () => {
  const feed = [
    { id: "promo", name: "OTT Releases", type: "movie", poster: "x" },
    { id: "tmdb:1822586||Mazhalai||2026||movie", name: "Mazhalai", type: "movie", poster: "p1" },
    { id: "tt18933846", name: "Nooru Kodi Vaanavil", type: "movie", poster: "p2" }
  ];
  const result = selectTitles(feed, [], "movies");
  assert.equal(result.centre.id, "tmdb:1822586");
  assert.equal(result.titles[0].name, "Mazhalai");
});

test("series-only output never contains movies", () => {
  const movies = [{ id: "tt100", name: "Movie", type: "movie", poster: "p" }];
  const series = [{ id: "tt200", name: "Series", type: "series", poster: "p" }];
  const result = selectTitles(movies, series, "series");
  assert.equal(result.centre, null);
  assert.deepEqual(result.titles.map(x => x.type), ["series"]);
});

test("combined output alternates movie and series entries", () => {
  const movies = [1,2,3].map(n => ({ id: "tt1"+n, name: "Movie "+n, type: "movie", poster: "p" }));
  const series = [1,2,3].map(n => ({ id: "tt2"+n, name: "Series "+n, type: "series", poster: "p" }));
  const result = selectTitles(movies, series, "combined");
  assert.deepEqual(result.titles.map(x => x.type), ["movie","series","movie","series","movie","series"]);
  assert.equal(result.centre.id, "tt11");
});
