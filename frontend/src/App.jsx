import { BrowserRouter, Link, Route, Routes } from 'react-router-dom'
import AboutPage from './pages/AboutPage.jsx'
import DashboardPage from './pages/DashboardPage.jsx'
import HistoryPage from './pages/HistoryPage.jsx'
import HomePage from './pages/HomePage.jsx'
import HowItWorksPage from './pages/HowItWorksPage.jsx'
import ReportPage from './pages/ReportPage.jsx'
import Layout from './components/Layout.jsx'

function NotFoundPage() {
  return (
    <div className="card not-found-card">
      <span className="eyebrow">Page not found</span>
      <h1>We couldn’t find that page</h1>
      <p>
        The link may be outdated or mistyped. You can return to the home page or open the
        screening dashboard.
      </p>
      <div className="btn-row">
        <Link to="/" className="btn btn-primary">
          Go to Home
        </Link>
        <Link to="/dashboard" className="btn btn-secondary">
          Open Dashboard
        </Link>
      </div>
    </div>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/about" element={<AboutPage />} />
          <Route path="/history" element={<HistoryPage />} />
          <Route path="/reports/:id" element={<ReportPage />} />
          <Route path="/how-it-works" element={<HowItWorksPage />} />
          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
