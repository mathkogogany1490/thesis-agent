import styled from "styled-components";

const Row = styled.form`
  display: flex;
  gap: 12px;
  align-items: center;
`;

const Button = styled.button`
  background: #1f4e79;
  color: white;
  border: 0;
  padding: 10px 18px;
`;

export default function UploadForm({ onSubmit, busy }) {
  return (
    <Row
      onSubmit={(event) => {
        event.preventDefault();
        const file = event.target.elements.video.files[0];
        if (file) onSubmit(file);
      }}
    >
      <input name="video" type="file" accept="video/mp4" />
      <Button type="submit" disabled={busy}>
        {busy ? "분석 중" : "분석"}
      </Button>
    </Row>
  );
}