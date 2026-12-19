export async function analyzeVideo(file) {
  const body = new FormData();
  body.append("video", file);
  const response = await fetch("/api/analyze", { method: "POST", body });
  if (!response.ok) {
    throw new Error("분석에 실패했습니다.");
  }
  const blob = await response.blob();
  return URL.createObjectURL(blob);
}