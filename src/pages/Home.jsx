import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { motion, useReducedMotion, useScroll, useTransform } from 'motion/react'
import { heroSlides, bySlug, woods, sizesCanada } from '../data/doors.js'
import Reveal from '../components/Reveal.jsx'

const EASE = [0.22, 1, 0.36, 1]

/* ── hero: 3 stills looping like video, 5s each ─────────── */
function Hero() {
  const reduced = useReducedMotion()
  const [idx, setIdx] = useState(0)

  useEffect(() => {
    if (reduced) return
    const t = setInterval(() => setIdx((i) => (i + 1) % heroSlides.length), 5000)
    return () => clearInterval(t)
  }, [reduced])

  return (
    <section className="hero">
      {heroSlides.map((s, i) => (
        <motion.div
          key={s.src}
          className={`hero-slide${i === idx ? ' on' : ''}`}
          initial={false}
          animate={{ opacity: i === idx ? 1 : 0 }}
          transition={{ duration: 1.1, ease: 'easeInOut' }}
        >
          <img src={s.src} alt={`${s.name} door visualised in a room`} />
        </motion.div>
      ))}
      <div className="hero-grain" />
      <div className="wrap hero-in">
        <motion.h1
          className="disp hero-title"
          initial={{ opacity: 0, y: 42 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 1.2, delay: 0.2, ease: EASE }}
        >
          Doors that <em>finish</em> the room
        </motion.h1>
        <motion.div
          className="hero-bottom"
          initial={{ opacity: 0, y: 26 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 1, delay: 0.55, ease: EASE }}
        >
          <div className="hero-meta">
            <span className="hero-count">
              {String(idx + 1).padStart(2, '0')} / 0{heroSlides.length} — {heroSlides[idx].name}
            </span>
            <div className="hero-bars">
              {heroSlides.map((s, i) => (
                <span key={s.src} className={`hero-bar${i === idx ? ' on' : ''}`}>
                  <i key={i === idx ? `on-${idx}` : `off-${i}`} />
                </span>
              ))}
            </div>
          </div>
          <div className="hero-ctas">
            <Link to="/catalog" className="btn ghost">Catalog</Link>
            <Link to={`/doors/${heroSlides[idx].slug}`} className="btn">View this door</Link>
          </div>
        </motion.div>
      </div>
    </section>
  )
}

/* ── statement + catalog tease ──────────────────────────── */
function Tease() {
  const picks = [bySlug['mexicano'], bySlug['shaker-5p'], bySlug['melbourne']]
  return (
    <section className="sect">
      <div className="wrap">
        <Reveal variant="fade">
          <p className="statement">
            Twenty-three designs, engineered to our specification and
            <em> delivered across the Greater Toronto Area.</em>
          </p>
        </Reveal>
        <div className="tease-grid">
          {picks.map((d, i) => (
            <Reveal key={d.slug} variant="clip" as="figure" delay={i * 0.1}>
              <Link to={`/doors/${d.slug}`}>
                <img src={d.images[0]} alt={`${d.name} door`} loading="lazy" />
                <figcaption>{d.name}</figcaption>
              </Link>
            </Reveal>
          ))}
        </div>
        <Reveal variant="fade" delay={0.1}>
          <div className="center-btn">
            <Link to="/catalog" className="btn navy-ghost">All doors</Link>
          </div>
        </Reveal>
      </div>
    </section>
  )
}

/* ── woods: scroll-driven 3D carousel ───────────────────── */
// The section pins while the page scroll slides the strip horizontally
// (bloom-style scroll-jacked services row). Cards tilt in 3D as they travel.
function Woods() {
  const outerRef = useRef(null)
  const stripRef = useRef(null)
  const reduced = useReducedMotion()
  const [travel, setTravel] = useState(0)
  // useTransform's array-range form memoizes its output range on first build
  // and never re-reads it, so once layout/fonts settle the animation would
  // stay frozen at a stale range. Refs + the callback form of useTransform
  // sidestep that: the callback re-runs on every scrollYProgress tick and
  // always reads the current start/end offsets.
  const xStartRef = useRef(0) // translateX that centers the LAST card
  const xEndRef = useRef(0) // translateX that centers the FIRST card

  useEffect(() => {
    const measure = () => {
      const strip = stripRef.current
      if (!strip || !strip.children.length) return
      const vw = strip.parentElement.clientWidth
      const first = strip.children[0]
      const last = strip.children[strip.children.length - 1]
      const cFirst = first.offsetLeft + first.offsetWidth / 2
      const cLast = last.offsetLeft + last.offsetWidth / 2
      xStartRef.current = vw / 2 - cLast
      xEndRef.current = vw / 2 - cFirst
      setTravel(cLast - cFirst)
    }
    measure()
    window.addEventListener('resize', measure)
    return () => window.removeEventListener('resize', measure)
  }, [])

  const { scrollYProgress } = useScroll({ target: outerRef, offset: ['start start', 'end end'] })
  // Starts with the rightmost (last) card centered in the stage, and slides
  // until the leftmost (first) card is centered in the stage.
  const x = useTransform(
    scrollYProgress,
    (p) => xStartRef.current + p * (xEndRef.current - xStartRef.current)
  )

  useEffect(() => {
    if (reduced) return
    const strip = stripRef.current
    if (!strip) return
    const update = (offset) => {
      const vw = strip.parentElement.clientWidth
      const mid = -offset + vw / 2
      for (const card of strip.children) {
        const c = card.offsetLeft + card.offsetWidth / 2
        const d = (c - mid) / vw
        const rot = Math.max(-18, Math.min(18, d * 34))
        const z = -Math.min(120, Math.abs(d) * 260)
        card.style.transform = `perspective(1200px) rotateY(${-rot}deg) translateZ(${z}px)`
      }
    }
    update(x.get())
    const unsub = x.on('change', update)
    return unsub
  }, [reduced, x, travel])

  return (
    <section className="woods-outer" ref={outerRef} style={{ height: `calc(100dvh + ${travel * 1.15}px)` }}>
      <div className="woods woods-sticky">
        <div className="wrap woods-head">
          <div>
            <Reveal variant="fade"><span className="kicker">Materials</span></Reveal>
            <Reveal><h2 className="disp">The woods we build with</h2></Reveal>
          </div>
          <Reveal variant="fade" delay={0.12}>
            <p>
              Eight materials, each chosen for one job: to make a door that
              stays straight, feels solid and takes its finish beautifully.
              Keep scrolling.
            </p>
          </Reveal>
        </div>
        <div className="woods-stage">
          <motion.div className="woods-strip" ref={stripRef} style={reduced ? undefined : { x }}>
            {woods.map((w) => (
              <div className="wood-card" key={w.id}>
                <div className="wimg">
                  <img src={`/img/wood-${w.id}.jpg`} alt={`${w.name} texture`} loading="lazy" />
                </div>
                <h3>{w.name}</h3>
                <p>{w.role}</p>
              </div>
            ))}
          </motion.div>
        </div>
      </div>
    </section>
  )
}

/* ── custom sizing + contact form ───────────────────────── */
function Contact() {
  const [size, setSize] = useState(sizesCanada[2])
  const [sent, setSent] = useState(false)
  const [sending, setSending] = useState(false)
  const STAGE_H = 340 // px for 80" tall; stage min-height is 400px so dims never overlap the chips

  const doorH = STAGE_H
  const doorW = Math.round((size.w / size.h) * STAGE_H)

  const submit = async (e) => {
    e.preventDefault()
    setSending(true)
    try {
      // [PLACEHOLDER] Formspree endpoint - replace FORM_ID with your real one
      const res = await fetch('https://formspree.io/f/FORM_ID', {
        method: 'POST',
        headers: { Accept: 'application/json' },
        body: new FormData(e.target),
      })
      setSent(true)
      if (!res.ok) console.warn('Formspree placeholder endpoint - replace FORM_ID')
    } catch {
      setSent(true)
    } finally {
      setSending(false)
    }
  }

  return (
    <section className="contact sect" id="contact">
      <div className="wrap">
        <Reveal variant="fade"><span className="kicker">Custom sizing</span></Reveal>
        <Reveal><h2 className="disp">Contact us for custom sizing</h2></Reveal>
        <Reveal delay={0.08}>
          <p className="lead">
            These are the standard Canadian interior sizes we stock. Anything
            else, from heritage openings to oversized statement doors, is made
            to order: send the measurements and we will quote it.
          </p>
        </Reveal>
        <div className="contact-grid">
          <Reveal delay={0.1}>
            <div className="size-widget">
              <div className="size-chips" role="group" aria-label="Standard door sizes">
                {sizesCanada.map((s) => (
                  <button
                    key={s.label}
                    className={`chip${s.label === size.label ? ' on' : ''}`}
                    onClick={() => setSize(s)}
                  >
                    {s.label}
                  </button>
                ))}
              </div>
              <div className="size-stage">
                <motion.div
                  className="size-door"
                  animate={{ width: doorW, height: doorH }}
                  transition={{ type: 'spring', stiffness: 170, damping: 22 }}
                  style={{ width: doorW, height: doorH }}
                >
                  <img src="/img/mexicano-cutout.jpg" alt="Door rendered at selected size" />
                  <span className="dim w">{size.w}"</span>
                  <span className="dim h">{size.h}"</span>
                </motion.div>
              </div>
              <div className="size-note">
                {size.label} — {size.note}. Thickness 1⅜" or 1¾".
              </div>
            </div>
          </Reveal>
          <Reveal delay={0.16}>
            <div id="contact-form">
            {sent ? (
              <div className="form-ok">
                Thank you. Your enquiry is on its way; we will come back to you
                within one business day.
              </div>
            ) : (
              <form className="form" onSubmit={submit}>
                <div className="form-row">
                  <div>
                    <label htmlFor="cf-name">Name</label>
                    <input id="cf-name" name="name" required autoComplete="name" />
                  </div>
                  <div>
                    <label htmlFor="cf-email">Email</label>
                    <input id="cf-email" name="email" type="email" required autoComplete="email" />
                  </div>
                </div>
                <div>
                  <label htmlFor="cf-size">Opening size</label>
                  <input id="cf-size" name="size" placeholder={`e.g. ${size.label}, or your custom measurement`} />
                </div>
                <div>
                  <label htmlFor="cf-msg">Message</label>
                  <textarea id="cf-msg" name="message" placeholder="Which door, how many, where to deliver..." required />
                </div>
                <button className="btn olive" type="submit" disabled={sending}>
                  {sending ? 'Sending...' : 'Send enquiry'}
                </button>
                <p className="form-note">
                  Form endpoint is a placeholder until a Formspree ID is configured.
                </p>
              </form>
            )}
            </div>
          </Reveal>
        </div>
      </div>
    </section>
  )
}

export default function Home() {
  return (
    <>
      <Hero />
      <Tease />
      <Woods />
      <Contact />
    </>
  )
}
