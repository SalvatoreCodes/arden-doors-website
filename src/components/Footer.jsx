import { Link } from 'react-router-dom'

export default function Footer() {
  return (
    <footer>
      <div className="wrap">
        <div className="foot-grid">
          <div className="foot-brand">
            <img src="/img/logo-light.png" alt="The Arden Door Company" />
            <p>
              Interior doors crafted with intent, engineered overseas to our
              specification and delivered across the Greater Toronto Area.
            </p>
          </div>
          <div className="foot-col">
            <h4>Navigate</h4>
            <Link to="/">Home</Link>
            <Link to="/catalog">Catalog</Link>
            <Link to="/doors/melbourne">The Melbourne</Link>
            <Link to="/doors/mexicano">The Mexicano</Link>
          </div>
          <div className="foot-col">
            <h4>Contacts</h4>
            <span>[PLACEHOLDER: phone]</span>
            <span>[PLACEHOLDER: email]</span>
            <span>[PLACEHOLDER: showroom address]</span>
            <span>Toronto, Ontario</span>
          </div>
        </div>
        <div className="foot-base">
          <span>The Arden Door Company © 2026</span>
          <span>Room scenes are visualisations. Door designs shown are exact.</span>
        </div>
      </div>
    </footer>
  )
}
