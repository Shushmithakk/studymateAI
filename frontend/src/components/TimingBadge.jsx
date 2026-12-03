import React from 'react';

/** Shows how long a request took, so speed is visible and can be measured. Green under 3 seconds. */
export default function TimingBadge({ ms, label = 'Response', serverMs }) {
  if (ms === undefined || ms === null) return null;
  const seconds = (ms / 1000).toFixed(ms < 1000 ? 2 : 1);
  const fast = ms <= 3000;
  return (
    <span
      className={`timing-badge ${fast ? 'fast' : 'slow'}`}
      title={serverMs !== undefined ? `Server processing: ${serverMs} ms` : 'Total time from click to result'}
    >
      ⏱ {label}: {seconds}s
    </span>
  );
}
