import { motion } from 'motion/react'

// Scroll-into-view reveal. variant: 'up' (default), 'clip' (image curtain), 'fade'
export default function Reveal({ children, variant = 'up', delay = 0, className, as = 'div' }) {
  const M = motion[as] || motion.div
  const variants = {
    up: {
      initial: { opacity: 0, y: 44 },
      whileInView: { opacity: 1, y: 0 },
    },
    fade: {
      initial: { opacity: 0 },
      whileInView: { opacity: 1 },
    },
    clip: {
      initial: { clipPath: 'inset(14% 7% 14% 7%)', opacity: 0.35 },
      whileInView: { clipPath: 'inset(0% 0% 0% 0%)', opacity: 1 },
    },
  }[variant]

  return (
    <M
      className={className}
      initial={variants.initial}
      whileInView={variants.whileInView}
      viewport={{ once: true, margin: '-70px' }}
      transition={{ duration: 1, delay, ease: [0.22, 1, 0.36, 1] }}
    >
      {children}
    </M>
  )
}
