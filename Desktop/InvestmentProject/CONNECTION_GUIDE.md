# Frontend-Backend Connection Guide

## ✅ Connection Status

The frontend and backend are now properly connected! Here's what's been set up:

## 🔌 API Configuration

### Backend (FastAPI)
- **URL**: `http://localhost:8000`
- **CORS**: Enabled for all origins (development)
- **Endpoints**:
  - `GET /health` - Health check
  - `POST /advisor` - Get investment recommendations
  - `POST /auth/signup` - User registration
  - `POST /auth/login` - User login
  - `GET /auth/me` - Get current user
  - `PUT /auth/me` - Update user
  - `POST /auth/subscribe` - Upgrade to Pro

### Frontend (React)
- **API Base URL**: `http://localhost:8000`
- **Service Files**:
  - `frontend/src/services/api.js` - Advisor API client
  - `frontend/src/services/auth.js` - Authentication API client

## 🧪 Testing the Connection

### 1. Health Check
Open browser console and run:
```javascript
// In browser console
fetch('http://localhost:8000/health')
  .then(r => r.json())
  .then(console.log)
```

### 2. Test Advisor Endpoint
```javascript
fetch('http://localhost:8000/advisor', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ query: 'Find properties in New Cairo' })
})
  .then(r => r.json())
  .then(console.log)
```

### 3. Test from Frontend
1. Open `http://localhost:3000`
2. Type a query in the chat box (e.g., "Find properties in Maadi")
3. Check browser console for API logs
4. Results should appear below

## 🔍 Debugging

### Check Backend Logs
The backend server logs all requests. Look for:
- `INFO: ... "POST /advisor HTTP/1.1" 200 OK` (success)
- `INFO: ... "POST /advisor HTTP/1.1" 500 Internal Server Error` (error)

### Check Frontend Console
Open browser DevTools (F12) and check:
- **Console tab**: API requests and responses
- **Network tab**: HTTP requests with status codes

### Common Issues

1. **CORS Errors**
   - Make sure backend CORS middleware is enabled
   - Check that frontend is calling correct URL

2. **500 Internal Server Error**
   - Check backend terminal for error traceback
   - Verify database connection
   - Check that ML model file exists

3. **Connection Refused**
   - Ensure backend is running: `uvicorn api:app --reload`
   - Check port 8000 is not blocked

4. **Timeout Errors**
   - LLM requests can take 30-60 seconds
   - Timeout is set to 60 seconds in frontend

## 📝 API Request/Response Examples

### Advisor Request
```json
{
  "query": "Find profitable rentals in Maadi under 5 million EGP"
}
```

### Advisor Response
```json
{
  "success": true,
  "message": "Found 15 properties...",
  "recommendations": [
    {
      "property_id": "prop_1",
      "title": "3BR Apartment in Maadi",
      "location": "Maadi, Cairo",
      "price": "4,500,000 EGP",
      "predicted_price": 4800000.0,
      "price_tag": "Underpriced",
      "roi_estimate": 5.5,
      ...
    }
  ],
  "properties_analyzed": 15
}
```

## 🚀 Quick Test Commands

### Test Health Endpoint
```bash
curl http://localhost:8000/health
```

### Test Advisor Endpoint
```bash
curl -X POST http://localhost:8000/advisor \
  -H "Content-Type: application/json" \
  -d '{"query": "Find properties in New Cairo"}'
```

### Test Signup
```bash
curl -X POST http://localhost:8000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "name": "Test User", "password": "testpass123"}'
```

## ✅ Verification Checklist

- [ ] Backend server running on port 8000
- [ ] Frontend server running on port 3000
- [ ] Health endpoint returns 200 OK
- [ ] Advisor endpoint accepts POST requests
- [ ] Frontend can make requests (check Network tab)
- [ ] No CORS errors in browser console
- [ ] API responses appear in browser console
- [ ] Property recommendations display on homepage

## 🐛 Error Handling

The frontend now includes:
- Better error messages
- Console logging for debugging
- User-friendly error displays
- Timeout handling for long requests

The backend includes:
- Detailed error tracebacks
- Proper HTTP status codes
- Error messages in response

## 📊 Monitoring

Watch these for connection issues:
1. **Backend terminal**: Request logs and errors
2. **Frontend console**: API calls and responses
3. **Browser Network tab**: HTTP status codes
4. **Browser Console**: JavaScript errors

## 🎯 Next Steps

1. Test the homepage query functionality
2. Test the map page property loading
3. Test user authentication (signup/login)
4. Test profile page data loading
5. Verify all API endpoints work correctly

