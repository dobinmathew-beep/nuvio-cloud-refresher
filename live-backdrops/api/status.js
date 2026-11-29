const crypto = require("node:crypto");

module.exports = async function handler(req, res) {
  try {
    const lang = String(req.query.lang || "");
    const kind = String(req.query.kind || "");
    const style = String(req.query.style || "");
    const host = req.headers.host || req.headers["x-forwarded-host"];
    if (!host) throw new Error("Request host is unavailable");
    const protocol = req.headers["x-forwarded-proto"] || (String(host).startsWith("localhost") ? "http" : "https");
    const imageUrl = protocol + "://" + host + "/backdrops/" +
      encodeURIComponent(lang) + "/" + encodeURIComponent(kind) + "/" + encodeURIComponent(style) + ".jpg";
    const imageResponse = await fetch(imageUrl, { signal: AbortSignal.timeout(25000) });
    if (!imageResponse.ok) throw new Error("Matching JPEG endpoint returned HTTP " + imageResponse.status);
    const packedStatus = imageResponse.headers.get("x-backdrop-status");
    if (!packedStatus) throw new Error("JPEG endpoint did not provide its matching status metadata");
    const status = JSON.parse(Buffer.from(packedStatus, "base64").toString("utf8"));
    const image = Buffer.from(await imageResponse.arrayBuffer());
    const digest = crypto.createHash("sha256").update(image).digest("hex");
    if (status.hash !== digest || status.bytes !== image.length) {
      throw new Error("JPEG metadata fingerprint did not match the returned image");
    }
    res.setHeader("Cache-Control", "public, s-maxage=300, stale-while-revalidate=900");
    res.setHeader("Access-Control-Allow-Origin", "*");
    res.setHeader("Content-Type", "application/json; charset=utf-8");
    res.status(200).json(status);
  } catch (error) {
    res.setHeader("Cache-Control", "no-store");
    res.status(error.statusCode || 503).json({
      error: "backdrop_status_unavailable",
      message: error.message || "Unable to verify backdrop status"
    });
  }
};
