import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

const resources = {
  en: {
    translation: {
      nav: {
        home: 'Home',
        products: 'Products',
        assistant: 'AI Assistant',
        compare: 'Compare',
      },
      hero: {
        title: 'Discover Your Sound',
        subtitle: 'AI-powered 3D instrument shopping experience',
        cta: 'Explore Catalog',
        search: 'Try semantic search...',
      },
      products: {
        title: 'Instrument Catalog',
        filter: 'Filter by category',
        all: 'All',
        addCompare: 'Compare',
        viewDetails: 'View Details',
      },
      assistant: {
        title: 'AI Shopping Assistant',
        placeholder: 'Ask about instruments, e.g. "Best guitar for beginners?"',
        send: 'Send',
        voice: 'Voice Search',
      },
      compare: {
        title: 'Compare Instruments',
        select: 'Select two products to compare',
        summary: 'AI Comparison Summary',
      },
      common: {
        loading: 'Loading...',
        error: 'Something went wrong',
        price: '₹{{price}}',
        rating: '{{rating}} ★',
      },
    },
  },
  hi: {
    translation: {
      nav: {
        home: 'होम',
        products: 'उत्पाद',
        assistant: 'AI सहायक',
        compare: 'तुलना',
      },
      hero: {
        title: 'अपनी धुन खोजें',
        subtitle: 'AI-संचालित 3D वाद्य यंत्र खरीदारी',
        cta: 'कैटलॉग देखें',
        search: 'स्मार्ट खोज करें...',
      },
      products: {
        title: 'वाद्य यंत्र कैटलॉग',
        filter: 'श्रेणी से फ़िल्टर',
        all: 'सभी',
        addCompare: 'तुलना',
        viewDetails: 'विवरण देखें',
      },
      assistant: {
        title: 'AI शॉपिंग सहायक',
        placeholder: 'वाद्य यंत्रों के बारे में पूछें',
        send: 'भेजें',
        voice: 'आवाज़ खोज',
      },
      compare: {
        title: 'वाद्य यंत्र तुलना',
        select: 'तुलना के लिए दो उत्पाद चुनें',
        summary: 'AI तुलना सारांश',
      },
      common: {
        loading: 'लोड हो रहा है...',
        error: 'कुछ गलत हो गया',
        price: '₹{{price}}',
        rating: '{{rating}} ★',
      },
    },
  },
};

i18n.use(initReactI18next).init({
  resources,
  lng: 'en',
  fallbackLng: 'en',
  interpolation: { escapeValue: false },
});

export default i18n;
