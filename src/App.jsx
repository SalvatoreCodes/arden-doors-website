import { Routes, Route, useLocation } from 'react-router-dom'
import { AnimatePresence, motion } from 'motion/react'
import SmoothScroll, { useLenis } from './components/SmoothScroll.jsx'
import Preloader from './components/Preloader.jsx'
import Nav from './components/Nav.jsx'
import Footer from './components/Footer.jsx'
import Home from './pages/Home.jsx'
import Catalog from './pages/Catalog.jsx'
import DoorPage from './pages/DoorPage.jsx'

// Route swap fades the old page out to the cream body, resets scroll, then
// fades the new page in (mode="wait" serialises the two phases).
function FadedRoutes() {
  const location = useLocation()
  const lenis = useLenis()
  const resetScroll = () => {
    if (lenis) lenis.scrollTo(0, { immediate: true })
    else window.scrollTo(0, 0)
  }
  return (
    <AnimatePresence mode="wait" onExitComplete={resetScroll}>
      <motion.main
        key={location.pathname}
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        transition={{ duration: 0.32, ease: 'easeInOut' }}
      >
        <Routes location={location}>
          <Route path="/" element={<Home />} />
          <Route path="/catalog" element={<Catalog />} />
          <Route path="/doors/:slug" element={<DoorPage />} />
          <Route path="*" element={<Home />} />
        </Routes>
      </motion.main>
    </AnimatePresence>
  )
}

export default function App() {
  return (
    <SmoothScroll>
      <Preloader />
      <Nav />
      <FadedRoutes />
      <Footer />
    </SmoothScroll>
  )
}
