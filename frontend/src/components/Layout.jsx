import { useEffect, useState } from 'react'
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
  const [scrolled, setScrolled] = useState(false)
  const [theme, setTheme] = useState(() => {
    const savedTheme = window.localStorage.getItem('niveshaq-theme')
    if (savedTheme === 'light' || savedTheme === 'dark') return savedTheme
    return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
  })

  useEffect(() => {
    document.documentElement.dataset.theme = theme
    window.localStorage.setItem('niveshaq-theme', theme)
  }, [theme])

  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 12)
    handleScroll()
    window.addEventListener('scroll', handleScroll, { passive: true })
    return () => window.removeEventListener('scroll', handleScroll)
  }, [])

  useEffect(() => {
    window.scrollTo(0, 0)
  }, [location.pathname])

  return (
    <div className="app-shell">
      <a href="#main-content" className="skip-link">
        Skip to main content
      </a>

      <header className={`site-header${scrolled ? ' scrolled' : ''}`}>
        <div className="container header-inner">
          <Link to="/" className="brand-link" aria-label="NiveshaQ Home">
            <span className="brand-mark" aria-hidden="true">
              <SearchIcon size={18} />
            </span>
            <span className="brand-text">
              <span className="brand-name" aria-label="NiveshaQ">
                Nivesha
                <span className="brand-q" aria-hidden="true">
                  <SearchIcon size={20} />
                  <span className="brand-q-pulse" />
                </span>
              </span>
              <span className="brand-tagline">Investor intelligence</span>
            </span>
          </Link>

          <nav className="desktop-nav" aria-label="Main navigation">
            {PRIMARY_NAV.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}
                onClick={() => setOpenPath(null)}
              >
                {item.label}
              </NavLink>
            ))}
            <Link to="/dashboard" className="btn btn-primary btn-sm" style={{ marginLeft: '8px' }}>
              Analyse Now
            </Link>
            <button
              type="button"
              className="theme-toggle"
              aria-label={`Switch to ${theme === 'light' ? 'dark' : 'light'} mode`}
              title={`Switch to ${theme === 'light' ? 'dark' : 'light'} mode`}
              onClick={() => setTheme((current) => (current === 'light' ? 'dark' : 'light'))}
            >
              <span className="theme-toggle-icon" aria-hidden="true">
                {theme === 'light' ? '☾' : '☀'}
              </span>
            </button>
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
          <button
            type="button"
            className="theme-toggle mobile-theme-toggle"
            aria-label={`Switch to ${theme === 'light' ? 'dark' : 'light'} mode`}
            title={`Switch to ${theme === 'light' ? 'dark' : 'light'} mode`}
            onClick={() => setTheme((current) => (current === 'light' ? 'dark' : 'light'))}
          >
            <span className="theme-toggle-icon" aria-hidden="true">
              {theme === 'light' ? '☾' : '☀'}
            </span>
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
          <Link to="/dashboard" className="btn btn-primary btn-sm" style={{ marginTop: '6px' }} onClick={() => setOpenPath(null)}>
            Analyse Now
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
            <p className="footer-trust-note footer-disclaimer">
              Automated pre-investment screening tool for educational guidance. Not a legal or regulatory verdict or a substitute for independent verification.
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
