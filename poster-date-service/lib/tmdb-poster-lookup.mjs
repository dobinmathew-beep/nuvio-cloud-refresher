const TMDB = 'https://api.themoviedb.org/3';
const CINEMETA = 'https://v3-cinemeta.strem.io';
const positiveCache = new Map();
const CACHE_MS = 30 * 60 * 1000;
const NEGATIVE_CACHE_MS = 5 * 60 * 1000;

function posterImageUrl(posterPath) {
  if (typeof posterPath !== 'string' || !/^\\/[^/][^?#]*\\.(?:jpe?g|png|webp)$/i.test(posterPath)) return null;
  return 'https://image.tmdb.org/t/p/w500' + posterPath;
}

function normalizedTitle(value) {
  return String(value || '').normalize('NFKC').toLocaleLowerCase('en')
    .replace(/[^\\p{L}\\p{N}]+/gu, '');
}

function yearFrom(value) {
  const match = String(value || '').match(/\\b(?:19|20)\\d{2}\\b/);
  return match ? Number(match[0]) : null;
}

function titleAndYearFromCinemeta(meta, imdbId, expectedType) {
  if (!meta || meta.id !== imdbId || meta.type !== expectedType || !String(meta.name || '').trim()) return null;
  const year = yearFrom(meta.releaseInfo || meta.released || meta.premiered || meta.releaseDate || meta.year);
  if (!year) return null;
  return { name: String(meta.name).trim(), year, mediaType: expectedType === 'series' ? 'tv' : 'movie' };
}

function collectJsonLd(value, output = []) {
  if (Array.isArray(value)) {
    for (const item of value) collectJsonLd(item, output);
  } else if (value && typeof value === 'object') {
    output.push(value);
    if (value['@graph']) collectJsonLd(value['@graph'], output);
  }
  return output;
}

function titleAndYearFromImdbHtml(html) {
  const scripts = String(html || '').matchAll(/<script[^>]*type=["']application\\/ld\\+json["'][^>]*>([\\s\\S]*?)<\\/script>/gi);
  for (const match of scripts) {
    try {
      const nodes = collectJsonLd(JSON.parse(match[1]));
      for (const node of nodes) {
        const types = Array.isArray(node['@type']) ? node['@type'] : [node['@type']];
        const mediaType = types.some(type => ['TVSeries', 'TVMiniSeries'].includes(type)) ? 'tv'
          : types.some(type => ['Movie', 'TVMovie'].includes(type)) ? 'movie' : null;
        const name = String(node.name || '').trim();
        const year = yearFrom(node.datePublished);
        if (mediaType && name && year) return { name, year, mediaType };
      }
    } catch {}
  }
  return null;
}

async function resolveImdbTitleYear(imdbId, fetchImpl) {
  for (const type of ['movie', 'series']) {
    try {
      const response = await fetchImpl(CINEMETA + '/meta/' + type + '/' + encodeURIComponent(imdbId) + '.json', {
        headers: { accept: 'application/json' }, signal: AbortSignal.timeout(4500)
      });
      if (!response.ok) continue;
      const payload = await response.json();
      const identity = titleAndYearFromCinemeta(payload?.meta, imdbId, type);
      if (identity) return identity;
    } catch {}
  }

  try {
    const response = await fetchImpl('https://www.imdb.com/title/' + encodeURIComponent(imdbId) + '/', {
      headers: {
        accept: 'text/html',
        'user-agent': 'Mozilla/5.0 (compatible; NuvioPosterResolver/1.0)'
      },
      signal: AbortSignal.timeout(5000)
    });
    if (response.ok) return titleAndYearFromImdbHtml(await response.text());
  } catch {}
  return null;
}

function matchesIdentity(result, identity, mediaType) {
  const names = mediaType === 'movie'
    ? [result.title, result.original_title]
    : [result.name, result.original_name];
  if (!names.some(name => normalizedTitle(name) === normalizedTitle(identity.name))) return false;
  const date = mediaType === 'movie' ? result.release_date : result.first_air_date;
  const resultYear = yearFrom(date);
  return resultYear === identity.year;
}

async function tmdbJson(path, params, auth, fetchImpl) {
  const url = new URL(TMDB + path);
  for (const [key, value] of Object.entries(params || {})) {
    if (value !== null && value !== undefined && value !== '') url.searchParams.set(key, String(value));
  }
  const headers = { accept: 'application/json' };
  if (auth.readToken) headers.authorization = 'Bearer ' + auth.readToken;
  else url.searchParams.set('api_key', auth.apiKey);
  const response = await fetchImpl(url, { headers, signal: AbortSignal.timeout(6000) });
  if (!response.ok) throw new Error('TMDB poster lookup failed: ' + response.status);
  return response.json();
}

async function searchTmdbByVerifiedTitle(identity, auth, fetchImpl) {
  const types = identity.mediaType ? [identity.mediaType] : ['movie', 'tv'];
  const matches = [];
  for (const mediaType of types) {
    const path = mediaType === 'movie' ? '/search/movie' : '/search/tv';
    const yearKey = mediaType === 'movie' ? 'year' : 'first_air_date_year';
    const payload = await tmdbJson(path, { query: identity.name, [yearKey]: identity.year }, auth, fetchImpl);
    for (const result of payload.results || []) {
      if (matchesIdentity(result, identity, mediaType)) matches.push({ result, mediaType });
    }
  }
  if (matches.length !== 1) return null;

  const { result, mediaType } = matches[0];
  const detail = await tmdbJson('/' + mediaType + '/' + encodeURIComponent(result.id), {}, auth, fetchImpl);
  if (!matchesIdentity({
    title: detail.title,
    original_title: detail.original_title,
    release_date: detail.release_date,
    name: detail.name,
    original_name: detail.original_name,
    first_air_date: detail.first_air_date
  }, identity, mediaType)) return null;

  const imageUrl = posterImageUrl(detail.poster_path || result.poster_path);
  return imageUrl ? { source: 'TMDB-title-verified', url: imageUrl, timeout: 5000 } : null;
}

/**
 * Resolve a TMDB poster for an IMDb ID. The normal TMDB /find external-ID
 * lookup remains first. If TMDB has not linked that IMDb ID, use independently
 * sourced IMDb title/year metadata and require one exact TMDB title/year match.
 * Ambiguous or partial matches deliberately return null.
 */
export async function getTmdbPosterCandidate(imdbId, options = {}) {
  const id = String(imdbId || '');
  if (!/^tt\\d{7,10}$/.test(id)) return null;
  const now = options.now ?? Date.now();
  const cached = positiveCache.get(id);
  if (cached && cached.expiresAt > now) return cached.candidate;

  const auth = options.credentials || {
    apiKey: process.env.TMDB_API_KEY || '',
    readToken: process.env.TMDB_API_READ_ACCESS_TOKEN || ''
  };
  if (!auth.apiKey && !auth.readToken) return null;
  const fetchImpl = options.fetch || fetch;

  try {
    const found = await tmdbJson('/find/' + encodeURIComponent(id), { external_source: 'imdb_id' }, auth, fetchImpl);
    const item = found.movie_results?.[0] || found.tv_results?.[0];
    const imageUrl = posterImageUrl(item?.poster_path);
    if (imageUrl) {
      const candidate = { source: 'TMDB', url: imageUrl, timeout: 5000 };
      positiveCache.set(id, { candidate, expiresAt: now + CACHE_MS });
      return candidate;
    }
  } catch (error) {
    console.warn('[tmdb-poster-fallback-lookup-failed]', JSON.stringify({ imdbId: id, stage: 'external-id', error: error?.message || 'unknown error' }));
  }

  try {
    const identity = await resolveImdbTitleYear(id, fetchImpl);
    if (!identity) {
      positiveCache.set(id, { candidate: null, expiresAt: now + NEGATIVE_CACHE_MS });
      return null;
    }
    const candidate = await searchTmdbByVerifiedTitle(identity, auth, fetchImpl);
    positiveCache.set(id, { candidate, expiresAt: now + (candidate ? CACHE_MS : NEGATIVE_CACHE_MS) });
    while (positiveCache.size > 512) positiveCache.delete(positiveCache.keys().next().value);
    return candidate;
  } catch (error) {
    console.warn('[tmdb-poster-title-fallback-failed]', JSON.stringify({ imdbId: id, error: error?.message || 'unknown error' }));
    positiveCache.set(id, { candidate: null, expiresAt: now + 60 * 1000 });
    return null;
  }
}
