# 🚨 PhishiGuard Reporting Feature - QUICK START

## What's New?
Users can now report suspicious URLs and receive automatic email confirmations. Reports are stored in MongoDB with admin status tracking.

---

## ⚡ 3-Minute Setup

### Step 1: Configure Email (2 minutes)
```bash
# For Gmail users:
# 1. Go to: https://myaccount.google.com/apppasswords
# 2. Select: Mail + Windows (or your OS)
# 3. Copy the 16-character password
# 4. Create file: backend/backend/.env
```

**File: `backend/backend/.env`**
```
EMAIL_USER=your-email@gmail.com
EMAIL_PASSWORD=xxxxxxxxxxxxxxxx
```

### Step 2: Install & Start (1 minute)
```bash
# Terminal 1 - Backend
cd backend/backend
npm install
npm start

# Terminal 2 - Frontend
cd frontend/phish-app2
npm run dev
```

### Step 3: Use It!
- Open: http://localhost:5173/report
- Fill form: URL + Email
- Click: Submit
- Check: Email for confirmation

---

## 🎯 User Flow

```
1. User clicks "Report" in navigation 🚨
   ↓
2. Form opens (URL + Email fields)
   ↓
3. User enters data + submits
   ↓
4. Frontend validates input
   ↓
5. Backend receives report
   ↓
6. Saves to MongoDB (status: "Pending Analysis")
   ↓
7. Sends confirmation email to user
   ↓
8. Returns success message
```

---

## 📧 Confirmation Email Shows

✅ Report Received Successfully  
📧 Reported URL: [user's URL]  
⏱️ Status: Pending Analysis  
📋 What Happens Next (24-48 hours)  

---

## 🛠️ API Quick Reference

### Submit Report
```bash
POST http://localhost:3001/api/report
{
  "url": "https://suspicious.com",
  "email": "user@example.com"
}
```

### View All Reports (Admin)
```bash
GET http://localhost:3001/api/reports
```

### Update Report Status (Admin)
```bash
PATCH http://localhost:3001/api/reports/[ID]
{
  "status": "Confirmed Phishing",
  "analyst_notes": "Verified phishing site"
}
```

---

## ✅ Valid Report Statuses
- Pending Analysis (default)
- Under Review
- Confirmed Phishing
- False Positive
- Closed

---

## 🧪 Test It

```bash
# Via curl
curl -X POST http://localhost:3001/api/report \
  -H "Content-Type: application/json" \
  -d '{"url":"https://test.com","email":"test@example.com"}'

# Via MongoDB
mongosh
use phishingDB
db.reports.find()
```

---

## 📁 Files Created/Modified

**Created:**
- ✅ `backend/backend/models/Report.js`
- ✅ `frontend/phish-app2/src/components/ReportForm.jsx`
- ✅ `frontend/phish-app2/src/components/ReportForm.css`
- ✅ `frontend/phish-app2/src/pages/Report.jsx`
- ✅ `frontend/phish-app2/src/pages/Report.css`

**Modified:**
- ✅ `backend/backend/server.js` (added endpoints + nodemailer)
- ✅ `backend/backend/package.json` (added nodemailer)
- ✅ `frontend/phish-app2/src/App.jsx` (added route)
- ✅ `frontend/phish-app2/src/Navigation.jsx` (added link)

---

## 🚀 Features

✨ **User Features:**
- Simple 2-field form
- Real-time validation
- Email confirmation
- Error messages
- Dark/light theme support

🛠️ **Admin Features:**
- View all reports
- Update status
- Add analyst notes
- Track timeline

---

## ⚠️ Common Issues

| Issue | Fix |
|-------|-----|
| Emails not sending | Check .env file location and credentials |
| Form not appearing | Restart frontend after changes |
| 404 on /report | Ensure routes added to App.jsx |
| Database errors | Verify MongoDB is running |
| Network errors | Ensure both servers are running |

---

## 📚 Full Documentation

For complete details, see:
- `REPORTING_FEATURE_SETUP.md` - Full setup guide
- `REPORTING_FEATURE_IMPLEMENTATION.md` - Implementation details

---

## 🎉 You're Ready!

Navigate to **http://localhost:5173/report** and start testing!

**Questions?** Check the troubleshooting section in REPORTING_FEATURE_SETUP.md
