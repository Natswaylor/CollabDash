import { create } from 'zustand';

interface CollaborationState {
  activeUsers: any[];
  comments: any[];
  annotations: any[];
  addComment: (comment: any) => void;
  addAnnotation: (annotation: any) => void;
  setActiveUsers: (users: any[]) => void;
}

export const useCollaborationStore = create<CollaborationState>((set) => ({
  activeUsers: [],
  comments: [],
  annotations: [],
  addComment: (comment) => set((state) => ({ comments: [...state.comments, comment] })),
  addAnnotation: (annotation) => set((state) => ({ annotations: [...state.annotations, annotation] })),
  setActiveUsers: (users) => set({ activeUsers: users }),
}));
