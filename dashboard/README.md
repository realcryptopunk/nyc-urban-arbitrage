# NYC Urban Arbitrage Dashboard

A Bloomberg Terminal-style real estate investment platform for analyzing NYC properties and identifying arbitrage opportunities.

## Features

### 🏢 Core Dashboard
- **Bloomberg Terminal Aesthetic**: Dark theme with dense information display
- **Real-time Agent Status**: Live monitoring of Beagle, Underwriter, and Specter agents
- **Market Overview**: Key metrics and statistics at a glance
- **Deal Heatmap**: Interactive NYC property map (placeholder for Mapbox integration)
- **Deal Pipeline**: Sortable table of investment opportunities
- **Activity Feed**: Real-time agent activity and property discoveries
- **Analytics Charts**: Market trends and performance visualizations

### 🎯 Investment Strategies
- **BRRRR** (Buy, Rehab, Rent, Refinance, Repeat) - 🟢
- **Development** (FAR expansion opportunities) - 🔵 
- **Distressed** (Foreclosures and distressed sales) - 🔴
- **Value-Add** (Improvement opportunities) - 🟡
- **Wholesale** (Quick flips) - ⚪

### 📊 Data Analysis
- Property scoring algorithm (0-100 scale)
- Cap rate analysis and projections
- Deal spread calculations
- Borough and neighborhood breakdowns
- Strategy-specific ROI metrics

## Tech Stack

- **Framework**: Next.js 14 with App Router
- **Styling**: Tailwind CSS + shadcn/ui
- **Charts**: Recharts
- **Fonts**: Geist Sans + Geist Mono (Bloomberg terminal feel)
- **Notifications**: Sonner
- **Icons**: Lucide React
- **TypeScript**: Full type safety
- **Map**: React Map GL (ready for Mapbox)

## Getting Started

### Prerequisites
- Node.js 18+
- npm

### Installation

1. **Install dependencies**:
   ```bash
   npm install
   ```

2. **Run development server**:
   ```bash
   npm run dev
   ```

3. **Open browser**: 
   Navigate to [http://localhost:3000](http://localhost:3000)

### Build for Production

```bash
npm run build
npm start
```

## Project Structure

```
src/
├── app/
│   ├── layout.tsx          # Root layout with dark theme
│   ├── page.tsx           # Main dashboard page
│   └── globals.css        # Global styles + terminal aesthetics
├── components/
│   ├── header.tsx         # Main header with agent status
│   ├── market-overview.tsx # Overview cards with key metrics
│   ├── deal-map.tsx       # NYC heatmap (Mapbox placeholder)
│   ├── deal-pipeline.tsx  # Main deal table with filters
│   ├── activity-feed.tsx  # Real-time agent activity
│   ├── analytics-charts.tsx # Data visualizations
│   ├── property-detail.tsx # Property detail modal
│   ├── score-badge.tsx    # Colored score indicators
│   ├── strategy-pill.tsx  # Strategy type badges
│   └── ui/               # shadcn/ui components
├── hooks/
│   └── use-polling.ts     # Real-time data polling
├── lib/
│   ├── api.ts            # API client (ready for FastAPI backend)
│   ├── types.ts          # TypeScript interfaces
│   ├── mock-data.ts      # Sample NYC property data
│   └── utils.ts          # Utility functions
```

## API Integration

The dashboard is designed to connect to a FastAPI backend at `http://localhost:8000`. Currently using mock data for development.

### Key Endpoints (Ready)
- `GET /properties` - Property listings with filters
- `GET /properties/{bbl}` - Detailed property information
- `GET /properties/heatmap` - GeoJSON for map visualization
- `GET /deals` - Active deal pipeline
- `GET /opportunities` - Investment opportunities
- `GET /agents/status` - Real-time agent status
- `GET /stats/overview` - Dashboard metrics
- `GET /stats/market` - Market analytics

## Design System

### Color Scheme
- **Background**: zinc-950 (terminal black)
- **Cards**: zinc-900 with zinc-800 borders
- **BRRRR**: emerald-400/500 🟢
- **Development**: blue-400/500 🔵  
- **Distressed**: red-400/500 🔴
- **Value-Add**: amber-400/500 🟡
- **Wholesale**: purple-400/500 ⚪

### Typography
- **Numbers**: Geist Mono (tabular nums, zero slashing)
- **Text**: Geist Sans
- **Dense Layout**: Small text, tight spacing for information density

### Score System
- **90+**: 🔥 Fire emoji + red glow (hot deals)
- **70-89**: Emerald green (good opportunities)  
- **50-69**: Yellow (moderate potential)
- **<50**: Muted gray (low priority)

## Features Coming Soon

- [ ] Real Mapbox integration with property clustering
- [ ] Property detail tabs (Pro-Forma, Violations, Transaction History)
- [ ] LOI (Letter of Intent) generator
- [ ] Real-time WebSocket updates
- [ ] Property photo integration (Street View API)
- [ ] Advanced filtering and search
- [ ] Deal comparison tools
- [ ] Automated valuation models (AVM)

## Development Notes

- Built with **mock data** for development/demo purposes
- Ready for **API integration** with the FastAPI backend
- **Responsive design** optimized for desktop (1400px+ width)
- **Real-time polling** hooks for live data updates
- **Clean TypeScript** with zero build errors
- **Bloomberg terminal aesthetic** throughout

## Contributing

1. Follow the established TypeScript patterns
2. Use the existing component structure
3. Maintain the Bloomberg terminal aesthetic
4. Add mock data for new features
5. Ensure zero TypeScript errors on build

---

*"Finding alpha in NYC real estate, one data point at a time."*