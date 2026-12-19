import { useMutation } from "@tanstack/react-query";
import { analyzeVideo } from "../api/analyzeApi";

export function useAnalyze() {
  return useMutation({ mutationFn: analyzeVideo });
}