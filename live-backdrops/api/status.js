const { getBackdrop } = require("../lib/renderer");

module.exports = async function handler(req, res) {
  try {
    const lang = String(req.query.lang || "");
    const kind = String(req.query.kind || "");
    const style = String(req.query.style || "");
    const result = await getBackdrop(lang, kind, style);
    res.setHeader("Cache-Control", "public, s-maxage=900, stale-while-revalidate=3600");
    res.setHeader("Access-Control-Allow-Origin", "*");
    res.setHeader("Content-Type", "application/json; charset=utf-8");
    res.status(200).json(result.status);
  } catch (error) {
    res.setHeader("Cache-Control", "no-store");
    res.status(error.statusCode || 503).json({
      error: "backdrop_status_unavailable",
      message: error.message || "Unable to build backdrop status"
    });
  }
};
