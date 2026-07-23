import { useEffect, useState } from 'react'
import { motion, AnimatePresence, useReducedMotion } from 'motion/react'

// bloom-style opening intro: dark screen, logo, count-up 0-100, curtain lifts.
// Once per browser session.
export default function Preloader() {
  const reduced = useReducedMotion()
  const [show, setShow] = useState(() => !sessionStorage.getItem('arden-pre') && !reduced)
  const [n, setN] = useState(0)

  useEffect(() => {
    if (!show) return
    document.body.style.overflow = 'hidden'
    const t0 = performance.now()
    const DUR = 2000
    let raf
    const tick = (t) => {
      const p = Math.min(1, (t - t0) / DUR)
      const eased = 1 - Math.pow(1 - p, 3)
      setN(Math.round(eased * 100))
      if (p < 1) {
        raf = requestAnimationFrame(tick)
      } else {
        setTimeout(() => {
          sessionStorage.setItem('arden-pre', '1')
          setShow(false)
        }, 350)
      }
    }
    raf = requestAnimationFrame(tick)
    return () => {
      document.body.style.overflow = ''
      cancelAnimationFrame(raf)
    }
  }, [show])

  return (
    <AnimatePresence>
      {show && (
        <motion.div
          className="pre"
          exit={{ y: '-100%' }}
          transition={{ duration: 1, ease: [0.76, 0, 0.24, 1] }}
        >
          <motion.img
            className="pre-logo"
            src="/img/logo-light.png"
            alt="The Arden Door Company"
            initial={{ opacity: 0, scale: 0.94 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 1.1, ease: [0.22, 1, 0.36, 1] }}
          />
          <div className="pre-tag">Doors crafted with intent</div>
          <div className="pre-count">{n}</div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
