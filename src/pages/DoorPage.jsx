import { useEffect, useState } from 'react'
import { useParams, Link, Navigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'motion/react'
import { doors, bySlug } from '../data/doors.js'
import Reveal from '../components/Reveal.jsx'

const EASE = [0.22, 1, 0.36, 1]

// Product page with bloom-style opening animation: the hero image expands
// from a tile-sized clip to full bleed as the page mounts.
export default function DoorPage() {
  const { slug } = useParams()
  const door = bySlug[slug]
  const [idx, setIdx] = useState(0)

  useEffect(() => setIdx(0), [slug])

  if (!door) return <Navigate to="/catalog" replace />

  const slides = [
    ...door.images.map((src) => ({ src, kind: 'scene' })),
    ...(door.cutout ? [{ src: door.cutout, kind: 'cutout' }] : []),
  ]
  const hero = slides[0]
  const i = doors.indexOf(door)
  const next = doors[(i + 1) % doors.length]
  const go = (d) => setIdx((idx + d + slides.length) % slides.length)

  return (
    <article key={door.slug}>
      <motion.section
        className={`door-hero${hero ? '' : ' contain'}`}
        initial={{ clipPath: 'inset(18% 24% 18% 24%)' }}
        animate={{ clipPath: 'inset(0% 0% 0% 0%)' }}
        transition={{ duration: 1.1, ease: [0.76, 0, 0.24, 1] }}
      >
        {hero ? (
          <motion.img
            src={hero.src}
            alt={`${door.name} visualised in a room`}
            initial={{ scale: 1.22 }}
            animate={{ scale: 1 }}
            transition={{ duration: 1.3, ease: EASE }}
          />
        ) : (
          <div style={{ position: 'absolute', inset: 0, display: 'grid', placeItems: 'center', color: 'rgba(255,254,250,0.6)' }}>
            <div style={{ textAlign: 'center' }}>
              <div style={{ width: 90, height: 200, border: '1px dashed rgba(255,254,250,0.45)', margin: '0 auto 16px' }} />
              <span style={{ fontSize: 11, letterSpacing: '0.26em', textTransform: 'uppercase' }}>
                Photography coming soon
              </span>
            </div>
          </div>
        )}
        <div className="wrap door-hero-txt">
          <motion.span
            className="code"
            initial={{ opacity: 0, y: 18 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 0.55 }}
          >
            {door.code} — {door.family} family
          </motion.span>
          <motion.h1
            className="disp"
            initial={{ opacity: 0, y: 34 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 1, delay: 0.65, ease: EASE }}
          >
            {door.name}
          </motion.h1>
        </div>
        {hero && <span className="viz-note">Visualisation. Door design exact</span>}
      </motion.section>

      <section className="door-body">
        <div className="wrap door-cols">
          <div className="door-view">
            {slides.length > 0 && (
              <>
                <div className="main">
                  <AnimatePresence mode="wait" initial={false}>
                    <motion.img
                      key={slides[idx].src}
                      src={slides[idx].src}
                      alt={`${door.name}, ${slides[idx].kind === 'cutout' ? 'door design' : 'room visualisation'}`}
                      className={slides[idx].kind === 'cutout' ? 'contain' : ''}
                      initial={{ opacity: 0, scale: 1.02 }}
                      animate={{ opacity: 1, scale: 1 }}
                      exit={{ opacity: 0 }}
                      transition={{ duration: 0.45, ease: EASE }}
                    />
                  </AnimatePresence>
                  {slides.length > 1 && (
                    <>
                      <button className="vbtn prev" onClick={() => go(-1)} aria-label="Previous image">←</button>
                      <button className="vbtn next" onClick={() => go(1)} aria-label="Next image">→</button>
                    </>
                  )}
                </div>
                {slides.length > 1 && (
                  <div className="thumbs">
                    {slides.map((s, si) => (
                      <button
                        key={s.src}
                        className={`thumb${si === idx ? ' on' : ''}`}
                        onClick={() => setIdx(si)}
                        aria-label={`Image ${si + 1}`}
                      >
                        <img src={s.src} alt="" className={s.kind === 'cutout' ? 'contain' : ''} />
                      </button>
                    ))}
                  </div>
                )}
              </>
            )}
          </div>

          <div className="door-info">
            <Reveal variant="fade"><span className="kicker">{door.finish}</span></Reveal>
            <Reveal delay={0.05}><p className="desc">{door.desc}</p></Reveal>
            <Reveal delay={0.1}>
              <div className="pills">
                {door.sizes.map((s) => <span className="pill" key={s}>{s}</span>)}
                {door.tag && <span className="pill accent">{door.tag}</span>}
              </div>
            </Reveal>
            <Reveal delay={0.14}>
              <div className="spec-block">
                <h3>Construction</h3>
                <ul>
                  {door.specs.map((s) => <li key={s}>{s}</li>)}
                </ul>
              </div>
            </Reveal>
            <Reveal delay={0.18}>
              <div className="door-ctas">
                <a
                  href={`mailto:hello@example.com?subject=${encodeURIComponent(`Quote request - ${door.name} (${door.code})`)}`}
                  className="btn olive"
                >
                  Contact us about this door
                </a>
                <Link to="/catalog" className="btn navy-ghost">Back to catalog</Link>
              </div>
            </Reveal>
          </div>
        </div>
      </section>

      <Link to={`/doors/${next.slug}`} className="next-door">
        <div className="wrap">
          <span className="lbl">Next door — {next.code}</span>
          <div className="disp big">{next.name} →</div>
        </div>
      </Link>
    </article>
  )
}
