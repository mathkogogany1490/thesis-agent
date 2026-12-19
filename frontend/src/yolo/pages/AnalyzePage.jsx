import styled from "styled-components";
import UploadForm from "../components/UploadForm";
import ResultVideo from "../components/ResultVideo";
import { useAnalyze } from "../query/useAnalyze";

const Page = styled.main`
  margin: 32px;
  font-family: sans-serif;
`;

export default function AnalyzePage() {
  const analyze = useAnalyze();
  return (
    <Page>
      <h1>영상 라벨 분석</h1>
      <UploadForm onSubmit={(file) => analyze.mutate(file)} busy={analyze.isPending} />
      <ResultVideo src={analyze.data} />
    </Page>
  );
}