'use client';

import { useAppStore } from '@/lib/store';
import PhoneFrame from '@/components/PhoneFrame';
import TabNav from '@/components/TabNav';
import HomePage from '@/components/pages/Home';
import EscritosPage from '@/components/pages/Escritos';
import EnjambrePage from '@/components/pages/Enjambre';
import LexIAPage from '@/components/pages/LexIA';
import PerfilPage from '@/components/pages/Perfil';
import { AnimatePresence, motion } from 'framer-motion';

export default function App() {
  const { activePage } = useAppStore();

  const renderPage = () => {
    switch (activePage) {
      case 'p0': return <HomePage />;
      case 'p1': return <EscritosPage />;
      case 'p2': return <EnjambrePage />;
      case 'p3': return <LexIAPage />;
      case 'p4': return <PerfilPage />;
      default: return <HomePage />;
    }
  };

  return (
    <PhoneFrame>
      <div className="screens-container h-full relative overflow-hidden">
        <AnimatePresence mode="wait">
          <motion.div
            key={activePage}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.2, ease: 'easeOut' }}
            className="h-full"
          >
            {renderPage()}
          </motion.div>
        </AnimatePresence>
        
        <TabNav />
      </div>
    </PhoneFrame>
  );
}
