# New Pages: Map & Calculator

## 🗺️ Interactive Property Map Page

### Features Implemented

1. **Map Visualization**
   - Mock map with colored pins based on property tags
   - Green pins: Underpriced properties
   - Yellow pins: Fair value properties
   - Red pins: Overpriced properties
   - Click pins to view property details

2. **Filters Panel (Left Side)**
   - Price range (min/max)
   - Number of rooms
   - Neighborhood selection (checkboxes)
   - "Undervalued only" toggle
   - Minimum rental yield filter
   - Apply filters button

3. **Property Card Popup**
   - Appears when clicking a map pin
   - Shows property title and location
   - Current price vs predicted price
   - AI analysis summary
   - ROI, Cap Rate, and Annual Rent metrics
   - "View Comparables" button

4. **Comparables Panel (Right Side)**
   - Shows 3-5 similar properties
   - Estimated fair price for each
   - Price tag (Underpriced/Fair/Overpriced)
   - ROI for each comparable
   - Neighborhood stats section:
     - Average price
     - Average yield
     - Market trend indicator

### Design
- Modern SaaS style matching homepage
- Clean card-based UI
- Smooth transitions and hover effects
- Responsive layout (filters collapse on mobile)

### Route
- `/map` - Interactive Property Map page

---

## 💰 Rental Yield Calculator Page

### Features Implemented

1. **Input Section (Left Column)**
   - Property Price
   - Monthly Rent
   - Monthly Maintenance Cost
   - Monthly Taxes & Fees
   - Occupancy Rate (%)
   - Financing section (optional):
     - Down Payment
     - Loan Amount
     - Interest Rate

2. **Results Section (Right Column)**
   - **Investment Metrics Cards:**
     - Cap Rate (highlighted as primary)
     - Net Annual Income
     - Cash-on-Cash Return (if financing used)
     - Net Cash Flow
     - Break-Even Period
   
   - **Annual Breakdown:**
     - Annual Rent
     - Annual Expenses
     - Mortgage Payment (if applicable)
     - Net Cash Flow (total)
   
   - **5-Year Returns Projection:**
     - Visual bar chart
     - Shows cumulative returns over 5 years
     - Year-by-year breakdown

### Calculations
- **Cap Rate**: (Net Operating Income / Property Price) × 100
- **Net Operating Income**: Annual Rent - Annual Expenses
- **Net Cash Flow**: Net Operating Income - Mortgage Payment
- **Cash-on-Cash Return**: (Net Cash Flow / Down Payment) × 100
- **Break-Even Years**: Property Price / Net Cash Flow

### Design
- Two-column layout (inputs left, results right)
- Clean card components with soft shadows
- Dynamic calculations (updates as you type)
- Gradient accents matching homepage style
- Responsive (stacks on mobile)

### Route
- `/calculator` - Rental Yield Calculator page

---

## Navigation Updates

The navbar now includes:
- **Home** - Landing page
- **Map** - Interactive Property Map
- **Calculator** - Rental Yield Calculator
- **Features** - Scrolls to features section on homepage
- **Get Started** - Scrolls to chat interface

---

## Technical Details

### Routing
- React Router DOM installed and configured
- Routes defined in `App.jsx`
- Navigation using `Link` components

### API Integration
- Map page uses `advisorAPI.getRecommendations()` to load properties
- Filters are converted to query strings
- Comparables loaded when property is selected

### State Management
- React hooks (`useState`, `useEffect`)
- Local state for inputs and results
- Real-time calculations in calculator

### Styling
- Consistent with homepage design
- CSS variables for colors
- Responsive breakpoints
- Smooth animations and transitions

---

## Future Enhancements

### Map Page
- [ ] Integrate real Mapbox or Google Maps
- [ ] Add clustering for many properties
- [ ] Add search functionality
- [ ] Add property photos
- [ ] Export comparables to PDF

### Calculator Page
- [ ] Add more financing options
- [ ] Add tax calculations
- [ ] Add appreciation projections
- [ ] Export results to PDF
- [ ] Save calculation history

---

## Usage

1. **Access Map Page**: Click "Map" in navbar or navigate to `/map`
2. **Use Filters**: Adjust filters on left panel and click "Apply Filters"
3. **View Properties**: Click colored pins on map to see details
4. **View Comparables**: Click "View Comparables" to see similar properties
5. **Access Calculator**: Click "Calculator" in navbar or navigate to `/calculator`
6. **Enter Details**: Fill in property and financing information
7. **View Results**: See real-time calculations and 5-year projection

