const { getBackdrop } = require("../lib/renderer");

module.exports = async function handler(req, res) {
  try {
    const lang = String(req.query.lang || "");
    const kind = String(req.query.kind || "");
    const style = String(req.query.style || "");
    const result = await getBackdrop(lang, kind, style);
    const packedStatus = Buffer.from(JSON.stringify(result.status), "utf8").toString("base64");
    res.setHeader("Cache-Control", "public, s-maxage=900, stale-while-revalidate=3600");
    res.setHeader("Access-Control-Allow-Origin", "*");
    res.setHeader("Access-Control-Expose-Headers", "X-Backdrop-Status");
    res.setHeader("X-Backdrop-Status", packedStatus);
    res.setHeader("Content-Type", "image/jpeg");
    res.setHeader("Content-Length", String(result.image.length));
    res.status(200).send(result.image);
  } catch (error) {
    res.setHeader("Cache-Control", "no-store");
    res.status(error.statusCode || 503).json({
      error: "backdrop_image_unavailable",
      message: error.message || "Unable to render backdrop"
    });
  }
};
