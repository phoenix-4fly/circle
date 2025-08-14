'use client';

import React, { createContext, useContext, useState, ReactNode } from 'react';

interface StoryContextType {
  isStoryOpen: boolean;
  setIsStoryOpen: (isOpen: boolean) => void;
}

const StoryContext = createContext<StoryContextType | undefined>(undefined);

export function StoryProvider({ children }: { children: ReactNode }) {
  const [isStoryOpen, setIsStoryOpen] = useState(false);

  return (
    <StoryContext.Provider value={{ isStoryOpen, setIsStoryOpen }}>
      {children}
    </StoryContext.Provider>
  );
}

export function useStory() {
  const context = useContext(StoryContext);
  if (context === undefined) {
    throw new Error('useStory must be used within a StoryProvider');
  }
  return context;
}