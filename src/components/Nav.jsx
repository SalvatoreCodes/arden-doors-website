import { useEffect, useState } from 'react'
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom'
import { useLenis } from './SmoothScroll.jsx'

export default function Nav() {
  const { pathname } = useLocation()
  const navigate = useNavigate()
  const lenis = useLenis()
  const overHero = pathname === '/' || pathname.startsWith('/doors/')
  const [solid, setSolid] = useState(!overHero)

  useEffect(() => {
    if (!overHero) {
      setSolid(true)
      return
    }
    // Track the real hero element's bottom edge rather than a fixed scroll
    // fraction: home's hero is 100dvh, a door page's hero tops out at 760px,
    // so a hardcoded threshold went solid at the wrong point on one or the
    // other and left the light logo unreadable over a bright hero moment.
    const heroEl = document.querySelector('.hero, .door-hero')
    if (!heroEl) {
      setSolid(true)
      return
    }
    const navHeight = 78
    const onScroll = () => setSolid(heroEl.getBoundingClientRect().bottom <= navHeight)
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [overHero, pathname])

  const toContacts = () => {
    const go = () => {
      const el = document.getElementById('contact-form')
      if (!el) return
      if (lenis) lenis.scrollTo(el, { offset: -60, immediate: true })
      else el.scrollIntoView({ behavior: 'auto', block: 'start' })
    }
    if (pathname !== '/') {
      navigate('/')
      setTimeout(go, 450)
    } else {
      go()
    }
  }

  return (
    <header className={`nav${solid ? ' solid' : ''}`}>
      <div className="wrap nav-in">
        <Link to="/" className="nav-logo" aria-label="The Arden Door Company">
          {/* Both variants stay mounted (preloaded) and cross-fade via opacity,
              instead of swapping `src` - swapping forces a fresh fetch/decode
              mid-scroll and the logo would flash blank or wrong for a frame. */}
          <img className={`dark${solid ? ' on' : ''}`} src="/img/logo.png" alt="The Arden Door Company" />
          <img className={`light${solid ? '' : ' on'}`} src="/img/logo-light.png" alt="" aria-hidden="true" />
        </Link>
        <nav className="nav-links">
          <NavLink to="/" end>Home</NavLink>
          <NavLink to="/catalog">Catalog</NavLink>
          <button onClick={toContacts}>Contacts</button>
        </nav>
      </div>
    </header>
  )
}
