import { create } from 'zustand';

type Theme = 'marfil' | 'dark' | 'blue';

interface AppState {
  theme: Theme;
  setTheme: (theme: Theme) => void;
  activeTab: number;
  setActiveTab: (tab: number) => void;
  history: string[];
  pushPage: (page: string) => void;
  popPage: () => void;
  activePage: string;
}

export const useAppStore = create<AppState>((set) => ({
  theme: 'marfil',
  setTheme: (theme) => set({ theme }),
  activeTab: 0,
  setActiveTab: (tab) => set({ activeTab: tab }),
  history: ['p0'],
  activePage: 'p0',
  pushPage: (page) => set((state) => {
    if (state.history[state.history.length - 1] === page) return state;
    return { 
      history: [...state.history, page],
      activePage: page 
    };
  }),
  popPage: () => set((state) => {
    if (state.history.length <= 1) return state;
    const newHistory = state.history.slice(0, -1);
    return { 
      history: newHistory,
      activePage: newHistory[newHistory.length - 1] 
    };
  }),
}));
