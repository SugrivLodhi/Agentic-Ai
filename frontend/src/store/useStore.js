import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export const useStore = create(
  persist(
    (set, get) => ({
      compareList: [],
      recentlyViewed: [],
      language: 'en',
      chatHistory: [],
      chatProductId: null,

      addToCompare: (product) => {
        const list = get().compareList;
        if (list.find((p) => p.id === product.id)) return;
        if (list.length >= 2) {
          set({ compareList: [list[1], product] });
        } else {
          set({ compareList: [...list, product] });
        }
      },

      removeFromCompare: (productId) => {
        set({ compareList: get().compareList.filter((p) => p.id !== productId) });
      },

      clearCompare: () => set({ compareList: [] }),

      addRecentlyViewed: (product) => {
        const filtered = get().recentlyViewed.filter((p) => p.id !== product.id);
        set({ recentlyViewed: [product, ...filtered].slice(0, 6) });
      },

      setLanguage: (lang) => set({ language: lang }),

      addChatMessage: (message) => {
        set({ chatHistory: [...get().chatHistory, message] });
      },

      clearChat: () => set({ chatHistory: [] }),

      setChatProductId: (productId) => set({ chatProductId: productId }),
      clearChatProductId: () => set({ chatProductId: null }),
    }),
    {
      name: 'soundforge-store',
      partialize: (state) => ({
        compareList: state.compareList,
        recentlyViewed: state.recentlyViewed,
        language: state.language,
      }),
    }
  )
);
