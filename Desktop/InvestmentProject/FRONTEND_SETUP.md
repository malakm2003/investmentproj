# Frontend Setup Guide

## ✅ Current Status

The frontend has been successfully created and is ready to use!

## 🚀 Quick Start

### 1. Start the Backend API (if not already running)

```bash
# Option 1: Using the startup script
./start_api.sh

# Option 2: Using uvicorn directly
source venv/bin/activate
uvicorn api:app --reload
```

The API will run on `http://localhost:8000`

### 2. Start the Frontend

```bash
# Option 1: Using the startup script
cd frontend
./start.sh

# Option 2: Using npm directly
cd frontend
npm run dev
```

The frontend will run on `http://localhost:3000`

## 📁 Project Structure

```
InvestmentProject/
├── frontend/                    # React frontend
│   ├── src/
│   │   ├── components/          # React components
│   │   │   ├── HomePage.jsx    # Main landing page
│   │   │   ├── ChatWindow.jsx  # AI chat input
│   │   │   ├── SidePanel.jsx   # Filters & saved goals
│   │   │   ├── PropertyCard.jsx # Property cards
│   │   │   └── SuggestedPrompts.jsx
│   │   ├── services/
│   │   │   └── api.js          # API client
│   │   ├── styles/
│   │   │   └── index.css      # Global styles
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── public/
│   ├── package.json
│   ├── vite.config.js
│   └── README.md
├── api.py                       # FastAPI backend
└── start_api.sh                # Backend startup script
```

## 🎨 Features Implemented

### Home Page (Landing Page)
- ✅ Minimalist hero section with gradient background
- ✅ Large AI chat window/agent box
- ✅ Suggested prompts section
- ✅ Side panel with:
  - ✅ Saved goals management
  - ✅ Filters (budget, neighborhoods, investment type, risk tolerance)
  - ✅ Quick actions (Build plan, Evaluate property, View comps)
- ✅ Property recommendation cards showing:
  - Property details (title, location, price)
  - Predicted price and price tag (Underpriced/Overpriced/Fair)
  - ROI and cap rate metrics
  - Property details (rooms, size, estimated rent)
  - Strengths and risks analysis
- ✅ Save, compare, and report generation features

### User Flow
1. User enters goals or asks a question in the chat window
2. AI agent orchestrates the pipeline (retrieval → numeric model → recommendations)
3. Results shown as beautiful property cards
4. User can:
   - Save properties and goals
   - Select multiple properties for comparison
   - Generate reports
   - Apply filters

## 🛠️ Technologies Used

- **React 18** - Modern UI framework
- **Vite** - Fast build tool and dev server
- **Axios** - HTTP client for API calls
- **Lucide React** - Beautiful icon library
- **CSS3** - Modern styling with CSS variables

## 📝 API Integration

The frontend connects to the FastAPI backend. The API client is configured in `frontend/src/services/api.js`.

**Main Endpoint:**
- `POST http://localhost:8000/advisor` - Get investment recommendations

See `API_README.md` for full API documentation.

## 🎯 Usage Examples

### Example 1: Simple Query
1. Open `http://localhost:3000`
2. Type: "Find profitable rentals in Maadi"
3. Click send or press Enter
4. View recommendations as property cards

### Example 2: Using Filters
1. Set budget range in the side panel (e.g., 2M - 5M EGP)
2. Select neighborhoods (e.g., New Cairo, Zamalek)
3. Choose investment type (e.g., Rental)
4. Enter query or click a suggested prompt
5. View filtered results

### Example 3: Save and Compare
1. After getting recommendations, click the save icon on a property
2. Select multiple properties by clicking on them
3. Click "Compare" button to compare selected properties
4. Save goals by clicking on saved goals in the side panel

## 🐛 Troubleshooting

### Frontend won't start
- Make sure Node.js is installed: `node --version`
- Install dependencies: `cd frontend && npm install`
- Check if port 3000 is available

### API connection errors
- Make sure the backend API is running on `http://localhost:8000`
- Check browser console for CORS errors
- Verify API health: `curl http://localhost:8000/health`

### No recommendations showing
- Check browser console for errors
- Verify API is returning data (check Network tab)
- Make sure you have properties in your database

## 🔄 Development Workflow

1. **Backend changes**: The API server auto-reloads when you modify `api.py`
2. **Frontend changes**: Vite hot-reloads when you modify React components
3. **Both running**: You can develop both simultaneously

## 📦 Build for Production

```bash
cd frontend
npm run build
```

The built files will be in `frontend/dist/`. You can serve these with any static file server.

## 🎨 Customization

### Colors
Edit CSS variables in `frontend/src/styles/index.css`:
```css
:root {
  --primary-color: #2563eb;
  --secondary-color: #10b981;
  /* ... */
}
```

### API URL
Edit `frontend/src/services/api.js`:
```javascript
const API_BASE_URL = 'http://localhost:8000'
```

## 📚 Next Steps

- [ ] Add comparison view for selected properties
- [ ] Implement report generation (PDF/CSV export)
- [ ] Add property detail modal/page
- [ ] Add user authentication
- [ ] Add property favorites/bookmarks
- [ ] Add charts and visualizations
- [ ] Add dark mode toggle
- [ ] Add responsive mobile improvements

## 🆘 Need Help?

- Check the browser console for errors
- Check the terminal for backend errors
- Review the API documentation in `API_README.md`
- Check the frontend README in `frontend/README.md`

