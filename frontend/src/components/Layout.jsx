import { useState } from 'react'
import { Link, NavLink, Outlet, useLocation } from 'react-router-dom'
import { SearchIcon } from './Icons.jsx'

const PRIMARY_NAV = [
  { to: '/', label: 'Home', end: true },
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/how-it-works', label: 'How It Works' },
  { to: '/about', label: 'About' },
  { to: '/history', label: 'History' },
]

export default function Layout() {
  const location = useLocation()
  const [openPath, setOpenPath] = useState(null)
  const mobileOpen = openPath === location.pathname

  return (
    <div className="app-shell">
      <a href="#main-content" className="skip-link">
        Skip to main content
      </a>

      <header className="site-header">
        <div className="container header-inner">
          <Link to="/" className="brand-link" aria-label="NiveshaQ Home">
            <span className="brand-mark" aria-hidden="true">
              <SearchIcon size={18} />
            </span>
            <span className="brand-name">NiveshaQ</span>
          </Link>

          <nav className="desktop-nav" aria-label="Main navigation">
            {PRIMARY_NAV.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}
              >
                {item.label}
              </NavLink>
            ))}
            <Link to="/dashboard" className="btn btn-primary btn-sm" style={{ marginLeft: '8px' }}>
              Check a promotion
            </Link>
          </nav>

          <button
            type="button"
            className="mobile-menu-btn"
            aria-expanded={mobileOpen}
            aria-controls="mobile-navigation"
            onClick={() => setOpenPath((prev) => (prev === location.pathname ? null : location.pathname))}
          >
            {mobileOpen ? 'Close' : 'Menu'}
          </button>
        </div>

        <nav
          id="mobile-navigation"
          className={`mobile-nav${mobileOpen ? ' open' : ''}`}
          aria-label="Mobile navigation"
        >
          {PRIMARY_NAV.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}
            >
              {item.label}
            </NavLink>
          ))}
          <Link to="/dashboard" className="btn btn-primary btn-sm" style={{ marginTop: '6px' }}>
            Check a promotion
          </Link>
        </nav>
      </header>

      <main id="main-content" className="main-content">
        <div className="container">
          <Outlet />
        </div>
      </main>

      <footer className="site-footer">
        <div className="container footer-inner">
          <div>
            <p className="footer-trust-note">
              <strong>NiveshaQ</strong> — Verify the identity. Validate the opportunity. Protect the investor.
            </p>
            <p className="footer-trust-note" style={{ marginTop: '4px' }}>
              Automated pre-investment screening for educational guidance. Not a legal, regulatory, or investment verdict.
            </p>
            <p className="footer-meta">
              Built for the NISM Ideathon · Digital Safety and Responsible AI. Not affiliated with or endorsed by SEBI or NISM.
            </p>
          </div>
          <div className="footer-links">
            <Link to="/">Home</Link>
            <Link to="/dashboard">Dashboard</Link>
            <Link to="/history">History</Link>
            <Link to="/how-it-works">How it works</Link>
            <Link to="/about">About</Link>
          </div>
        </div>
      </footer>
    </div>
  )
}
