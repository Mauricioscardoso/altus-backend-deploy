export const ScoreModel = {
  id: "number",
  candidate_id: "number (FK candidates.id)",
  job_id: "number (FK jobs.id)",
  score: "number (0–100)",
  created_at: "datetime"
};
