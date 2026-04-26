"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";

import type { AssessmentSession, ExperienceLevel } from "./types";

interface InputDraft {
  jobDescription: string;
  resume: string;
  experienceLevel: ExperienceLevel;
  targetRole: string;
  demo: boolean;
}

interface SkillPilotState {
  draft: InputDraft;
  setDraft: (patch: Partial<InputDraft>) => void;
  resetDraft: () => void;

  session: AssessmentSession | null;
  setSession: (session: AssessmentSession | null) => void;

  lastSessionId: string | null;
  setLastSessionId: (id: string | null) => void;
}

const emptyDraft: InputDraft = {
  jobDescription: "",
  resume: "",
  experienceLevel: "mid",
  targetRole: "",
  demo: false,
};

export const useSkillPilot = create<SkillPilotState>()(
  persist(
    (set) => ({
      draft: emptyDraft,
      setDraft: (patch) => set((state) => ({ draft: { ...state.draft, ...patch } })),
      resetDraft: () => set({ draft: emptyDraft }),

      session: null,
      setSession: (session) =>
        set({ session, lastSessionId: session?.id ?? null }),

      lastSessionId: null,
      setLastSessionId: (id) => set({ lastSessionId: id }),
    }),
    {
      name: "skillpilot:v1",
      partialize: (state) => ({
        draft: state.draft,
        lastSessionId: state.lastSessionId,
      }),
    },
  ),
);
