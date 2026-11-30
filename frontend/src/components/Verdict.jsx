export const VERDICTS = {
  SUPPORTED: ["ok", "Supported"],
  PARTIALLY_SUPPORTED: ["part", "Partly supported"],
  UNSUPPORTED: ["bad", "Not supported"],
  NOT_CHECKED: ["none", "Not checked"],
};

export const SOURCE_STATUS = {
  FOUND: ["ok", "Source confirmed"],
  MISMATCH: ["bad", "Wrong paper or details"],
  NOT_FOUND: ["bad", "Source not found"],
  CANNOT_CHECK: ["none", "Cannot check source"],
};

export default function Verdict({ value, map = VERDICTS }) {
  const [tone, label] = map[value] || ["none", value];
  return <span className={`verdict ${tone}`}>{label}</span>;
}

/** Only http(s) links from registry data are made clickable. */
export function SourceLink({ url, children }) {
  return /^https?:\/\//i.test(url || "") ? (
    <a href={url} target="_blank" rel="noreferrer">
      {children}
    </a>
  ) : (
    <span>{children}</span>
  );
}
