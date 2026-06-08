# Investment Advisor Frontend

Modern React frontend for the AI Real Estate Investment Advisor.

## Features

- **AI Chat Interface**: Natural language input for investment queries
- **Suggested Prompts**: Quick-start prompts for common queries
- **Property Recommendations**: Beautiful cards showing property details, ROI, cap rates, and predictions
- **Side Panel**: 
  - Saved goals management
  - Advanced filters (budget, neighborhoods, investment type, risk tolerance)
  - Quick actions (Build plan, Evaluate property, View comps)
- **Property Selection**: Select multiple properties for comparison
- **Save & Compare**: Save properties and goals, compare selected properties

## Setup

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Make sure the backend API is running on `http://localhost:8000`

3. Start the development server:
```bash
npm run dev
```

The app will be available at `http://localhost:3000`

## Build for Production

```bash
npm run build
```

The built files will be in the `dist` directory.

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── HomePage.jsx          # Main landing page
│   │   ├── ChatWindow.jsx        # AI chat input
│   │   ├── SuggestedPrompts.jsx  # Quick prompt suggestions
│   │   ├── SidePanel.jsx         # Filters, saved goals, quick actions
│   │   └── PropertyCard.jsx      # Property recommendation card
│   ├── services/
│   │   └── api.js                # API client
│   ├── styles/
│   │   └── index.css             # Global styles
│   ├── App.jsx                   # Root component
│   └── main.jsx                  # Entry point
├── public/                        # Static assets
├── index.html
├── package.json
└── vite.config.js
```

## API Integration

The frontend connects to the FastAPI backend at `http://localhost:8000`. The API client is configured in `src/services/api.js`.

### Main Endpoint

- `POST /advisor` - Get investment recommendations

See the backend `API_README.md` for full API documentation.

## Features in Detail

### Home Page
- Hero section with gradient background
- Large AI chat window for natural language queries
- Suggested prompts for quick starts
- Results displayed as property cards

### Property Cards
- Property title and location
- Current price and predicted price
- Price tag (Underpriced/Overpriced/Fair)
- ROI and cap rate metrics
- Property details (rooms, size, estimated rent)
- Strengths and risks analysis
- Save and select functionality

### Side Panel
- **Quick Actions**: Build investment plan, Evaluate property, View comps
- **Saved Goals**: Manage and reload saved investment goals
- **Filters**:
  - Budget range (min/max)
  - Investment type (rental, flip, long-term)
  - Risk tolerance
  - Preferred neighborhoods

## Technologies

- **React 18** - UI framework
- **Vite** - Build tool and dev server
- **Axios** - HTTP client
- **Lucide React** - Icon library
- **CSS3** - Styling with custom properties

## Browser Support

Modern browsers (Chrome, Firefox, Safari, Edge) with ES6+ support.

