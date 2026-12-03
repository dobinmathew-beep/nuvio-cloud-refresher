import test from 'node:test';
import assert from 'node:assert/strict';
import { getTmdbPosterCandidate } from '../lib/tmdb-poster-lookup.mjs';

function jsonResponse(value) {
  return { ok: true, json: async () => value };
}

test('keeps TMDB external-ID lookup as the first TMDB poster resolution path', async () => {
  const calls = [];
  const candidate = await getTmdbPosterCandidate('tt0137523', {
    now: Date.now() + 10_000_000,
    credentials: { apiKey: 'test-key', readToken: '' },
    fetch: async url => {
      calls.push(String(url));
      assert.match(String(url), /\/find\/tt0137523/);
      return jsonResponse({ movie_results: [{ poster_path: '/fight-club.jpg' }] });
    }
  });
  assert.deepEqual(candidate, {
    source: 'TMDB',
    url: 'https://image.tmdb.org/t/p/w500/fight-club.jpg',
    timeout: 5000
  });
  assert.equal(calls.length, 1);
});

test('recovers Pantham when TMDB has no IMDb cross-reference by verifying title and year', async () => {
  const calls = [];
  const candidate = await getTmdbPosterCandidate('tt32729408', {
    now: Date.now() + 20_000_000,
    credentials: { apiKey: 'test-key', readToken: '' },
    fetch: async url => {
      const value = new URL(String(url));
      calls.push(value.href);
      if (value.pathname.endsWith('/find/tt32729408')) {
        return jsonResponse({ movie_results: [], tv_results: [] });
      }
      if (value.hostname === 'v3-cinemeta.strem.io' && value.pathname.endsWith('/meta/movie/tt32729408.json')) {
        return jsonResponse({ meta: { id: 'tt32729408', type: 'movie', name: 'Pantham', releaseInfo: '2026' } });
      }
      if (value.pathname.endsWith('/search/movie')) {
        assert.equal(value.searchParams.get('query'), 'Pantham');
        assert.equal(value.searchParams.get('year'), '2026');
        return jsonResponse({ results: [{
          id: 1570366, title: 'Pantham', original_title: 'പന്തം',
          release_date: '2026-11-27', poster_path: '/pantham-search.jpg'
        }] });
      }
      if (value.pathname.endsWith('/movie/1570366')) {
        return jsonResponse({
          id: 1570366, title: 'Pantham', original_title: 'പന്തം',
          release_date: '2026-11-27', poster_path: '/pantham.jpg'
        });
      }
      throw new Error('Unexpected URL: ' + value.href);
    }
  });
  assert.deepEqual(candidate, {
    source: 'TMDB-title-verified',
    url: 'https://image.tmdb.org/t/p/w500/pantham.jpg',
    timeout: 5000
  });
  assert.ok(calls.some(url => url.includes('/find/tt32729408')));
  assert.ok(calls.some(url => url.includes('/search/movie?query=Pantham&year=2026')));
  assert.ok(calls.some(url => url.includes('/movie/1570366')));
});

test('rejects a title match with the wrong year', async () => {
  const candidate = await getTmdbPosterCandidate('tt32729409', {
    now: Date.now() + 30_000_000,
    credentials: { apiKey: 'test-key', readToken: '' },
    fetch: async url => {
      const value = new URL(String(url));
      if (value.pathname.endsWith('/find/tt32729409')) return jsonResponse({ movie_results: [] });
      if (value.hostname === 'v3-cinemeta.strem.io' && value.pathname.endsWith('/meta/movie/tt32729409.json')) {
        return jsonResponse({ meta: { id: 'tt32729409', type: 'movie', name: 'Pantham', releaseInfo: '2026' } });
      }
      if (value.pathname.endsWith('/search/movie')) return jsonResponse({ results: [{
        id: 1570366, title: 'Pantham', release_date: '2025-11-27', poster_path: '/wrong-year.jpg'
      }] });
      throw new Error('Unexpected URL: ' + value.href);
    }
  });
  assert.equal(candidate, null);
});

test('rejects ambiguous exact title/year TMDB matches instead of guessing', async () => {
  const candidate = await getTmdbPosterCandidate('tt32729410', {
    now: Date.now() + 40_000_000,
    credentials: { apiKey: 'test-key', readToken: '' },
    fetch: async url => {
      const value = new URL(String(url));
      if (value.pathname.endsWith('/find/tt32729410')) return jsonResponse({ movie_results: [] });
      if (value.hostname === 'v3-cinemeta.strem.io' && value.pathname.endsWith('/meta/movie/tt32729410.json')) {
        return jsonResponse({ meta: { id: 'tt32729410', type: 'movie', name: 'Pantham', releaseInfo: '2026' } });
      }
      if (value.pathname.endsWith('/search/movie')) return jsonResponse({ results: [
        { id: 1, title: 'Pantham', release_date: '2026-01-01', poster_path: '/one.jpg' },
        { id: 2, title: 'Pantham', release_date: '2026-02-01', poster_path: '/two.jpg' }
      ] });
      throw new Error('Unexpected URL: ' + value.href);
    }
  });
  assert.equal(candidate, null);
});

test('returns null without TMDB credentials', async () => {
  const candidate = await getTmdbPosterCandidate('tt32729408', {
    credentials: { apiKey: '', readToken: '' },
    fetch: async () => { throw new Error('Should not make a request'); }
  });
  assert.equal(candidate, null);
});
