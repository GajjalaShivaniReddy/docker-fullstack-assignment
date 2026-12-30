const express = require("express");
const path = require("path");

const app = express();
const PORT = parseInt(process.env.PORT || "3000", 10);
const BACKEND_URL = (process.env.BACKEND_URL || "http://localhost:5000").replace(/\/+$/, "");

app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use(express.static(path.join(__dirname, "public")));

app.get("/health", async (req, res) => {
  try {
    const response = await fetch(`${BACKEND_URL}/health`, {
      signal: AbortSignal.timeout(3000),
    });
    const backendData = await response.json();
    res.status(200).json({
      status: "healthy",
      service: "express-frontend",
      backendUrl: BACKEND_URL,
      backend: backendData,
    });
  } catch (err) {
    res.status(200).json({
      status: "degraded",
      service: "express-frontend",
      backendUrl: BACKEND_URL,
      backend: { status: "unreachable", error: err.message },
    });
  }
});

app.post("/api/submit", async (req, res) => {
  try {
    const response = await fetch(`${BACKEND_URL}/submit`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(req.body),
      signal: AbortSignal.timeout(5000),
    });
    const data = await response.json();
    res.status(response.status).json(data);
  } catch (err) {
    res.status(502).json({
      status: "error",
      error: `Failed to connect to Flask backend at ${BACKEND_URL}`,
      details: err.message,
    });
  }
});

app.post("/api/process", async (req, res) => {
  try {
    const response = await fetch(`${BACKEND_URL}/process`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(req.body),
      signal: AbortSignal.timeout(5000),
    });
    const data = await response.json();
    res.status(response.status).json(data);
  } catch (err) {
    res.status(502).json({
      status: "error",
      error: `Failed to connect to Flask backend at ${BACKEND_URL}`,
      details: err.message,
    });
  }
});

app.get("/api/submissions", async (req, res) => {
  try {
    const response = await fetch(`${BACKEND_URL}/submissions`, {
      signal: AbortSignal.timeout(5000),
    });
    const data = await response.json();
    res.status(response.status).json(data);
  } catch (err) {
    res.status(502).json({
      status: "error",
      error: `Failed to fetch submissions from ${BACKEND_URL}`,
      details: err.message,
    });
  }
});

app.get("/", (req, res) => {
  res.sendFile(path.join(__dirname, "public", "index.html"));
});

app.listen(PORT, "0.0.0.0", () => {
  console.log(`Express frontend running at http://0.0.0.0:${PORT}`);
  console.log(`Connected to Flask backend at ${BACKEND_URL}`);
});
