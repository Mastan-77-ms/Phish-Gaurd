import mongoose from "mongoose";

const ReportSchema = new mongoose.Schema({
  url: { type: String, required: true },
  email: { type: String, required: true },
  status: { type: String, default: "Pending Analysis", enum: ["Pending Analysis", "Under Review", "Confirmed Phishing", "False Positive", "Closed"] },
  risk_score: { type: Number, default: null },
  analysis: { type: mongoose.Schema.Types.Mixed, default: null },
  reported_at: { type: Date, default: Date.now },
  analyst_notes: { type: String, default: "" },
  updated_at: { type: Date, default: Date.now }
});

export default mongoose.model("Report", ReportSchema);
