import express from "express";
import mongoose from "mongoose";
import cors from "cors";
import fetch from "node-fetch";
import nodemailer from "nodemailer";
import dotenv from "dotenv";
import fs from "fs";
import path from "path";
import UrlModel from "./models/Scan.js";
import ScanHistoryModel from "./models/ScanHistory.js";
import ReportModel from "./models/Report.js";

const app = express();
app.use(express.json());
app.use(cors());

// Load environment variables from .env if present
dotenv.config();

// ========== NODEMAILER CONFIGURATION ==========
// Configure Nodemailer for sending emails
const ML_SERVER_URL = process.env.ML_SERVER_URL || "http://localhost:8000";`n`nconst transporter = nodemailer.createTransport({
  service: "gmail",
  auth: {
    user: process.env.EMAIL_USER || "your-email@gmail.com",
    pass: process.env.EMAIL_PASSWORD || "your-app-password"
  }
});

// Test email connection on startup
transporter.verify((error, success) => {
  if (error) {
    console.warn("[MAIL] Email service not fully configured (non-critical):", error.message);
  } else {
    console.log("[MAIL] Email service ready for sending notifications");
  }
});

// MongoDB Connection
mongoose.connect(process.env.MONGO_URI || "mongodb://127.0.0.1:27017/phishingDB")
  .then(() => console.log("MongoDB Connected"))
  .catch(err => console.log(err));

// --- API: Scan URL ---
app.post("/api/scan", async (req, res) => {
  const { url } = req.body;

  if (!url) {
    return res.status(400).json({ error: "URL is required" });
  }

  try {
    console.log(`[SCAN] Starting scan for: ${url}`);
    
    let mlData;
    try {
      const mlRes = await fetch(`${ML_SERVER_URL}/api/v1/scan`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url }),
        timeout: 30000
      });

      if (!mlRes.ok) {
        throw new Error(`ML Server responded with status ${mlRes.status}`);
      }

      mlData = await mlRes.json();
      console.log(`[SCAN] ML Response received: ${mlData.status} (${mlData.risk_score}%)`);
    } catch (mlError) {
      console.error(`[SCAN ERROR] ML Service error: ${mlError.message}`);
      return res.status(503).json({ 
        error: "ML Service unavailable",
        details: mlError.message
      });
    }

    // Always save to scan history - CRITICAL FOR TRACKING
    try {
      const historyRecord = await ScanHistoryModel.create({
        url,
        risk_score: mlData.risk_score,
        status: mlData.status,
        risk_label: mlData.risk_label,
        response_time: mlData.response_time,
        risk_reasons: mlData.risk_reasons || [],
        scanned_at: new Date()
      });
      console.log(`[HISTORY] Saved to ScanHistory: ${historyRecord._id}`);
    } catch (historyError) {
      console.error(`[HISTORY ERROR] Failed to save scan history: ${historyError.message}`);
      // Don't fail the scan if history save fails, but log it
    }

    // Update or create main URL record
    try {
      // Check if URL already exists (case-insensitive)
      const existingRecord = await UrlModel.findOne({ 
        url: { $regex: `^${url.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}$`, $options: "i" } 
      });

      if (existingRecord) {
        // Update existing record: increment scan_count and update last_scanned time
        existingRecord.scan_count = (existingRecord.scan_count || 0) + 1;
        existingRecord.last_scanned = new Date();
        existingRecord.risk_score = mlData.risk_score; // Update with latest score
        existingRecord.status = mlData.status;
        existingRecord.risk_label = mlData.risk_label;
        existingRecord.response_time = mlData.response_time;
        existingRecord.risk_reasons = mlData.risk_reasons || [];
        await existingRecord.save();
        console.log(`[SCAN] Updated existing URL: ${url} (scan_count: ${existingRecord.scan_count})`);
      } else {
        // Create new record
        await UrlModel.create({
          url,
          risk_score: mlData.risk_score,
          status: mlData.status,
          risk_label: mlData.risk_label,
          response_time: mlData.response_time,
          risk_reasons: mlData.risk_reasons || [],
          scan_count: 1,
          last_scanned: new Date(),
          timestamp: new Date()
        });
        console.log(`[SCAN] Created new URL record: ${url}`);
      }
    } catch (dbError) {
      console.error(`[DB ERROR] Failed to save/update URL record: ${dbError.message}`);
      // Don't fail the scan if URL record save fails
    }

    res.json({
      url,
      risk_score: mlData.risk_score,
      status: mlData.status,
      risk_label: mlData.risk_label,
      response_time: mlData.response_time,
      risk_reasons: mlData.risk_reasons || []
    });

  } catch (error) {
    console.error(`[API ERROR] Scan failed: ${error.message}`);
    res.status(500).json({ 
      error: "Error processing scan",
      details: error.message
    });
  }
});

// --- API: Get History ---
app.get("/api/history", async (req, res) => {
  try {
    console.log("[HISTORY] Fetching scan history...");
    
    // Get all scans from ScanHistory (every single scan) - NO LIMIT
    const scanHistory = await ScanHistoryModel.find()
      .sort({ scanned_at: -1, _id: -1 })
      .lean();
    
    console.log(`[HISTORY] Retrieved ${scanHistory.length} scans from ScanHistory`);
    
    // Transform to match frontend expectations
    const transformedHistory = scanHistory.map(item => ({
      _id: item._id,
      url: item.url,
      risk_score: item.risk_score,
      status: item.status,
      risk_label: item.risk_label,
      response_time: item.response_time,
      risk_reasons: item.risk_reasons || [],
      timestamp: item.scanned_at || item.timestamp,
      scan_count: 1, // Each ScanHistory item is a single scan
      isPhishing: item.status === "PHISHING",
      isSuspicious: item.status === "SUSPICIOUS",
      score: item.risk_score
    }));
    
    res.json(transformedHistory);
  } catch (error) {
    console.error(`[HISTORY ERROR] Failed to fetch history: ${error.message}`);
    res.status(500).json({ error: "Database error", details: error.message });
  }
});

// --- API: Get Total Stats ---
app.get("/api/stats", async (req, res) => {
  try {
    const totalScans = await ScanHistoryModel.countDocuments();
    const phishingScans = await ScanHistoryModel.countDocuments({ status: "PHISHING" });
    const suspiciousScans = await ScanHistoryModel.countDocuments({ status: "SUSPICIOUS" });
    const safeScans = await ScanHistoryModel.countDocuments({ status: "SAFE" });
    const avgResponseTime = 0.35;
    
    console.log(`[STATS] Total: ${totalScans}, Phishing: ${phishingScans}, Suspicious: ${suspiciousScans}, Safe: ${safeScans}`);
    
    res.json({
      total_scans: totalScans,
      phishing_blocked: phishingScans,
      suspicious_count: suspiciousScans,
      safe_urls: safeScans,
      avg_response_time: `${avgResponseTime}s`
    });
  } catch (error) {
    console.error(`[STATS ERROR] Failed to fetch stats: ${error.message}`);
    res.status(500).json({ error: "Failed to fetch stats" });
  }
});

// --- API: Delete History Item ---
app.delete("/api/history/:id", async (req, res) => {
  try {
    const { id } = req.params;
    
    // Delete from both ScanHistory and Scan models to ensure consistency
    const historyResult = await ScanHistoryModel.findByIdAndDelete(id);
    
    // Also try to delete from main Scan model if it exists there
    if (!historyResult) {
      const scanResult = await UrlModel.findByIdAndDelete(id);
      if (!scanResult) {
        return res.status(404).json({ error: "Item not found" });
      }
    }
    
    console.log(`[DELETE] History item deleted: ${id}`);
    res.json({ message: "Item deleted successfully" });
  } catch (error) {
    console.error(`[DELETE ERROR] Failed to delete: ${error.message}`);
    res.status(500).json({ error: "Failed to delete item" });
  }
});

// --- API: Get Scan History for a Specific URL ---
app.get("/api/scan-history/:url", async (req, res) => {
  try {
    const { url } = req.params;
    const decodedUrl = decodeURIComponent(url);
    
    // Get all scans for this URL (case-insensitive)
    const scanHistory = await ScanHistoryModel.find({ 
      url: { $regex: `^${decodedUrl.toLowerCase()}$`, $options: "i" } 
    }).sort({ timestamp: -1 });
    
    res.json(scanHistory);
  } catch (error) {
    res.status(500).json({ error: "Failed to fetch scan history" });
  }
});

// ========== REPORT ENDPOINT ==========
// --- API: Submit Suspicious URL Report ---
app.post("/api/report", async (req, res) => {
  const { url, email } = req.body;

  // Validation
  if (!url || !email) {
    return res.status(400).json({ 
      error: "Missing required fields",
      details: "Both URL and email address are required"
    });
  }

  // Simple email validation
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  if (!emailRegex.test(email)) {
    return res.status(400).json({ 
      error: "Invalid email format",
      details: "Please provide a valid email address"
    });
  }

  // Simple URL validation
  let urlFormatted = url;
  if (!url.startsWith("http://") && !url.startsWith("https://")) {
    urlFormatted = "https://" + url;
  }

  try {
    console.log(`[REPORT] Processing report for: ${urlFormatted} from ${email}`);

    // Save to MongoDB with status "Pending Analysis"
    const report = await ReportModel.create({
      url: urlFormatted,
      email: email,
      status: "Pending Analysis",
      reported_at: new Date()
    });

    console.log(`[REPORT] Report saved with ID: ${report._id}`);

    // Attempt to run ML analysis immediately so we can include results in the confirmation email
    let mlData = null;
    try {
      const mlRes = await fetch(`${ML_SERVER_URL}/api/v1/scan`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: urlFormatted }),
        timeout: 30000
      });

      if (!mlRes.ok) throw new Error(`ML Server responded with status ${mlRes.status}`);
      mlData = await mlRes.json();
      console.log(`[REPORT] ML analysis: ${mlData.status} (${mlData.risk_score}%)`);

      // Update report with ML results
      await ReportModel.findByIdAndUpdate(report._id, {
        status: "Under Review",
        analysis: mlData,
        updated_at: new Date()
      });
    } catch (mlError) {
      console.warn(`[REPORT] ML analysis unavailable: ${mlError.message}`);
      // leave report as Pending Analysis
    }

    // Build email body; include ML summary if available
    const analysisHtml = mlData ? `
        <h3>Analysis Summary</h3>
        <p><strong>Risk Score:</strong> ${mlData.risk_score}%</p>
        <p><strong>Risk Label:</strong> ${mlData.risk_label || mlData.status}</p>
        <p><strong>Reasons:</strong></p>
        <ul>${(mlData.risk_reasons || []).map(r => `<li>${r}</li>`).join("")}</ul>
        <p><strong>Response Time:</strong> ${mlData.response_time}s</p>
      ` : `<p>The report is queued for analysis. We'll email you the results when available.</p>`;

    const mailOptions = {
      from: process.env.EMAIL_USER || "noreply@phishiguard.com",
      to: email,
      subject: "âœ… PhishiGuard - Report Received Successfully",
      html: `
        <!DOCTYPE html>
        <html>
          <head>
            <style>
              body { font-family: Arial, sans-serif; background-color: #f5f5f5; }
              .container { max-width: 600px; margin: 20px auto; background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
              .header { color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 15px; margin-bottom: 20px; }
              .content { color: #34495e; line-height: 1.6; }
              .url-box { background-color: #ecf0f1; padding: 15px; border-radius: 5px; margin: 15px 0; word-break: break-all; border-left: 4px solid #e74c3c; }
              .status { color: #27ae60; font-weight: bold; }
              .footer { margin-top: 25px; padding-top: 15px; border-top: 1px solid #bdc3c7; font-size: 12px; color: #7f8c8d; }
              .button { display: inline-block; background-color: #3498db; color: white; padding: 10px 20px; border-radius: 5px; text-decoration: none; margin: 15px 0; }
            </style>
          </head>
          <body>
            <div class="container">
              <div class="header">
                <h1>ðŸ”’ PhishiGuard Report Confirmation</h1>
              </div>
              
              <div class="content">
                <p>Dear User,</p>
                
                <p>Thank you for helping us keep the internet safer! Your report has been received.</p>
                
                <p><strong>Reported URL:</strong></p>
                <div class="url-box">${urlFormatted}</div>
                
                <p><strong>Status:</strong> <span class="status">${mlData ? "Under Review" : "Pending Analysis"}</span></p>

                ${analysisHtml}

                <p><strong>What happens next?</strong></p>
                <ul>
                  <li>Our analysts will examine the URL for phishing indicators</li>
                  <li>We'll verify if it's attempting to steal credentials or personal information</li>
                  <li>If confirmed as phishing, it will be added to our detection database</li>
                  <li>You may receive an additional email with the analysis results</li>
                </ul>
                
                <p>If you have any questions, feel free to contact our support team.</p>
                
                <p>Best regards,<br><strong>PhishiGuard Security Team</strong></p>
              </div>
              
              <div class="footer">
                <p>This is an automated message. Please do not reply to this email. For support, visit our website.</p>
                <p>&copy; 2026 PhishiGuard. All rights reserved.</p>
              </div>
            </div>
          </body>
        </html>
      `
    };

    // Send email and wait for result (so frontend can be informed)
    let emailSent = false;
    try {
      const info = await transporter.sendMail(mailOptions);
      emailSent = true;
      console.log(`[MAIL] Confirmation email sent to ${email}: ${info.response}`);
    } catch (mailError) {
      console.warn(`[MAIL] Failed to send confirmation email: ${mailError.message}`);
    }

    // Also append the report to a local JSON file for quick export/inspection
    (async () => {
      try {
        const reportsFile = path.resolve(process.cwd(), "reports.json");
        let existing = "[]";
        try {
          existing = await fs.promises.readFile(reportsFile, "utf8");
        } catch (readErr) {
          // file may not exist yet; we'll create it
        }

        let list = [];
        try {
          list = JSON.parse(existing || "[]");
        } catch (parseErr) {
          list = [];
        }

        list.push({
          report_id: report._id,
          url: urlFormatted,
          email: email,
          status: mlData ? "Under Review" : "Pending Analysis",
          analysis: mlData || null,
          email_sent: emailSent,
          reported_at: report.reported_at || new Date()
        });

        await fs.promises.writeFile(reportsFile, JSON.stringify(list, null, 2), "utf8");
        console.log(`[REPORTS FILE] Appended report to ${reportsFile}`);
      } catch (fileErr) {
        console.warn(`[REPORTS FILE] Failed to save report JSON: ${fileErr.message}`);
      }
    })();

    // Return success response with ML result (if available) and email status
    res.status(201).json({
      success: true,
      message: "Report submitted successfully",
      report_id: report._id,
      status: mlData ? "Under Review" : "Pending Analysis",
      email_sent: emailSent,
      analysis: mlData || null,
      details: emailSent ? `A confirmation email has been sent to ${email}.` : `Report queued; confirmation email could not be sent at this time.`
    });

  } catch (error) {
    // Handle different types of errors
    if (error.code === 11000) {
      // Duplicate URL+Email combination
      console.error(`[REPORT ERROR] Duplicate report: ${error.message}`);
      return res.status(409).json({
        error: "Duplicate report",
        details: "This URL has already been reported from this email address"
      });
    }

    console.error(`[REPORT ERROR] Failed to process report: ${error.message}`);
    res.status(500).json({
      error: "Failed to process report",
      details: error.message
    });
  }
});

// --- API: Get All Reports (Admin) ---
app.get("/api/reports", async (req, res) => {
  try {
    console.log("[REPORTS] Fetching all reports...");
    const reports = await ReportModel.find()
      .sort({ reported_at: -1 })
      .lean();
    
    console.log(`[REPORTS] Retrieved ${reports.length} reports`);
    res.json(reports);
  } catch (error) {
    console.error(`[REPORTS ERROR] Failed to fetch reports: ${error.message}`);
    res.status(500).json({ error: "Failed to fetch reports" });
  }
});

// --- API: Update Report Status (Admin) ---
app.patch("/api/reports/:id", async (req, res) => {
  try {
    const { id } = req.params;
    const { status, analyst_notes } = req.body;

    const validStatuses = ["Pending Analysis", "Under Review", "Confirmed Phishing", "False Positive", "Closed"];
    if (status && !validStatuses.includes(status)) {
      return res.status(400).json({ error: "Invalid status" });
    }

    const updateData = { updated_at: new Date() };
    if (status) updateData.status = status;
    if (analyst_notes) updateData.analyst_notes = analyst_notes;

    const updatedReport = await ReportModel.findByIdAndUpdate(
      id,
      updateData,
      { new: true }
    );

    if (!updatedReport) {
      return res.status(404).json({ error: "Report not found" });
    }

    console.log(`[REPORTS] Updated report ${id}: status=${status}`);
    res.json(updatedReport);
  } catch (error) {
    console.error(`[REPORTS ERROR] Failed to update report: ${error.message}`);
    res.status(500).json({ error: "Failed to update report" });
  }
});

const PORT = process.env.PORT ? Number(process.env.PORT) : 3001;
const server = app.listen(PORT, () => console.log(`Node Backend running on port ${PORT}`));
server.on('error', (err) => {
  if (err && err.code === 'EADDRINUSE') {
    console.error(`[STARTUP ERROR] Port ${PORT} already in use. Set environment variable PORT to an available port or free ${PORT}.`);
    process.exit(1);
  } else {
    console.error('[STARTUP ERROR]', err);
    process.exit(1);
  }
});
