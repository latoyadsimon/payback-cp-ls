import { avatarUrl } from "../utilities";

// External API #3 (DiceBear): a friendly face for every @tag.
export default function Avatar({ tag, size = 40 }) {
  return (
    <img
      src={avatarUrl(tag)}
      alt={`Avatar for @${tag}`}
      width={size}
      height={size}
      style={{ width: size, height: size }} // keeps its size even while the picture loads
      className="shrink-0 overflow-hidden rounded-full bg-grape/20 text-[0px]"
    />
  );
}