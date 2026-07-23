import { Link } from 'react-router-dom'
import { doors } from '../data/doors.js'
import Reveal from '../components/Reveal.jsx'

// bloom-style grid: full-bleed room scenes, hover reveals code (left) + name (right).
export default function Catalog() {
  return (
    <section>
      <div className="wrap">
        <div className="cat-hero">
          <Reveal variant="fade"><span className="kicker">Our catalog</span></Reveal>
          <Reveal><h1 className="disp">Every door</h1></Reveal>
          <div className="sub">
            <Reveal delay={0.08}>
              <p>
                Twenty-three designs in ascending order, from white primed
                essentials to open-pore oak and the Noir Series. Click any door
                for its full spec sheet.
              </p>
            </Reveal>
            <Reveal variant="fade" delay={0.14}>
              <span className="cat-count">{doors.length} designs</span>
            </Reveal>
          </div>
        </div>
        <div className="cat-grid">
          {doors.map((d, i) => (
            <Reveal key={d.slug} variant="clip" delay={(i % 2) * 0.08}>
              {d.images.length ? (
                <Link to={`/doors/${d.slug}`} className="cat-tile">
                  <img src={d.images[0]} alt={`${d.name} door in a room`} loading="lazy" />
                  <span className="veil" />
                  <span className="hov">
                    <span className="code">{d.code}</span>
                    <span className="nm">{d.name}</span>
                  </span>
                </Link>
              ) : (
                <Link to={`/doors/${d.slug}`} className="cat-tile ph">
                  <span className="ph-door" />
                  <span className="nm2">{d.name}</span>
                  <span>{d.code} — photography coming soon</span>
                </Link>
              )}
            </Reveal>
          ))}
        </div>
      </div>
    </section>
  )
}
