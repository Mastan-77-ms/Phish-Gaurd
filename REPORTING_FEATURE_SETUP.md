# PhishiGuard Reporting Feature - Complete Setup Guide

## Overview
A comprehensive URL reporting system that allows users to submit suspicious URLs with email confirmation and backend analysis queue.

---

## 🎯 Features Implemented

### Frontend (React)
- ✅ **ReportForm Component** - Professional form with two inputs (URL + Email)
- ✅ **Email Validation** - Client-side regex validation
- ✅ **Error Handling** - User-friendly error messages
- ✅ **Success Feedback** - Confirmation message with email display
- ✅ **Loading States** - Animated submit button
- ✅ **Responsive Design** - Works on mobile and desktop
- ✅ **Dark/Light Theme Support** - Integrated with existing theme system
- ✅ **Report Page** - Dedicated /report route

### Backend (Node.js/Express)
- ✅ **MongoDB Schema** - Report model with status tracking
- ✅ **POST /api/report Endpoint** - Accepts and validates reports
- ✅ **Nodemailer Integration** - Sends HTML confirmation emails
- ✅ **Error Handling** - Validates emails, URLs, and handles DB errors
- ✅ **Admin Endpoints** - GET /api/reports and PATCH /api/reports/:id
- ✅ **Duplicate Prevention** - Handles duplicate URL+Email combinations

---

## 📋 Setup Instructions

### 1. **Backend Setup**

#### Step 1: Install Nodemailer
```bash
cd backend/backend
npm install nodemailer
```

#### Step 2: Configure Environment Variables

Create a `.env` file in `backend/backend/`:

```env
EMAIL_USER=your-email@gmail.com
EMAIL_PASSWORD=your-app-specific-password
```

**For Gmail:**
1. Enable 2-Factor Authentication
2. Generate an App Password: https://myaccount.google.com/apppasswords
3. Use the generated password (without spaces)

**For Other Email Providers:**
- Outlook: Use app-specific password from account settings
- SendGrid: Update transporter config with SMTP credentials
- AWS SES: Configure IAM credentials

#### Step 3: Update Imports in server.js
The imports have already been added:
```javascript
import nodemailer from "nodemailer";
import ReportModel from "./models/Report.js";
```

#### Step 4: Start Backend
```bash
npm start
```
Server runs on `http://localhost:3001`

---

### 2. **Frontend Setup**

#### Step 1: Create Component Files
Files already created:
- `src/components/ReportForm.jsx` - Form component
- `src/components/ReportForm.css` - Styling
- `src/pages/Report.jsx` - Report page wrapper
- `src/pages/Report.css` - Page styling

#### Step 2: Update App.jsx
Already updated with:
```jsx
import Report from "./pages/Report";
// Added route: <Route path="/report" element={<Report />} />
```

#### Step 3: Update Navigation.jsx
Already updated with Report navigation link:
```jsx
<Link to="/report" className="nav-link">
  <span className="nav-icon">🚨</span>
  <span className="nav-text">Report</span>
</Link>
```

#### Step 4: Start Frontend
```bash
npm run dev
```
Frontend runs on `http://localhost:5173`

---

## 🔌 API Endpoints

### 1. **Submit Report (User)**
**POST** `/api/report`

**Request:**
```json
{
  "url": "https://suspicious-site.com",
  "email": "user@example.com"
}
```

**Response (Success):**
```json
{
  "success": true,
  "message": "Report submitted successfully",
  "report_id": "507f1f77bcf86cd799439011",
  "status": "Pending Analysis",
  "email_sent": true,
  "details": "Thank you for reporting this link. A confirmation email has been sent to user@example.com."
}
```

**Response (Error - Invalid Email):**
```json
{
  "error": "Invalid email format",
  "details": "Please provide a valid email address"
}
```

**Response (Error - Missing Fields):**
```json
{
  "error": "Missing required fields",
  "details": "Both URL and email address are required"
}
```

---

### 2. **Get All Reports (Admin)**
**GET** `/api/reports`

**Response:**
```json
[
  {
    "_id": "507f1f77bcf86cd799439011",
    "url": "https://suspicious-site.com",
    "email": "user@example.com",
    "status": "Pending Analysis",
    "risk_score": null,
    "reported_at": "2026-01-28T10:30:00.000Z",
    "analyst_notes": "",
    "updated_at": "2026-01-28T10:30:00.000Z"
  }
]
```

---

### 3. **Update Report Status (Admin)**
**PATCH** `/api/reports/:id`

**Request:**
```json
{
  "status": "Confirmed Phishing",
  "analyst_notes": "This site is phishing for bank credentials"
}
```

**Valid Statuses:**
- `Pending Analysis` (default)
- `Under Review`
- `Confirmed Phishing`
- `False Positive`
- `Closed`

**Response:**
```json
{
  "_id": "507f1f77bcf86cd799439011",
  "url": "https://suspicious-site.com",
  "email": "user@example.com",
  "status": "Confirmed Phishing",
  "analyst_notes": "This site is phishing for bank credentials",
  "updated_at": "2026-01-28T11:00:00.000Z"
}
```

---

## 📧 Email Template

Users receive an HTML confirmation email with:
- ✅ Report received confirmation
- 🔒 Professional security branding
- 📧 Reported URL display
- ⏱️ Expected analysis timeline (24-48 hours)
- 📋 What happens next explanation

Email styling includes:
- Professional header with PhishiGuard branding
- Status badge (Pending Analysis)
- Clear instructions for user
- Footer with company information

---

## 🗄️ Database Schema

### Report Collection
```javascript
{
  _id: ObjectId,
  url: String (required),
  email: String (required),
  status: String (enum: ["Pending Analysis", "Under Review", "Confirmed Phishing", "False Positive", "Closed"]),
  risk_score: Number (optional),
  reported_at: Date (default: now),
  analyst_notes: String (default: ""),
  updated_at: Date (default: now)
}
```

**Indexes:**
- `email` - for filtering by user
- `url` - for checking duplicates
- `status` - for admin dashboard filtering
- `reported_at` - for timeline sorting

---

## ✅ Error Handling

### Frontend Validation
1. **Empty URL** → "Please enter a URL"
2. **Empty Email** → "Please enter your email address"
3. **Invalid Email Format** → "Please enter a valid email address"
4. **Network Error** → "Network error. Please try again."

### Backend Validation
1. **Missing Fields** → 400 Bad Request
2. **Invalid Email Format** → 400 Bad Request
3. **Invalid URL Format** → Automatically adds protocol
4. **Database Error** → 500 Internal Server Error
5. **Duplicate Report** → 409 Conflict (same URL + Email)
6. **Email Send Failure** → Logged but doesn't fail the report

---

## 🧪 Testing

### Manual Testing Steps

#### 1. **Test Form Validation**
```
1. Go to http://localhost:5173/report
2. Click Submit without entering data
3. Verify error messages appear
4. Enter invalid email: "notanemail"
5. Verify error: "Please enter a valid email address"
```

#### 2. **Test Successful Report**
```
1. Enter URL: https://fake-bank.com
2. Enter Email: testuser@example.com
3. Click Submit
4. Verify success message
5. Check email for confirmation
```

#### 3. **Test Backend Directly**
```bash
curl -X POST http://localhost:3001/api/report \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://test-phishing.com",
    "email": "test@example.com"
  }'
```

#### 4. **Check Reports via API**
```bash
curl http://localhost:3001/api/reports
```

---

## 🔧 Troubleshooting

### Issue: Emails not sending
**Solution:**
1. Verify EMAIL_USER and EMAIL_PASSWORD in .env
2. Check Gmail App Password is correctly generated
3. Check backend logs for email errors
4. Ensure port 587 is not blocked by firewall

### Issue: "MongoDB connected" but reports not saving
**Solution:**
1. Verify MongoDB is running: `mongosh`
2. Check database name: `phishingDB`
3. Verify Report model is imported correctly
4. Check backend console for database errors

### Issue: Frontend can't reach backend
**Solution:**
1. Verify backend is running on port 3001
2. Check CORS settings in server.js
3. Ensure frontend is sending requests to `http://localhost:3001`
4. Check browser console for network errors

### Issue: Report form not appearing
**Solution:**
1. Verify Report.jsx is created in `src/pages/`
2. Verify ReportForm.jsx is created in `src/components/`
3. Verify routes added to App.jsx
4. Verify Navigation.jsx updated with Report link
5. Restart frontend dev server

---

## 📊 Admin Dashboard Integration (Optional)

To add admin functionality for viewing and managing reports:

```jsx
// In a new AdminPanel.jsx
import { useState, useEffect } from "react";

export default function AdminPanel() {
  const [reports, setReports] = useState([]);

  useEffect(() => {
    fetch("http://localhost:3001/api/reports")
      .then(res => res.json())
      .then(data => setReports(data));
  }, []);

  const updateReport = async (id, status) => {
    const res = await fetch(`http://localhost:3001/api/reports/${id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status })
    });
    const updated = await res.json();
    setReports(reports.map(r => r._id === id ? updated : r));
  };

  return (
    <div>
      <h2>Reported URLs</h2>
      {reports.map(report => (
        <div key={report._id}>
          <p>{report.url} - {report.email}</p>
          <select value={report.status} onChange={(e) => updateReport(report._id, e.target.value)}>
            <option>Pending Analysis</option>
            <option>Under Review</option>
            <option>Confirmed Phishing</option>
            <option>False Positive</option>
            <option>Closed</option>
          </select>
        </div>
      ))}
    </div>
  );
}
```

---

## 📈 Future Enhancements

1. **Email Verification** - Verify user email before processing
2. **Rate Limiting** - Prevent spam reports from single user
3. **Report Analysis** - Auto-scan reported URL with ML model
4. **Webhook Integration** - Notify external services of confirmed phishing
5. **Report Analytics** - Dashboard showing report trends
6. **Attachment Support** - Allow users to upload screenshots
7. **SMS Notifications** - Alert users when analysis is complete
8. **Multi-language Support** - Translations for email templates

---

## ✨ Summary

The PhishGuard Reporting Feature is now fully functional with:
- ✅ Professional React form component
- ✅ Nodemailer email confirmation system
- ✅ MongoDB report storage with status tracking
- ✅ Admin APIs for managing reports
- ✅ Comprehensive error handling
- ✅ Responsive UI with dark/light theme support
- ✅ Complete testing and troubleshooting guide

**Start using it now:** Navigate to `http://localhost:5173/report` after starting both frontend and backend servers!
