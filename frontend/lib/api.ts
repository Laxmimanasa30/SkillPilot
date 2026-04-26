import type {
  AssessmentCreateResponse,
  AssessmentSession,
  ExperienceLevel,
  FollowUpResponse,
  HealthResponse,
  Horizon,
  LearningPlan,
  SampleResponse,
} from "./types";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://localhost:8000";

class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
      ...(init?.headers || {}),
    },
    cache: "no-store",
  });
  if (!response.ok) {
    let detail: string;
    try {
      const body = await response.json();
      detail = body.detail || JSON.stringify(body);
    } catch {
      detail = await response.text();
    }
    throw new ApiError(response.status, detail || response.statusText);
  }
  return (await response.json()) as T;
}

export const api = {
  health: () => request<HealthResponse>("/api/health"),
  samples: () => request<SampleResponse[]>("/api/samples"),
  createAssessment: (payload: {
    job_description: string;
    resume: string;
    experience_level: ExperienceLevel;
    target_role?: string | null;
    demo?: boolean;
  }) =>
    request<AssessmentCreateResponse>("/api/assessments", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  getAssessment: (sessionId: string) =>
    request<AssessmentSession>(`/api/assessments/${sessionId}`),
  submitAnswers: (
    sessionId: string,
    answers: { question_id: string; answer: string }[],
  ) =>
    request<FollowUpResponse>("/api/assessments/answers", {
      method: "POST",
      body: JSON.stringify({ session_id: sessionId, answers }),
    }),
  buildPlan: (sessionId: string, horizonDays: Horizon, weeklyHours: number) =>
    request<{ session_id: string; plan: LearningPlan }>(
      "/api/assessments/plan",
      {
        method: "POST",
        body: JSON.stringify({
          session_id: sessionId,
          horizon_days: horizonDays,
          weekly_hours_target: weeklyHours,
        }),
      },
    ),
  uploadResume: async (file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    const response = await fetch(`${API_URL}/api/upload/resume`, {
      method: "POST",
      body: formData,
    });
    if (!response.ok) {
      let detail: string;
      try {
        const body = await response.json();
        detail = body.detail || JSON.stringify(body);
      } catch {
        detail = await response.text();
      }
      throw new ApiError(response.status, detail || response.statusText);
    }
    return (await response.json()) as { text: string; characters: number };
  },
  exportJsonUrl: (sessionId: string) =>
    `${API_URL}/api/assessments/${sessionId}/export.json`,
  exportPdfUrl: (sessionId: string) =>
    `${API_URL}/api/assessments/${sessionId}/export.pdf`,
};

export { ApiError, API_URL };
