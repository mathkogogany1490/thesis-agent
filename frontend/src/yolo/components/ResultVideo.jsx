import styled from "styled-components";

const Player = styled.video`
  width: 640px;
  margin-top: 16px;
`;

export default function ResultVideo({ src }) {
  if (!src) return null;
  return <Player src={src} controls />;
}