import { useState } from "react";
import "./ReportForm.css";

export default function ReportForm() {
  const [formData, setFormData] = useState({
    url: "",
    email: ""
  });
  
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState(null);
  const [messageType, setMessageType] = useState(""); // "success", "error", "info"

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const validateForm = () => {
    if (!formData.url.trim()) {
      setMessage("Please enter a URL");
      setMessageType("error");
      return false;
    }

    if (!formData.email.trim()) {
      setMessage("Please enter your email address");
      setMessageType("error");
      return false;
    }

    // Simple email validation
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(formData.email)) {
      setMessage("Please enter a valid email address");
      setMessageType("error");
      return false;
    }

    return true;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }

    setLoading(true);
    setMessage(null);

    try {
      const response = await fetch("http://localhost:3001/api/report", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify(formData)
      });

      const data = await response.json();

      if (!response.ok) {
        setMessage(data.details || data.error || "Failed to submit report");
        setMessageType("error");
        return;
      }

      setMessage(`✅ ${data.message} Check your email at ${formData.email} for confirmation.`);
      setMessageType("success");
      
      // Clear form
      setFormData({
        url: "",
        email: ""
      });

      // Clear success message after 5 seconds
      setTimeout(() => {
        setMessage(null);
      }, 5000);

    } catch (error) {
      console.error("Error submitting report:", error);
      setMessage("Network error. Please try again.");
      setMessageType("error");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="report-form-container">
      <div className="report-form-card">
        <div className="report-header">
          <h2>🚨 Report Suspicious URL</h2>
          <p>Help us identify phishing threats. Report suspicious links for immediate analysis.</p>
        </div>

        <form onSubmit={handleSubmit} className="report-form">
          <div className="form-group">
            <label htmlFor="url">Suspicious URL *</label>
            <input
              type="text"
              id="url"
              name="url"
              placeholder="Enter the suspicious URL (e.g., https://suspicious-site.com)"
              value={formData.url}
              onChange={handleInputChange}
              disabled={loading}
              className="form-input"
            />
            <small className="form-hint">Enter the complete URL including http:// or https://</small>
          </div>

          <div className="form-group">
            <label htmlFor="email">Your Email Address *</label>
            <input
              type="email"
              id="email"
              name="email"
              placeholder="Enter your email address"
              value={formData.email}
              onChange={handleInputChange}
              disabled={loading}
              className="form-input"
            />
            <small className="form-hint">We'll send a confirmation email once your report is received</small>
          </div>

          {message && (
            <div className={`form-message message-${messageType}`}>
              {message}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className={`submit-btn ${loading ? "loading" : ""}`}
          >
            {loading ? "Submitting..." : "Submit Report"}
          </button>
        </form>

        <div className="report-info">
          <div className="info-item">
            <span className="info-icon">🔍</span>
            <p><strong>Analyzed by Experts:</strong> Our security team manually reviews each report</p>
          </div>
          <div className="info-item">
            <span className="info-icon">📧</span>
            <p><strong>Email Confirmation:</strong> You'll receive a confirmation email immediately</p>
          </div>
          <div className="info-item">
            <span className="info-icon">🛡️</span>
            <p><strong>Added to Database:</strong> Confirmed threats are added to our detection system</p>
          </div>
        </div>
      </div>
    </div>
  );
}
