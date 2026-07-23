import { createContext, useContext, useEffect, useRef, useState } from 'react'
import Lenis from 'lenis'

const LenisCtx = createContext(null)
export const useLenis = () => useContext(LenisCtx)

// Heavy, weighted smooth scrolling (bloom-style). Skipped for reduced motion.
export default function SmoothScroll({ children }) {
  const [lenis, setLenis] = useState(null)
  const rafRef = useRef(0)

  useEffect(() => {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
    const l = new Lenis({ lerp: 0.08, wheelMultiplier: 1, smoothWheel: true })
    setLenis(l)
    const raf = (t) => {
      l.raf(t)
      rafRef.current = requestAnimationFrame(raf)
    }
    rafRef.current = requestAnimationFrame(raf)
    return () => {
      cancelAnimationFrame(rafRef.current)
      l.destroy()
      setLenis(null)
    }
  }, [])

  return <LenisCtx.Provider value={lenis}>{children}</LenisCtx.Provider>
}
